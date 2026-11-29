"""Storage, bilingual accent-insensitive search, and pronoun adaptation for the Phrasebook."""

from __future__ import annotations

import json
import re
import unicodedata
import uuid
from pathlib import Path

CATEGORY_ORDER = [
    "Émotions & Micro-expressions",
    "Dialogues & Tension sociale",
    "Action, Combat & Magie",
    "Atmosphère & Rythme",
    "Psychologie & Pensées intérieures",
    "Regards, Observation & Intrigue",
    "Relations, Attachement & Conflit",
    "Corps, Douleur & Survie",
]


def fold_text(text: str) -> str:
    """Lowercase and strip accents so French queries like 'colere' match 'colère'."""
    nfkd = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped.lower().strip()


# --- Single-pass POV pronoun adapter ---
# MAIN POV canonical subject is I/me/my/myself -> can convert to He/She/They
_MAIN_MAP = {
    "He": {
        "i'd": "he'd",
        "i'm": "he's",
        "i've": "he's",
        "i'll": "he'll",
        "i wasn't": "he wasn't",
        "i was": "he was",
        "i": "he",
        "me": "him",
        "my": "his",
        "mine": "his",
        "myself": "himself",
    },
    "She": {
        "i'd": "she'd",
        "i'm": "she's",
        "i've": "she's",
        "i'll": "she'll",
        "i wasn't": "she wasn't",
        "i was": "she was",
        "i": "she",
        "me": "her",
        "my": "her",
        "mine": "hers",
        "myself": "herself",
    },
    "They": {
        "i'd": "they'd",
        "i'm": "they're",
        "i've": "they've",
        "i'll": "they'll",
        "i wasn't": "they weren't",
        "i was": "they were",
        "i": "they",
        "me": "them",
        "my": "their",
        "mine": "theirs",
        "myself": "themselves",
    },
}

# POV AUTRE canonical subject is He/him/his/himself -> can convert to I/She/They
_OTHER_MAP = {
    "I": {
        "he'd": "I'd",
        "he's": "I'm",
        "he'll": "I'll",
        "he wasn't": "I wasn't",
        "he was": "I was",
        "he": "I",
        "him": "me",
        "his": "my",
        "himself": "myself",
    },
    "She": {
        "he'd": "she'd",
        "he's": "she's",
        "he'll": "she'll",
        "he wasn't": "she wasn't",
        "he was": "she was",
        "he": "she",
        "him": "her",
        "his": "her",
        "himself": "herself",
    },
    "They": {
        "he'd": "they'd",
        "he's": "they're",
        "he'll": "they'll",
        "he wasn't": "they weren't",
        "he was": "they were",
        "he": "they",
        "him": "them",
        "his": "their",
        "himself": "themselves",
    },
}

_MAIN_PATTERN = re.compile(
    r"\b(?:I'd|I'm|I've|I'll|I wasn't|I was|I|me|my|mine|myself)\b",
    flags=re.IGNORECASE,
)
_OTHER_PATTERN = re.compile(
    r"\b(?:he'd|he's|he'll|he wasn't|he was|he|him|his|himself)\b",
    flags=re.IGNORECASE,
)


def _is_sentence_start(text: str, pos: int) -> bool:
    if pos == 0:
        return True
    before = text[:pos].rstrip()
    if not before:
        return True
    return before[-1] in ".!?—\"“«\n;"


def _match_case(src: str, repl: str, text: str, pos: int) -> str:
    if repl == "I" or repl.startswith("I'"):
        return repl
    if src.lower().startswith("i"):
        # English 'I' is always uppercase; only capitalize target pronoun at sentence start.
        return (repl[0].upper() + repl[1:]) if _is_sentence_start(text, pos) else repl
    if src and src[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def adapt_pronouns(text: str, source_pov: str, target: str) -> str:
    """Adapt only the primary POV pronoun set in `text` to `target` ('AUTO'|'I'|'He'|'She'|'They')."""
    if not target or target == "AUTO":
        return text

    is_main = source_pov == "MAIN POV"
    if (is_main and target == "I") or (not is_main and target == "He"):
        return text

    mapping = (_MAIN_MAP if is_main else _OTHER_MAP).get(target)
    if not mapping:
        return text

    pattern = _MAIN_PATTERN if is_main else _OTHER_PATTERN

    def _replace(match: re.Match) -> str:
        tok = match.group(0)
        low = tok.lower()
        repl = mapping.get(low)
        if repl is None:
            return tok
        return _match_case(tok, repl, text, match.start())

    return pattern.sub(_replace, text)


_FR_FALLBACK_MAIN = {
    "Il": {"je": "il", "mon": "son", "ma": "sa", "mes": "ses", "moi": "lui"},
    "Elle": {"je": "elle", "mon": "son", "ma": "sa", "mes": "ses", "moi": "elle"},
    "Ils": {"je": "ils", "mon": "leur", "ma": "leur", "mes": "leurs", "moi": "eux"},
    "Elles": {"je": "elles", "mon": "leur", "ma": "leur", "mes": "leurs", "moi": "elles"},
}
_FR_FALLBACK_OTHER = {
    "Je": {"il": "je", "elle": "je", "son": "mon", "sa": "ma", "ses": "mes", "lui": "moi"},
    "Il": {"elle": "il"},
    "Elle": {"il": "elle"},
    "Ils": {"il": "ils", "elle": "ils", "son": "leur", "sa": "leur", "ses": "leurs"},
    "Elles": {"il": "elles", "elle": "elles", "son": "leur", "sa": "leur", "ses": "leurs"},
}
_FR_PRON_RE = re.compile(r"\b(?:je|il|elle|ils|elles|mon|ma|mes|son|sa|ses|moi|lui)\b", re.IGNORECASE)


def adapt_pronouns_fr(entry_or_text: dict | str, source_pov: str, target: str) -> str:
    """Return exact grammatically conjugated French form for `target` ('AUTO'|'Je'|'Il'|'Elle'|'Ils'|'Elles')."""
    if isinstance(entry_or_text, dict):
        base_text = entry_or_text.get("text", "")
        if not target or target == "AUTO":
            return base_text
        forms = entry_or_text.get("forms")
        if isinstance(forms, dict) and target in forms:
            return forms[target]
    else:
        base_text = entry_or_text
        if not target or target == "AUTO":
            return base_text

    mapping = (_FR_FALLBACK_MAIN if source_pov == "MAIN POV" else _FR_FALLBACK_OTHER).get(target)
    if not mapping:
        return base_text

    def _repl(match: re.Match) -> str:
        tok = match.group(0)
        rep = mapping.get(tok.lower())
        if not rep:
            return tok
        return (rep[0].upper() + rep[1:]) if tok[0].isupper() else rep

    return _FR_PRON_RE.sub(_repl, base_text)


class PhrasebookStore:
    """Loads, searches, and persists literary expressions in `expressions.json`."""

    def __init__(self, filepath: str | Path) -> None:
        self.filepath = Path(filepath)
        self._items: list[dict] = []
        self._by_id: dict[str, dict] = {}
        self.load()

    def load(self) -> None:
        if not self.filepath.exists():
            self._items = []
            self._by_id = {}
            return
        try:
            raw = json.loads(self.filepath.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                self._items = [it for it in raw if isinstance(it, dict) and it.get("text")]
            else:
                self._items = []
        except Exception:
            self._items = []

        self._by_id = {}
        for it in self._items:
            if not it.get("id"):
                it["id"] = f"expr_{uuid.uuid4().hex[:8]}"
            it.setdefault("pov", "MAIN POV")
            it.setdefault("category", "Émotions & Micro-expressions")
            it.setdefault("subcategory", "Général")
            it.setdefault("tags_fr", [])
            it.setdefault("favorite", False)
            it.setdefault("custom", False)
            self._rebuild_search_blob(it)
            self._by_id[it["id"]] = it

    @staticmethod
    def _rebuild_search_blob(entry: dict) -> None:
        tags = " ".join(entry.get("tags_fr", []))
        raw_blob = " ".join(
            [
                entry.get("text", ""),
                entry.get("category", ""),
                entry.get("subcategory", ""),
                entry.get("pov", ""),
                tags,
            ]
        )
        entry["_blob"] = fold_text(raw_blob)

    def save(self) -> None:
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        clean_items = []
        for it in self._items:
            copy = {k: v for k, v in it.items() if not k.startswith("_")}
            clean_items.append(copy)
        self.filepath.write_text(
            json.dumps(clean_items, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def total_count(self) -> int:
        return len(self._items)

    def favorite_count(self) -> int:
        return sum(1 for it in self._items if it.get("favorite"))

    def categories(self) -> list[str]:
        seen = set()
        ordered: list[str] = []
        for cat in CATEGORY_ORDER:
            if any(it.get("category") == cat for it in self._items):
                ordered.append(cat)
                seen.add(cat)
        for it in self._items:
            cat = it.get("category", "")
            if cat and cat not in seen:
                ordered.append(cat)
                seen.add(cat)
        return ordered

    def subcategories_for(self, category: str) -> list[str]:
        seen = set()
        ordered: list[str] = []
        for it in self._items:
            if it.get("category") == category:
                sub = it.get("subcategory", "")
                if sub and sub not in seen:
                    ordered.append(sub)
                    seen.add(sub)
        return ordered

    def get_hierarchy_counts(
        self, pov: str = "TOUT", favorites_only: bool = False
    ) -> tuple[int, list[tuple[str, int, list[tuple[str, int]]]]]:
        """Return (total, [(category, cat_count, [(subcategory, sub_count), ...]), ...])."""
        filtered = [
            it
            for it in self._items
            if (pov == "TOUT" or it.get("pov") == pov)
            and (not favorites_only or it.get("favorite"))
        ]

        cat_counts: dict[str, int] = {}
        sub_counts: dict[tuple[str, str], int] = {}
        for it in filtered:
            cat = it.get("category", "")
            sub = it.get("subcategory", "")
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
            sub_counts[(cat, sub)] = sub_counts.get((cat, sub), 0) + 1

        hierarchy = []
        for cat in self.categories():
            subs = []
            for sub in self.subcategories_for(cat):
                sc = sub_counts.get((cat, sub), 0)
                if sc > 0 or (pov == "TOUT" and not favorites_only):
                    subs.append((sub, sc))
            cc = cat_counts.get(cat, 0)
            if cc > 0 or (pov == "TOUT" and not favorites_only):
                hierarchy.append((cat, cc, subs))
        return len(filtered), hierarchy

    def search(
        self,
        query: str = "",
        pov: str = "TOUT",
        category: str | None = None,
        subcategory: str | None = None,
        favorites_only: bool = False,
    ) -> list[dict]:
        tokens = [t for t in fold_text(query).split() if t]
        results: list[dict] = []
        for it in self._items:
            if pov != "TOUT" and it.get("pov") != pov:
                continue
            if category and it.get("category") != category:
                continue
            if subcategory and it.get("subcategory") != subcategory:
                continue
            if favorites_only and not it.get("favorite"):
                continue
            if tokens:
                blob = it.get("_blob", "")
                if not all(tok in blob for tok in tokens):
                    continue
            results.append(it)
        return results

    def toggle_favorite(self, expr_id: str) -> bool:
        entry = self._by_id.get(expr_id)
        if not entry:
            return False
        entry["favorite"] = not bool(entry.get("favorite"))
        self.save()
        return entry["favorite"]

    def add_custom(
        self,
        pov: str,
        category: str,
        subcategory: str,
        text: str,
        tags_fr: list[str],
    ) -> dict:
        entry = {
            "id": f"custom_{uuid.uuid4().hex[:8]}",
            "pov": pov,
            "category": category.strip() or "Émotions & Micro-expressions",
            "subcategory": subcategory.strip() or "Personnel",
            "text": text.strip(),
            "tags_fr": [t.strip() for t in tags_fr if t.strip()],
            "favorite": True,
            "custom": True,
        }
        self._rebuild_search_blob(entry)
        self._items.insert(0, entry)
        self._by_id[entry["id"]] = entry
        self.save()
        return entry

    def delete_custom(self, expr_id: str) -> bool:
        entry = self._by_id.get(expr_id)
        if not entry or not entry.get("custom"):
            return False
        self._items = [it for it in self._items if it["id"] != expr_id]
        self._by_id.pop(expr_id, None)
        self.save()
        return True
