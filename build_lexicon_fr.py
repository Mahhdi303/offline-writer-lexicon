"""Build the offline French dictionary & thesaurus SQLite database (`data/lexicon_fr.db`)."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import time
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

import nltk
import pyarrow.parquet as pq
import requests
from nltk.corpus import wordnet as wn

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NLTK_DATA_DIR = DATA_DIR / "nltk_data"
PARQUET_PATH = DATA_DIR / "french_dict.parquet"
FR_LEXICON_PATH = DATA_DIR / "lexicon_fr.db"

PARQUET_URL = "https://huggingface.co/datasets/Kartmaan/french-dictionary/resolve/main/french_dict.parquet"

WIKT_POS_MAP = {
    "N": "Nom",
    "NP": "Nom propre",
    "LocN": "Nom",
    "V": "Verbe",
    "Vaux": "Verbe",
    "LocV": "Verbe",
    "Adj": "Adjectif",
    "LocAdj": "Adjectif",
    "adj-num": "Adjectif",
    "adj-pos": "Adjectif",
    "adj-int": "Adjectif",
    "adj-excl": "Adjectif",
    "Adv": "Adverbe",
    "LocAdv": "Adverbe",
    "prép": "Préposition",
    "loc-prep": "Préposition",
    "conj": "Conjonction",
    "conj-coord": "Conjonction",
    "loc-conj": "Conjonction",
    "interj": "Interjection",
    "loc-interj": "Interjection",
    "pronom": "Pronom",
    "pronom-pers": "Pronom",
    "pronom-pos": "Pronom",
    "pronom-rel": "Pronom",
    "pronom-int": "Pronom",
    "loc-pronom": "Pronom",
    "loc": "Locution",
    "loc-phr": "Locution",
}

WN_POS_FR = {
    "n": "Nom",
    "v": "Verbe",
    "a": "Adjectif",
    "s": "Adjectif",
    "r": "Adverbe",
}

POS_ORDER = (
    "Nom",
    "Verbe",
    "Adjectif",
    "Adverbe",
    "Nom propre",
    "Préposition",
    "Conjonction",
    "Pronom",
    "Interjection",
    "Locution",
)


def fold_fr(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped.lower().strip()


def _ensure_parquet() -> None:
    if PARQUET_PATH.exists() and PARQUET_PATH.stat().st_size > 1_000_000:
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading French WiktionaryX dataset (~22.6 MB) to {PARQUET_PATH}...")
    r = requests.get(PARQUET_URL, stream=True, timeout=120)
    r.raise_for_status()
    tmp = PARQUET_PATH.with_suffix(".parquet.tmp")
    with tmp.open("wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 256):
            if chunk:
                f.write(chunk)
    os.replace(tmp, PARQUET_PATH)


def _ensure_nltk() -> None:
    NLTK_DATA_DIR.mkdir(parents=True, exist_ok=True)
    nltk_dir = str(NLTK_DATA_DIR)
    if nltk_dir not in nltk.data.path:
        nltk.data.path.insert(0, nltk_dir)
    for pkg, res in (("wordnet", "corpora/wordnet"), ("omw-1.4", "corpora/omw-1.4")):
        try:
            nltk.data.find(res)
        except LookupError:
            nltk.download(pkg, download_dir=nltk_dir, quiet=False)


def _load_omw_french() -> dict[str, dict]:
    """Extract French synonyms, antonyms, related terms & English equivalents from OMW-1.4."""
    _ensure_nltk()
    omw_zip = NLTK_DATA_DIR / "corpora" / "omw-1.4.zip"
    with zipfile.ZipFile(omw_zip) as zf:
        raw_lines = zf.read("omw-1.4/fra/wn-data-fra.tab").decode("utf-8").splitlines()

    synset_fr: dict[str, list[str]] = defaultdict(list)
    synset_fr_seen: dict[str, set[str]] = defaultdict(set)

    for line in raw_lines:
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3 or not parts[1].endswith(":lemma"):
            continue
        syn_key = parts[0].strip()
        fr_lemma = parts[2].replace("_", " ").strip()
        if not fr_lemma:
            continue
        low = fr_lemma.lower()
        if low not in synset_fr_seen[syn_key]:
            synset_fr_seen[syn_key].add(low)
            synset_fr[syn_key].append(fr_lemma)

    # Map synset offset key -> WordNet synset + English lemmas + freq + antonym/related synset keys
    def _ss_key(ss) -> str:
        pos_c = "a" if ss.pos() == "s" else ss.pos()
        return f"{ss.offset():08d}-{pos_c}"

    fr_wn_data: dict[str, dict] = {}
    ss_cache: dict[str, object] = {}

    for syn_key in synset_fr:
        try:
            off_str, pos_code = syn_key.split("-")
            ss = wn.synset_from_pos_and_offset(pos_code, int(off_str))
            ss_cache[syn_key] = ss
        except Exception:
            continue

    for syn_key, ss in ss_cache.items():
        fr_lemmas = synset_fr[syn_key]
        pos_fr = WN_POS_FR.get(ss.pos(), "Nom")
        en_lemmas = [l.name().replace("_", " ").strip() for l in ss.lemmas()]
        en_hint = ", ".join(en_lemmas[:3])
        freq_sum = sum(l.count() for l in ss.lemmas())

        # Antonyms mapped back to French via antonym synset keys
        ant_fr_all: list[str] = []
        seen_ant: set[str] = set()
        for lem in ss.lemmas():
            for ant in lem.antonyms():
                ant_key = _ss_key(ant.synset())
                for fr_ant in synset_fr.get(ant_key, ()):
                    low = fr_ant.lower()
                    if low not in seen_ant:
                        seen_ant.add(low)
                        ant_fr_all.append(fr_ant)

        # Related French terms from similar_tos, hypernyms, hyponyms
        rel_similar: list[str] = []
        rel_broader: list[str] = []
        rel_narrower: list[str] = []
        for target_ss in list(ss.similar_tos()) + list(ss.also_sees()):
            rel_similar.extend(synset_fr.get(_ss_key(target_ss), ()))
        for target_ss in ss.hypernyms()[:3]:
            rel_broader.extend(synset_fr.get(_ss_key(target_ss), ()))
        for target_ss in ss.hyponyms()[:4]:
            rel_narrower.extend(synset_fr.get(_ss_key(target_ss), ()))

        for fr_disp in fr_lemmas:
            fr_low = fr_disp.lower()
            entry = fr_wn_data.get(fr_low)
            if entry is None:
                entry = {
                    "word": fr_disp,
                    "freq": 0,
                    "pos_set": set(),
                    "syn_groups": [],
                    "antonyms": [],
                    "ant_seen": {fr_low},
                    "en_equivalents": [],
                    "en_seen": set(),
                    "rel_similar": [],
                    "rel_sim_seen": {fr_low},
                    "rel_broader": [],
                    "rel_br_seen": {fr_low},
                    "rel_narrower": [],
                    "rel_na_seen": {fr_low},
                }
                fr_wn_data[fr_low] = entry

            entry["freq"] += max(1, freq_sum)
            entry["pos_set"].add(pos_fr)

            syns = [s for s in fr_lemmas if s.lower() != fr_low]
            if syns:
                entry["syn_groups"].append(
                    {
                        "pos": pos_fr,
                        "en_hint": en_hint,
                        "synonyms": syns[:12],
                        "_freq": freq_sum,
                    }
                )

            for en_w in en_lemmas[:5]:
                el = en_w.lower()
                if el not in entry["en_seen"] and len(entry["en_equivalents"]) < 14:
                    entry["en_seen"].add(el)
                    entry["en_equivalents"].append(en_w)

            for ant_w in ant_fr_all:
                al = ant_w.lower()
                if al not in entry["ant_seen"] and len(entry["antonyms"]) < 12:
                    entry["ant_seen"].add(al)
                    entry["antonyms"].append(ant_w)

            for item in rel_similar:
                il = item.lower()
                if il not in entry["rel_sim_seen"] and len(entry["rel_similar"]) < 14:
                    entry["rel_sim_seen"].add(il)
                    entry["rel_similar"].append(item)

            for item in rel_broader:
                il = item.lower()
                if il not in entry["rel_br_seen"] and len(entry["rel_broader"]) < 10:
                    entry["rel_br_seen"].add(il)
                    entry["rel_broader"].append(item)

            for item in rel_narrower:
                il = item.lower()
                if il not in entry["rel_na_seen"] and len(entry["rel_narrower"]) < 12:
                    entry["rel_na_seen"].add(il)
                    entry["rel_narrower"].append(item)

    return fr_wn_data


def _clean_examples(raw_ex: str) -> list[str]:
    if not raw_ex:
        return []
    out: list[str] = []
    for part in raw_ex.split(" | "):
        cleaned = part.replace(" }", "").strip()
        if cleaned and len(cleaned) <= 260:
            out.append(cleaned)
            if len(out) >= 3:
                break
    return out


def build_french_database(db_path: Path = FR_LEXICON_PATH) -> int:
    t0 = time.perf_counter()
    _ensure_parquet()
    omw_data = _load_omw_french()
    print(f"Loaded OMW-1.4 French synsets for {len(omw_data):,} lemmas in {time.perf_counter() - t0:.2f}s.")

    entries: dict[str, dict] = {}
    pf = pq.ParquetFile(PARQUET_PATH)
    cols = ["forme", "pos", "gender", "gloss", "register", "examples"]

    for batch in pf.iter_batches(batch_size=50_000, columns=cols):
        d = batch.to_pydict()
        formes = d["forme"]
        poses = d["pos"]
        genders = d["gender"]
        glosses = d["gloss"]
        registers = d["register"]
        examples_col = d["examples"]

        for forme, pos, gender, gloss, reg, raw_ex in zip(
            formes, poses, genders, glosses, registers, examples_col
        ):
            if not forme or not pos or not gloss:
                continue
            if pos.startswith("flex-") or "&amp;" in forme or forme.startswith("-"):
                continue

            pos_label = WIKT_POS_MAP.get(pos)
            if not pos_label:
                continue

            w_disp = forme.strip()
            w_lower = w_disp.lower()
            w_folded = fold_fr(w_disp)
            if not w_folded:
                continue

            entry = entries.get(w_lower)
            if entry is None:
                entry = {
                    "word": w_disp,
                    "word_folded": w_folded,
                    "senses_by_pos": defaultdict(list),
                    "sense_count": 0,
                    "gender": "",
                }
                entries[w_lower] = entry

            if gender and not entry["gender"] and pos_label == "Nom":
                entry["gender"] = gender

            senses = entry["senses_by_pos"][pos_label]
            if len(senses) >= 8:
                continue

            gloss_clean = gloss.strip()
            if reg:
                gloss_clean = f"({reg.strip()}) {gloss_clean}"

            senses.append(
                {
                    "definition": gloss_clean,
                    "examples": _clean_examples(raw_ex),
                }
            )
            entry["sense_count"] += 1

    # Merge OMW-only lemmas that might not appear in WiktionaryX
    for fr_low, wn_entry in omw_data.items():
        if fr_low not in entries:
            w_disp = wn_entry["word"]
            w_folded = fold_fr(w_disp)
            if not w_folded:
                continue
            entries[fr_low] = {
                "word": w_disp,
                "word_folded": w_folded,
                "senses_by_pos": defaultdict(list),
                "sense_count": 0,
                "gender": "",
            }
            for pos_fr in sorted(wn_entry["pos_set"]):
                en_hint = ", ".join(wn_entry["en_equivalents"][:4])
                entries[fr_low]["senses_by_pos"][pos_fr].append(
                    {
                        "definition": f"Équivalents anglais : {en_hint}" if en_hint else "Entrée WordNet",
                        "examples": [],
                    }
                )

    print(f"Merged {len(entries):,} French headwords in {time.perf_counter() - t0:.2f}s. Writing SQLite DB...")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_db = db_path.with_suffix(".db.tmp")
    if tmp_db.exists():
        tmp_db.unlink()

    conn = sqlite3.connect(str(tmp_db))
    try:
        conn.execute("PRAGMA journal_mode = OFF;")
        conn.execute("PRAGMA synchronous = OFF;")
        conn.execute("PRAGMA temp_store = MEMORY;")
        conn.execute(
            """
            CREATE TABLE words (
                id INTEGER PRIMARY KEY,
                word TEXT NOT NULL,
                word_lower TEXT NOT NULL UNIQUE,
                word_folded TEXT NOT NULL,
                pos_summary TEXT NOT NULL,
                freq INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE word_details (
                word_id INTEGER PRIMARY KEY,
                payload TEXT NOT NULL
            )
            """
        )

        # Sort by word_folded, word_lower for deterministic ordering
        sorted_keys = sorted(entries.keys(), key=lambda k: (entries[k]["word_folded"], k))
        word_rows = []
        detail_rows = []

        for wid, w_lower in enumerate(sorted_keys, start=1):
            e = entries[w_lower]
            senses_by_pos: dict[str, list[dict]] = {}
            pos_list: list[str] = []
            for pos in POS_ORDER:
                if e["senses_by_pos"].get(pos):
                    pos_list.append(pos)
                    senses_by_pos[pos] = e["senses_by_pos"][pos]

            wn_info = omw_data.get(w_lower)
            freq = e["sense_count"] * 10
            syn_groups = []
            antonyms = []
            en_eq = []
            related = {"similar": [], "broader": [], "narrower": []}

            if wn_info:
                freq += wn_info["freq"] * 50 + 500
                wn_info["syn_groups"].sort(key=lambda g: g["_freq"], reverse=True)
                for g in wn_info["syn_groups"][:8]:
                    syn_groups.append(
                        {"pos": g["pos"], "en_hint": g["en_hint"], "synonyms": g["synonyms"]}
                    )
                antonyms = wn_info["antonyms"]
                en_eq = wn_info["en_equivalents"]
                related = {
                    "similar": wn_info["rel_similar"],
                    "broader": wn_info["rel_broader"],
                    "narrower": wn_info["rel_narrower"],
                }

            pos_summary = ", ".join(pos_list)
            payload = {
                "word": e["word"],
                "lang": "fr",
                "gender": e["gender"],
                "pos_list": pos_list,
                "senses_by_pos": senses_by_pos,
                "synonyms_by_sense": syn_groups,
                "antonyms": antonyms,
                "en_equivalents": en_eq,
                "related": related,
            }
            word_rows.append((wid, e["word"], w_lower, e["word_folded"], pos_summary, freq))
            detail_rows.append((wid, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))))

        with conn:
            conn.executemany(
                "INSERT INTO words (id, word, word_lower, word_folded, pos_summary, freq) VALUES (?, ?, ?, ?, ?, ?)",
                word_rows,
            )
            conn.executemany(
                "INSERT INTO word_details (word_id, payload) VALUES (?, ?)",
                detail_rows,
            )
            conn.execute("CREATE INDEX idx_words_lower ON words(word_lower)")
            conn.execute("CREATE INDEX idx_words_folded ON words(word_folded)")
    finally:
        conn.close()

    if db_path.exists():
        db_path.unlink()
    os.replace(tmp_db, db_path)
    print(f"Built {db_path} with {len(sorted_keys):,} French headwords in {time.perf_counter() - t0:.2f}s.")
    return len(sorted_keys)


if __name__ == "__main__":
    build_french_database()
