"""Offline FR->EN translation engine (WordNet OMW + Argos Translate + Phrasier + Register variants)."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path

from phrasebook_store import PhrasebookStore, adapt_pronouns, fold_text

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ARGOS_PACKAGES_DIR = DATA_DIR / "argos_packages"
HISTORY_PATH = DATA_DIR / "translation_history.json"

os.environ.setdefault("ARGOS_PACKAGES_DIR", str(ARGOS_PACKAGES_DIR))

_FR_STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "au", "aux",
    "et", "ou", "mais", "donc", "or", "ni", "car", "pour", "par", "dans", "en",
    "sur", "sous", "avec", "sans", "chez", "vers", "entre", "contre", "ce", "cet",
    "cette", "ces", "son", "sa", "ses", "mon", "ma", "mes", "ton", "ta", "tes",
    "leur", "leurs", "nos", "vos", "qui", "que", "quoi", "dont", "ne", "pas",
    "plus", "je", "j", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles",
    "se", "s", "me", "m", "te", "t", "lui", "y", "est", "sont", "etait", "a", "ont",
}

_FR_HINT_WORDS = {
    "le", "la", "les", "un", "une", "des", "il", "elle", "je", "nous", "vous",
    "ils", "elles", "pour", "dans", "avec", "sur", "mais", "qui", "que", "pas",
    "son", "sa", "ses", "mon", "ma", "mes", "est", "sont", "etre", "avoir",
    "faire", "cacher", "serrer", "dire", "voir", "aller", "chez", "depuis",
}

_EN_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under",
    "his", "her", "their", "your", "our", "its", "they", "them", "she", "him",
    "was", "were", "are", "is", "been", "have", "has", "had", "will", "would",
    "could", "should", "can", "may", "might", "not", "just", "very", "then",
    "when", "where", "while", "what", "which", "who", "how", "than", "more",
    "kept", "keep", "made", "make", "only", "still", "even", "back", "down",
}

_FR_DIACRITIC_RE = re.compile(r"[éèêëàâçîïôùûüœæ]", re.IGNORECASE)


class TranslatorEngine:
    """Combines OMW WordNet FR->EN word lookup, Argos Translate sentences, Phrasier matching & register variants."""

    def __init__(
        self,
        fr_db_path: str | Path,
        lexicon_engine,
        phrasebook: PhrasebookStore,
        history_path: str | Path = HISTORY_PATH,
    ) -> None:
        self.fr_db_path = Path(fr_db_path)
        self.lexicon = lexicon_engine
        self.phrasebook = phrasebook
        self.history_path = Path(history_path)

        self._conn = sqlite3.connect(str(self.fr_db_path), check_same_thread=False)
        self._fr_keys: set[str] = self._load_keys()
        self._argos_cache: dict[str, object] = {}
        self._history: list[dict] = self._load_history()

    def _load_keys(self) -> set[str]:
        cur = self._conn.cursor()
        cur.execute("SELECT fr_folded FROM fr_words")
        keys = {row[0] for row in cur.fetchall()}
        cur.close()
        return keys

    def has_french_word(self, word: str) -> bool:
        folded = fold_text(word)
        if not folded:
            return False
        if folded in self._fr_keys:
            return True
        if len(folded) >= 4 and folded[-1] in ("s", "x") and folded[:-1] in self._fr_keys:
            return True
        return False

    def is_likely_french(self, text: str) -> bool:
        cleaned = (text or "").strip()
        if not cleaned:
            return False
        if self.has_french_word(cleaned):
            return True
        if _FR_DIACRITIC_RE.search(cleaned):
            return True
        tokens = re.findall(r"[a-zA-ZÀ-ÿ']+", cleaned.lower())
        if len(tokens) >= 2:
            folded_tokens = [fold_text(t) for t in tokens]
            if any(t in _FR_HINT_WORDS for t in folded_tokens):
                return True
            fr_hits = sum(1 for t in folded_tokens if len(t) >= 3 and self.has_french_word(t))
            if fr_hits >= 2:
                return True
        return False

    def lookup_french_word(self, word: str) -> dict | None:
        """Instant Level 1 WordNet FR->EN word lookup."""
        folded = fold_text(word)
        if not folded:
            return None

        candidates = [folded]
        if len(folded) >= 4 and folded[-1] in ("s", "x"):
            candidates.append(folded[:-1])

        cur = self._conn.cursor()
        row = None
        for cand in candidates:
            cur.execute("SELECT payload FROM fr_words WHERE fr_folded = ?", (cand,))
            row = cur.fetchone()
            if row:
                break
        cur.close()

        if not row:
            return None
        return json.loads(row[0])

    def lookup_english_word(self, word: str) -> dict | None:
        """Instant Level 1 WordNet EN->FR word lookup."""
        cleaned = (word or "").strip().lower()
        if not cleaned:
            return None

        candidates = [cleaned]
        if len(cleaned) >= 4 and cleaned.endswith("s"):
            candidates.append(cleaned[:-1])
        if len(cleaned) >= 5 and cleaned.endswith("ed"):
            candidates.extend([cleaned[:-1], cleaned[:-2]])
        if len(cleaned) >= 5 and cleaned.endswith("ing"):
            candidates.extend([cleaned[:-3], cleaned[:-3] + "e"])

        cur = self._conn.cursor()
        row = None
        try:
            for cand in candidates:
                cur.execute("SELECT payload FROM en_words WHERE en_lower = ?", (cand,))
                row = cur.fetchone()
                if row:
                    break
        except sqlite3.OperationalError:
            row = None
        finally:
            cur.close()

        if not row:
            return None
        return json.loads(row[0])

    def _get_argos_translation(self, direction: str = "fr-en"):
        if direction in self._argos_cache:
            return self._argos_cache[direction]

        os.environ["ARGOS_PACKAGES_DIR"] = str(ARGOS_PACKAGES_DIR)
        import argostranslate.translate

        src_code, dst_code = ("en", "fr") if direction == "en-fr" else ("fr", "en")
        langs = argostranslate.translate.get_installed_languages()
        src_lang = next((l for l in langs if l.code == src_code), None)
        dst_lang = next((l for l in langs if l.code == dst_code), None)
        if not src_lang or not dst_lang:
            raise RuntimeError(
                f"Modèle Argos {src_code.upper()} -> {dst_code.upper()} introuvable. "
                "Lancez setup_translator.py pour l'installer."
            )
        trans = src_lang.get_translation(dst_lang)
        if trans is None:
            raise RuntimeError(
                f"Paquet de traduction {src_code.upper()} -> {dst_code.upper()} non installé."
            )
        self._argos_cache[direction] = trans
        return trans

    def translate_sentence_direct(self, text: str, direction: str = "fr-en") -> str:
        """Level 2 offline neural translation using Argos Translate (fr->en or en->fr)."""
        cleaned = (text or "").strip()
        if not cleaned:
            return ""
        trans = self._get_argos_translation(direction)
        return trans.translate(cleaned).strip()

    @staticmethod
    def _detect_pov_target(fr_text: str) -> tuple[str | None, str]:
        low = fold_text(fr_text)
        if re.match(r"^(?:je\s|j')", low):
            return "MAIN POV", "I"
        if re.match(r"^elle\s", low):
            return "POV AUTRE", "She"
        if re.match(r"^(?:ils|elles)\s", low):
            return "POV AUTRE", "They"
        if re.match(r"^il\s", low):
            return "POV AUTRE", "He"
        return None, "AUTO"

    def find_narrative_equivalents(self, fr_text: str, en_text: str, limit: int = 5) -> list[dict]:
        """Find matching 'Show, Don't Tell' phrases in `expressions.json`."""
        fr_tokens = [
            fold_text(t)
            for t in re.findall(r"[a-zA-ZÀ-ÿ]{3,}", fr_text or "")
            if fold_text(t) not in _FR_STOPWORDS
        ]
        en_tokens = [
            t.lower()
            for t in re.findall(r"[a-zA-Z]{3,}", en_text or "")
            if t.lower() not in _EN_STOPWORDS
        ]

        # Include 5-char stems to catch inflections (e.g. tightened / tighten, mâchoire / machoire)
        stems = set()
        for tok in fr_tokens + en_tokens:
            stems.add(tok)
            if len(tok) >= 6:
                stems.add(tok[:5])
            elif len(tok) == 5:
                stems.add(tok[:4])

        if not stems:
            return []

        pref_pov, target_pron = self._detect_pov_target(fr_text)
        scored: list[tuple[float, dict]] = []

        for entry in self.phrasebook._items:
            blob = entry.get("_blob", "")
            score = 0.0
            for tok in fr_tokens:
                if tok in blob:
                    score += 3.0
            for tok in en_tokens:
                if tok in blob:
                    score += 2.5
            if score == 0.0:
                for st in stems:
                    if st in blob:
                        score += 1.2
            if score <= 0.0:
                continue

            if pref_pov and entry.get("pov") == pref_pov:
                score += 1.5

            adapted = adapt_pronouns(entry["text"], entry["pov"], target_pron)
            scored.append(
                (
                    score,
                    {
                        "id": entry["id"],
                        "pov": entry["pov"],
                        "category": entry["category"],
                        "subcategory": entry["subcategory"],
                        "text": adapted,
                        "score": round(score, 2),
                    },
                )
            )

        scored.sort(key=lambda pair: -pair[0])
        return [item for _, item in scored[:limit]]

    @staticmethod
    def _inflect_like(source_tok: str, candidate: str) -> str:
        low_src = source_tok.lower()
        cand = candidate.lower()
        if low_src.endswith("ed") and not cand.endswith("ed") and len(cand) >= 3:
            if cand.endswith("e"):
                cand = cand + "d"
            elif cand.endswith("y") and cand[-2] not in "aeiou":
                cand = cand[:-1] + "ied"
            else:
                cand = cand + "ed"
        elif low_src.endswith("ing") and not cand.endswith("ing") and len(cand) >= 4:
            if cand.endswith("e") and not cand.endswith("ee"):
                cand = cand[:-1] + "ing"
            else:
                cand = cand + "ing"

        if source_tok and source_tok[0].isupper():
            return cand[0].upper() + cand[1:]
        return cand

    def generate_register_variants(self, en_text: str) -> list[dict]:
        """Build stylistic register variants using WordNet synonyms of key verbs/adjectives/nouns."""
        if not en_text.strip():
            return []

        parts = re.findall(r"[A-Za-z']+|[^A-Za-z']+", en_text)
        # Collect replacement options for up to 3 content tokens
        token_options: list[tuple[int, str, list[str]]] = []

        for idx, tok in enumerate(parts):
            if not tok.isalpha() or len(tok) < 4:
                continue
            low = tok.lower()
            if low in _EN_STOPWORDS:
                continue

            lookup_candidates = [low]
            if low.endswith("ed") and len(low) > 4:
                lookup_candidates.extend([low[:-1], low[:-2]])
            elif low.endswith("ing") and len(low) > 5:
                lookup_candidates.extend([low[:-3], low[:-3] + "e"])
            elif low.endswith("s") and len(low) > 4:
                lookup_candidates.append(low[:-1])

            detail = None
            base_used = low
            for cand in lookup_candidates:
                if self.lexicon.has_word(cand):
                    detail = self.lexicon.get_word_detail(cand)
                    base_used = cand
                    break

            if not detail:
                continue

            syns: list[str] = []
            seen = {low, base_used}
            # Prioritize Verb / Adjective / Adverb senses for stylistic impact
            for pos in ("Verb", "Adjective", "Adverb", "Noun"):
                for sense in detail.get("senses_by_pos", {}).get(pos, [])[:2]:
                    for s in sense.get("synonyms", []):
                        s_low = s.lower()
                        if " " not in s and "-" not in s and s_low not in seen and len(s) >= 4:
                            seen.add(s_low)
                            syns.append(self._inflect_like(tok, s))
                            if len(syns) >= 3:
                                break
                    if len(syns) >= 3:
                        break
                if len(syns) >= 3:
                    break

            if syns:
                token_options.append((idx, tok, syns))
            if len(token_options) >= 3:
                break

        if not token_options:
            return []

        variants: list[dict] = []
        labels = ["Registre soutenu / littéraire", "Variante expressive"]
        for v_idx in range(2):
            new_parts = list(parts)
            swaps: list[str] = []
            for tok_idx, orig_tok, syns in token_options:
                pick = syns[min(v_idx, len(syns) - 1)]
                if pick.lower() != orig_tok.lower():
                    new_parts[tok_idx] = pick
                    swaps.append(f"{orig_tok} → {pick}")
            rendered = "".join(new_parts).strip()
            if rendered and rendered != en_text and not any(v["text"] == rendered for v in variants):
                variants.append(
                    {
                        "label": labels[len(variants)],
                        "text": rendered,
                        "swaps": swaps,
                    }
                )
        return variants

    def translate_full(self, text: str, direction: str = "fr-en") -> dict:
        """Run full Level 1 + Level 2 translation pipeline for FR->EN or EN->FR."""
        cleaned = (text or "").strip()
        is_single_word = len(cleaned.split()) == 1 and bool(re.match(r"^[A-Za-zÀ-ÿ'-]+$", cleaned))

        if direction == "en-fr":
            word_detail = self.lookup_english_word(cleaned) if is_single_word else None
            direct_trans = (
                self.translate_sentence_direct(cleaned, direction="en-fr")
                if (not word_detail or not is_single_word)
                else ""
            )
            return {
                "direction": "en-fr",
                "source": cleaned,
                "is_single_word": is_single_word,
                "word_detail": word_detail,
                "direct_translation": direct_trans,
                "direct_en": direct_trans,
                "narrative": [],
                "variants": [],
            }

        word_detail = self.lookup_french_word(cleaned) if is_single_word else None
        direct_en = (
            self.translate_sentence_direct(cleaned, direction="fr-en")
            if (not word_detail or not is_single_word)
            else ""
        )

        en_for_matching = direct_en
        if not en_for_matching and word_detail:
            first_pos = word_detail["pos_list"][0]
            first_words = word_detail["senses_by_pos"][first_pos][0]["en_words"]
            en_for_matching = ", ".join(first_words[:3])

        narrative = self.find_narrative_equivalents(cleaned, en_for_matching, limit=5)
        variants = self.generate_register_variants(direct_en) if direct_en and not is_single_word else []

        return {
            "direction": "fr-en",
            "source": cleaned,
            "is_single_word": is_single_word,
            "word_detail": word_detail,
            "direct_translation": direct_en,
            "direct_en": direct_en,
            "narrative": narrative,
            "variants": variants,
        }

    # --- History ---

    def _load_history(self) -> list[dict]:
        if not self.history_path.exists():
            return []
        try:
            data = json.loads(self.history_path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save_history(self) -> None:
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_path.write_text(
            json.dumps(self._history, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_history(self, result: dict) -> None:
        src = result.get("source", "").strip()
        if not src:
            return
        direction = result.get("direction", "fr-en")
        preview = result.get("direct_translation", result.get("direct_en", ""))
        if not preview and result.get("word_detail"):
            wd = result["word_detail"]
            pos0 = wd["pos_list"][0]
            key = "fr_words" if direction == "en-fr" else "en_words"
            preview = ", ".join(wd["senses_by_pos"][pos0][0].get(key, [])[:3])

        self._history = [
            h
            for h in self._history
            if not (h.get("source", "").lower() == src.lower() and h.get("direction", "fr-en") == direction)
        ]
        self._history.insert(
            0,
            {
                "direction": direction,
                "source": src,
                "preview": preview,
                "timestamp": datetime.now().strftime("%H:%M"),
            },
        )
        self._history = self._history[:30]
        self._save_history()

    def get_history(self) -> list[dict]:
        return list(self._history)

    def clear_history(self) -> None:
        self._history = []
        self._save_history()

    def close(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass
