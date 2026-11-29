"""Build the offline WordNet SQLite lexicon index (`data/lexicon.db`)."""

from __future__ import annotations

import json
import os
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

import nltk
from nltk.corpus import wordnet as wn

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NLTK_DATA_DIR = DATA_DIR / "nltk_data"
DB_PATH = DATA_DIR / "lexicon.db"

POS_MAP = {
    "n": "Noun",
    "v": "Verb",
    "a": "Adjective",
    "s": "Adjective",
    "r": "Adverb",
}
POS_ORDER = ("Noun", "Verb", "Adjective", "Adverb")


def normalize_lemma(name: str) -> str:
    """Convert WordNet underscore lemma names to display form."""
    return name.replace("_", " ").strip()


def ensure_wordnet_downloaded() -> None:
    """Ensure NLTK wordnet and omw-1.4 are available locally in data/nltk_data."""
    NLTK_DATA_DIR.mkdir(parents=True, exist_ok=True)
    nltk_dir_str = str(NLTK_DATA_DIR)
    if nltk_dir_str not in nltk.data.path:
        nltk.data.path.insert(0, nltk_dir_str)

    corpora = {
        "wordnet": "corpora/wordnet",
        "omw-1.4": "corpora/omw-1.4",
    }
    for pkg, resource_path in corpora.items():
        try:
            nltk.data.find(resource_path)
        except LookupError:
            print(f"Downloading NLTK corpus '{pkg}' to {NLTK_DATA_DIR}...")
            ok = nltk.download(pkg, download_dir=nltk_dir_str, quiet=False)
            if not ok:
                raise RuntimeError(f"Failed to download NLTK corpus '{pkg}'.")


def _collect_synset_lemma_names(synsets, exclude_lower: str, limit: int | None = None) -> list[str]:
    """Collect deduplicated display lemma names from an iterable of synsets."""
    seen = {exclude_lower}
    result: list[str] = []
    for ss in synsets:
        for lem in ss.lemmas():
            disp = normalize_lemma(lem.name())
            low = disp.lower()
            if low and low not in seen:
                seen.add(low)
                result.append(disp)
                if limit is not None and len(result) >= limit:
                    return result
    return result


def build_database(db_path: Path = DB_PATH) -> int:
    """Extract WordNet synsets into an indexed SQLite database. Returns word count."""
    t0 = time.perf_counter()
    ensure_wordnet_downloaded()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_db_path = db_path.with_suffix(".db.tmp")
    if tmp_db_path.exists():
        tmp_db_path.unlink()

    print("Indexing WordNet synsets...")
    # word_lower -> aggregated entry
    words_data: dict[str, dict] = {}

    for synset in wn.all_synsets():
        pos_label = POS_MAP.get(synset.pos())
        if not pos_label:
            continue

        lemmas = synset.lemmas()
        if not lemmas:
            continue

        definition = synset.definition()
        examples = list(synset.examples())

        # Precompute synset-level lemma display names and synset-wide antonyms
        lemma_displays = [normalize_lemma(l.name()) for l in lemmas]
        synset_antonyms: list[str] = []
        seen_syn_ant: set[str] = set()
        for l in lemmas:
            for ant in l.antonyms():
                ant_disp = normalize_lemma(ant.name())
                ant_low = ant_disp.lower()
                if ant_low not in seen_syn_ant:
                    seen_syn_ant.add(ant_low)
                    synset_antonyms.append(ant_disp)

        # Precompute synset-level related terms (raw display lists; filtered per word below)
        similar_raw = _collect_synset_lemma_names(
            list(synset.similar_tos()) + list(synset.also_sees()), ""
        )
        broader_raw = _collect_synset_lemma_names(synset.hypernyms(), "", limit=4)
        narrower_raw = _collect_synset_lemma_names(synset.hyponyms(), "", limit=6)

        for idx, lemma in enumerate(lemmas):
            disp = lemma_displays[idx]
            if not disp:
                continue
            w_lower = disp.lower()

            entry = words_data.get(w_lower)
            if entry is None:
                entry = {
                    "word": disp,
                    "freq": 0,
                    "senses_by_pos": defaultdict(list),
                    "seen_synsets": set(),
                    "related_similar": [],
                    "related_similar_seen": {w_lower},
                    "related_derived": [],
                    "related_derived_seen": {w_lower},
                    "related_broader": [],
                    "related_broader_seen": {w_lower},
                    "related_narrower": [],
                    "related_narrower_seen": {w_lower},
                }
                words_data[w_lower] = entry
            else:
                # Prefer mixed/capitalized display form only if existing is purely lower?
                # Actually prefer lowercase canonical form if both appear, e.g. 'polish' vs 'Polish'
                if disp.islower() and not entry["word"].islower():
                    entry["word"] = disp

            lemma_count = lemma.count()
            entry["freq"] += lemma_count

            synset_id = synset.name()
            if synset_id in entry["seen_synsets"]:
                continue
            entry["seen_synsets"].add(synset_id)

            # Synonyms: other lemmas in the same synset
            synonyms: list[str] = []
            seen_syns = {w_lower}
            for other_disp in lemma_displays:
                other_low = other_disp.lower()
                if other_low not in seen_syns:
                    seen_syns.add(other_low)
                    synonyms.append(other_disp)

            # Antonyms: lemma's own antonyms first, fallback to synset antonyms
            antonyms: list[str] = []
            seen_ants = {w_lower}
            own_ants = lemma.antonyms()
            if own_ants:
                for ant in own_ants:
                    ant_disp = normalize_lemma(ant.name())
                    ant_low = ant_disp.lower()
                    if ant_low not in seen_ants:
                        seen_ants.add(ant_low)
                        antonyms.append(ant_disp)
            else:
                for ant_disp in synset_antonyms:
                    ant_low = ant_disp.lower()
                    if ant_low not in seen_ants:
                        seen_ants.add(ant_low)
                        antonyms.append(ant_disp)

            entry["senses_by_pos"][pos_label].append(
                {
                    "pos": pos_label,
                    "definition": definition,
                    "examples": examples,
                    "synonyms": synonyms,
                    "antonyms": antonyms,
                    "_freq": lemma_count,
                }
            )

            # Related terms
            for item in similar_raw:
                low = item.lower()
                if low not in entry["related_similar_seen"] and len(entry["related_similar"]) < 18:
                    entry["related_similar_seen"].add(low)
                    entry["related_similar"].append(item)

            for drv in lemma.derivationally_related_forms():
                drv_disp = normalize_lemma(drv.name())
                drv_low = drv_disp.lower()
                if drv_low not in entry["related_derived_seen"] and len(entry["related_derived"]) < 18:
                    entry["related_derived_seen"].add(drv_low)
                    entry["related_derived"].append(drv_disp)

            for item in broader_raw:
                low = item.lower()
                if low not in entry["related_broader_seen"] and len(entry["related_broader"]) < 12:
                    entry["related_broader_seen"].add(low)
                    entry["related_broader"].append(item)

            for item in narrower_raw:
                low = item.lower()
                if low not in entry["related_narrower_seen"] and len(entry["related_narrower"]) < 16:
                    entry["related_narrower_seen"].add(low)
                    entry["related_narrower"].append(item)

    print(f"Collected {len(words_data):,} unique entries in {time.perf_counter() - t0:.2f}s. Writing SQLite DB...")

    conn = sqlite3.connect(str(tmp_db_path))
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

        sorted_keys = sorted(words_data.keys())
        word_rows = []
        detail_rows = []

        for word_id, w_lower in enumerate(sorted_keys, start=1):
            entry = words_data[w_lower]
            senses_by_pos: dict[str, list[dict]] = {}
            pos_list: list[str] = []

            for pos in POS_ORDER:
                senses = entry["senses_by_pos"].get(pos)
                if not senses:
                    continue
                pos_list.append(pos)
                senses.sort(key=lambda s: s["_freq"], reverse=True)
                for s in senses:
                    s.pop("_freq", None)
                senses_by_pos[pos] = senses

            pos_summary = ", ".join(pos_list)
            payload = {
                "word": entry["word"],
                "pos_list": pos_list,
                "senses_by_pos": senses_by_pos,
                "related": {
                    "similar": entry["related_similar"],
                    "derived": entry["related_derived"],
                    "broader": entry["related_broader"],
                    "narrower": entry["related_narrower"],
                },
            }

            word_rows.append((word_id, entry["word"], w_lower, pos_summary, entry["freq"]))
            detail_rows.append((word_id, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))))

        with conn:
            conn.executemany(
                "INSERT INTO words (id, word, word_lower, pos_summary, freq) VALUES (?, ?, ?, ?, ?)",
                word_rows,
            )
            conn.executemany(
                "INSERT INTO word_details (word_id, payload) VALUES (?, ?)",
                detail_rows,
            )
            conn.execute("CREATE INDEX idx_words_lower ON words(word_lower)")
    finally:
        conn.close()

    if db_path.exists():
        db_path.unlink()
    os.replace(tmp_db_path, db_path)

    elapsed = time.perf_counter() - t0
    print(f"Built {db_path} with {len(sorted_keys):,} words in {elapsed:.2f}s.")
    return len(sorted_keys)


if __name__ == "__main__":
    build_database()
