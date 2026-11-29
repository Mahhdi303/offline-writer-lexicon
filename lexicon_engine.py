"""Ultra-fast (<10ms) in-memory prefix & typo-tolerant lexicon search engine."""

from __future__ import annotations

import json
import sqlite3
import time
import unicodedata
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path

from rapidfuzz import distance as rf_distance
from rapidfuzz import process as rf_process


def _fold_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower().strip()


class LexiconEngine:
    """In-memory index over `lexicon.db` / `lexicon_fr.db` with on-demand SQLite detail lookup."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(f"Lexicon database not found: {self.db_path}")

        self.ids: list[int] = []
        self.display: list[str] = []
        self.keys: list[str] = []
        self.pos_summary: list[str] = []
        self.freqs: list[int] = []
        self.key_to_idx: dict[str, int] = {}
        self.exact_to_idx: dict[str, int] = {}
        self._has_folded = False

        # Length buckets and (first_char, length) buckets for <10ms typo fallback
        self.by_len: dict[int, list[int]] = defaultdict(list)
        self.by_first_len: dict[tuple[str, int], list[int]] = defaultdict(list)

        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._load_index()

    def _load_index(self) -> None:
        cur = self._conn.cursor()
        cur.execute("PRAGMA table_info(words)")
        cols = {row[1] for row in cur.fetchall()}
        self._has_folded = "word_folded" in cols

        if self._has_folded:
            cur.execute(
                "SELECT id, word, word_lower, word_folded, pos_summary, freq "
                "FROM words ORDER BY word_folded, word_lower"
            )
        else:
            cur.execute("SELECT id, word, word_lower, pos_summary, freq FROM words ORDER BY word_lower")
        rows = cur.fetchall()
        cur.close()

        self.ids = [0] * len(rows)
        self.display = [""] * len(rows)
        self.keys = [""] * len(rows)
        self.pos_summary = [""] * len(rows)
        self.freqs = [0] * len(rows)

        for idx, row in enumerate(rows):
            if self._has_folded:
                wid, word, w_lower, w_key, pos_sum, freq = row
            else:
                wid, word, w_lower, pos_sum, freq = row
                w_key = w_lower

            self.ids[idx] = wid
            self.display[idx] = word
            self.keys[idx] = w_key
            self.pos_summary[idx] = pos_sum
            self.freqs[idx] = freq
            self.exact_to_idx[w_lower] = idx

            prev_idx = self.key_to_idx.get(w_key)
            if prev_idx is None or freq > self.freqs[prev_idx]:
                self.key_to_idx[w_key] = idx

            wlen = len(w_key)
            self.by_len[wlen].append(idx)
            if w_key:
                self.by_first_len[(w_key[0], wlen)].append(idx)

    @property
    def word_count(self) -> int:
        return len(self.keys)

    def _resolve_idx(self, word: str) -> int | None:
        w_lower = word.strip().lower()
        idx = self.exact_to_idx.get(w_lower)
        if idx is not None:
            return idx
        if self._has_folded:
            return self.key_to_idx.get(_fold_text(w_lower))
        return None

    def has_word(self, word: str) -> bool:
        return self._resolve_idx(word) is not None

    def _make_item(self, idx: int, fuzzy: bool = False) -> dict:
        return {
            "word": self.display[idx],
            "word_lower": self.display[idx].lower(),
            "pos_summary": self.pos_summary[idx],
            "freq": self.freqs[idx],
            "fuzzy": fuzzy,
        }

    def autocomplete(self, query: str, limit: int = 15) -> tuple[list[dict], float, bool]:
        """Return (matches, elapsed_ms, is_fuzzy) for the given query."""
        t0 = time.perf_counter()
        q_raw = query.strip().lower()
        q = _fold_text(q_raw) if self._has_folded else q_raw
        if not q:
            return [], 0.0, False

        # 1. Exact/folded prefix scan via binary search
        start = bisect_left(self.keys, q)
        candidates: list[int] = []
        total = len(self.keys)
        max_scan = 450

        i = start
        while i < total and len(candidates) < max_scan:
            key = self.keys[i]
            if not key.startswith(q):
                break
            candidates.append(i)
            i += 1

        if candidates:
            candidates.sort(
                key=lambda idx: (
                    0 if self.display[idx].lower() == q_raw else (1 if self.keys[idx] == q else 2),
                    -self.freqs[idx],
                    len(self.keys[idx]),
                    self.keys[idx],
                )
            )
            results = [self._make_item(idx, fuzzy=False) for idx in candidates[:limit]]
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return results, elapsed_ms, False

        # 2. Typo-tolerant fallback via Damerau-Levenshtein over narrowed buckets (<10ms)
        qlen = len(q)
        if qlen < 2:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return [], elapsed_ms, False

        min_len = max(1, qlen - 2)
        max_len = qlen + 2

        # Gather length-bounded indices; prioritize matching first char if pool is large
        pool_indices: list[int] = []
        for l in range(min_len, max_len + 1):
            pool_indices.extend(self.by_len.get(l, ()))

        if len(pool_indices) > 12000 and q[0].isalpha():
            narrowed: list[int] = []
            first_ch = q[0]
            for l in range(min_len, max_len + 1):
                narrowed.extend(self.by_first_len.get((first_ch, l), ()))
            # Include words starting with q[1] if pool stays compact
            if len(narrowed) < 5000 and qlen >= 2 and q[1].isalpha() and q[1] != first_ch:
                second_ch = q[1]
                for l in range(min_len, max_len + 1):
                    narrowed.extend(self.by_first_len.get((second_ch, l), ()))
            if narrowed:
                pool_indices = narrowed

        if not pool_indices:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return [], elapsed_ms, False

        choices = [self.keys[idx] for idx in pool_indices]
        extracted = rf_process.extract(
            q,
            choices,
            scorer=rf_distance.DamerauLevenshtein.normalized_similarity,
            score_cutoff=0.65,
            limit=limit * 3,
        )

        # Rank primarily by similarity, tie-broken by frequency
        extracted.sort(
            key=lambda item: (-round(item[1], 4), -self.freqs[pool_indices[item[2]]], len(item[0]))
        )
        results = [self._make_item(pool_indices[item[2]], fuzzy=True) for item in extracted[:limit]]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return results, elapsed_ms, bool(results)

    def get_word_detail(self, word: str) -> dict | None:
        """Fetch full structured definitions, synonyms, antonyms, and related words."""
        idx = self._resolve_idx(word)
        if idx is None:
            return None

        word_id = self.ids[idx]
        cur = self._conn.cursor()
        cur.execute("SELECT payload FROM word_details WHERE word_id = ?", (word_id,))
        row = cur.fetchone()
        cur.close()
        if not row:
            return None

        detail = json.loads(row[0])
        detail["pos_summary"] = self.pos_summary[idx]
        detail["freq"] = self.freqs[idx]
        return detail

    def close(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass
