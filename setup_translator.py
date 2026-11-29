"""Build offline FR->EN WordNet index (`data/fr_en.db`) and install Argos `fr->en` model."""

from __future__ import annotations

import json
import os
import sqlite3
import time
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

import nltk
from nltk.corpus import wordnet as wn

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NLTK_DATA_DIR = DATA_DIR / "nltk_data"
FR_DB_PATH = DATA_DIR / "fr_en.db"
ARGOS_PACKAGES_DIR = DATA_DIR / "argos_packages"

POS_FR_MAP = {
    "v": "Verbe",
    "n": "Nom",
    "a": "Adjectif",
    "s": "Adjectif",
    "r": "Adverbe",
}
POS_FR_ORDER = ("Verbe", "Nom", "Adjectif", "Adverbe")


def fold_fr(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped.lower().strip()


def _ensure_nltk_corpora() -> None:
    NLTK_DATA_DIR.mkdir(parents=True, exist_ok=True)
    nltk_dir_str = str(NLTK_DATA_DIR)
    if nltk_dir_str not in nltk.data.path:
        nltk.data.path.insert(0, nltk_dir_str)

    for pkg, res in (("wordnet", "corpora/wordnet"), ("omw-1.4", "corpora/omw-1.4")):
        try:
            nltk.data.find(res)
        except LookupError:
            print(f"Downloading NLTK '{pkg}'...")
            nltk.download(pkg, download_dir=nltk_dir_str, quiet=False)


def build_fr_en_db(db_path: Path = FR_DB_PATH) -> int:
    """Parse `omw-1.4/fra/wn-data-fra.tab` + English WordNet into `data/fr_en.db`."""
    t0 = time.perf_counter()
    _ensure_nltk_corpora()

    omw_zip = NLTK_DATA_DIR / "corpora" / "omw-1.4.zip"
    if not omw_zip.exists():
        raise FileNotFoundError(f"Missing OMW archive: {omw_zip}")

    print("Indexing bilingual WordNet (omw-1.4/fra <-> English)...")
    fr_map: dict[str, dict] = {}
    synset_fr_lemmas: dict[str, list[str]] = defaultdict(list)
    synset_fr_seen: dict[str, set[str]] = defaultdict(set)

    with zipfile.ZipFile(omw_zip) as zf:
        raw_lines = zf.read("omw-1.4/fra/wn-data-fra.tab").decode("utf-8").splitlines()

    synset_cache: dict[str, tuple[str, list[str], str, list[str], int]] = {}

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

        cached = synset_cache.get(syn_key)
        if cached is None:
            try:
                off_str, pos_code = syn_key.split("-")
                ss = wn.synset_from_pos_and_offset(pos_code, int(off_str))
                pos_fr = POS_FR_MAP.get(ss.pos(), "")
                if not pos_fr:
                    continue
                lemmas = ss.lemmas()
                en_words: list[str] = []
                seen_en: set[str] = set()
                freq_sum = 0
                for lem in lemmas:
                    freq_sum += lem.count()
                    disp = lem.name().replace("_", " ").strip()
                    low = disp.lower()
                    if disp and low not in seen_en:
                        seen_en.add(low)
                        en_words.append(disp)
                if not en_words:
                    continue
                cached = (pos_fr, en_words, ss.definition(), list(ss.examples())[:2], freq_sum)
                synset_cache[syn_key] = cached
            except Exception:
                continue

        pos_fr, en_words, defn, examples, freq_sum = cached
        fr_low = fr_lemma.lower()
        fr_fold = fold_fr(fr_lemma)
        if not fr_fold:
            continue

        if fr_low not in synset_fr_seen[syn_key]:
            synset_fr_seen[syn_key].add(fr_low)
            synset_fr_lemmas[syn_key].append(fr_lemma)

        entry = fr_map.get(fr_fold)
        if entry is None:
            entry = {
                "word": fr_lemma,
                "seen_synsets": set(),
                "senses_by_pos": defaultdict(list),
            }
            fr_map[fr_fold] = entry
        elif fr_lemma == fr_low and entry["word"] != fr_low:
            entry["word"] = fr_lemma

        if syn_key in entry["seen_synsets"]:
            continue
        entry["seen_synsets"].add(syn_key)

        entry["senses_by_pos"][pos_fr].append(
            {
                "en_words": en_words,
                "definition": defn,
                "examples": examples,
                "_freq": freq_sum,
            }
        )

    # Build reverse EN -> FR map from synsets that have French equivalents
    en_map: dict[str, dict] = {}
    for syn_key, fr_list in synset_fr_lemmas.items():
        if not fr_list:
            continue
        pos_fr, en_words, defn, examples, freq_sum = synset_cache[syn_key]
        for en_disp in en_words:
            en_low = en_disp.lower()
            en_entry = en_map.get(en_low)
            if en_entry is None:
                en_entry = {
                    "word": en_disp,
                    "seen_synsets": set(),
                    "senses_by_pos": defaultdict(list),
                }
                en_map[en_low] = en_entry
            elif en_disp == en_low and en_entry["word"] != en_low:
                en_entry["word"] = en_disp

            if syn_key in en_entry["seen_synsets"]:
                continue
            en_entry["seen_synsets"].add(syn_key)
            en_entry["senses_by_pos"][pos_fr].append(
                {
                    "fr_words": fr_list,
                    "definition": defn,
                    "examples": examples,
                    "_freq": freq_sum,
                }
            )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = db_path.with_suffix(".db.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    conn = sqlite3.connect(str(tmp_path))
    try:
        conn.execute("PRAGMA journal_mode = OFF;")
        conn.execute("PRAGMA synchronous = OFF;")
        conn.execute(
            """
            CREATE TABLE fr_words (
                id INTEGER PRIMARY KEY,
                fr_word TEXT NOT NULL,
                fr_folded TEXT NOT NULL UNIQUE,
                payload TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE en_words (
                id INTEGER PRIMARY KEY,
                en_word TEXT NOT NULL,
                en_lower TEXT NOT NULL UNIQUE,
                payload TEXT NOT NULL
            )
            """
        )

        rows = []
        for idx, fr_fold in enumerate(sorted(fr_map.keys()), start=1):
            entry = fr_map[fr_fold]
            senses_by_pos = {}
            pos_list = []
            for pos_fr in POS_FR_ORDER:
                senses = entry["senses_by_pos"].get(pos_fr)
                if not senses:
                    continue
                pos_list.append(pos_fr)
                senses.sort(key=lambda s: s["_freq"], reverse=True)
                for s in senses:
                    s.pop("_freq", None)
                senses_by_pos[pos_fr] = senses

            payload = {
                "word": entry["word"],
                "pos_list": pos_list,
                "senses_by_pos": senses_by_pos,
            }
            rows.append((idx, entry["word"], fr_fold, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))))

        en_rows = []
        for idx, en_low in enumerate(sorted(en_map.keys()), start=1):
            entry = en_map[en_low]
            senses_by_pos = {}
            pos_list = []
            for pos_fr in POS_FR_ORDER:
                senses = entry["senses_by_pos"].get(pos_fr)
                if not senses:
                    continue
                pos_list.append(pos_fr)
                senses.sort(key=lambda s: s["_freq"], reverse=True)
                for s in senses:
                    s.pop("_freq", None)
                senses_by_pos[pos_fr] = senses

            payload = {
                "word": entry["word"],
                "pos_list": pos_list,
                "senses_by_pos": senses_by_pos,
            }
            en_rows.append((idx, entry["word"], en_low, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))))

        with conn:
            conn.executemany(
                "INSERT INTO fr_words (id, fr_word, fr_folded, payload) VALUES (?, ?, ?, ?)",
                rows,
            )
            conn.executemany(
                "INSERT INTO en_words (id, en_word, en_lower, payload) VALUES (?, ?, ?, ?)",
                en_rows,
            )
            conn.execute("CREATE INDEX idx_fr_folded ON fr_words(fr_folded)")
            conn.execute("CREATE INDEX idx_en_lower ON en_words(en_lower)")
    finally:
        conn.close()

    if db_path.exists():
        db_path.unlink()
    os.replace(tmp_path, db_path)
    print(
        f"Built {db_path} with {len(rows):,} French entries and {len(en_rows):,} English entries "
        f"in {time.perf_counter() - t0:.2f}s."
    )
    return len(rows)


def ensure_argos_models() -> bool:
    """Install both offline Argos Translate fr->en and en->fr packages into `data/argos_packages`."""
    ARGOS_PACKAGES_DIR.mkdir(parents=True, exist_ok=True)
    os.environ["ARGOS_PACKAGES_DIR"] = str(ARGOS_PACKAGES_DIR)

    import argostranslate.package
    import argostranslate.translate

    needed_pairs = [("fr", "en"), ("en", "fr")]
    langs = argostranslate.translate.get_installed_languages()
    missing_pairs = []
    for src, dst in needed_pairs:
        src_lang = next((l for l in langs if l.code == src), None)
        dst_lang = next((l for l in langs if l.code == dst), None)
        if not (src_lang and dst_lang and src_lang.get_translation(dst_lang) is not None):
            missing_pairs.append((src, dst))

    if not missing_pairs:
        print("Argos Translate fr->en and en->fr models already installed.")
        return True

    print(f"Updating Argos Translate package index for {missing_pairs}...")
    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()
    for src, dst in missing_pairs:
        pkg = next((p for p in available if p.from_code == src and p.to_code == dst), None)
        if pkg is None:
            raise RuntimeError(f"Argos {src}->{dst} package not found in package index.")
        print(f"Downloading Argos {src}->{dst} model...")
        download_path = pkg.download()
        argostranslate.package.install_from_path(download_path)
        print(f"Argos Translate {src}->{dst} model installed successfully.")
    return True


def ensure_argos_fr_en() -> bool:
    return ensure_argos_models()


if __name__ == "__main__":
    build_fr_en_db()
    ensure_argos_models()
