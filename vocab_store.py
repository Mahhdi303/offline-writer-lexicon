"""Local JSON persistence and Markdown/CSV export for the bilingual vocabulary notebook."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path


class VocabStore:
    """Manages favorite EN and FR words saved in `vocab_list.json`."""

    def __init__(self, filepath: str | Path) -> None:
        self.filepath = Path(filepath)
        self._items: list[dict] = []
        self._by_key: dict[tuple[str, str], dict] = {}
        self.load()

    @staticmethod
    def _key(word: str, lang: str = "en") -> tuple[str, str]:
        return (word.strip().lower(), (lang or "en").lower())

    def load(self) -> None:
        if not self.filepath.exists():
            self._items = []
            self._by_key = {}
            return
        try:
            data = json.loads(self.filepath.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self._items = []
                for item in data:
                    if isinstance(item, dict) and item.get("word"):
                        item.setdefault("lang", "en")
                        self._items.append(item)
            else:
                self._items = []
        except Exception:
            self._items = []
        self._by_key = {self._key(it["word"], it.get("lang", "en")): it for it in self._items}

    def save(self) -> None:
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.filepath.write_text(
            json.dumps(self._items, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def is_favorite(self, word: str, lang: str = "en") -> bool:
        return self._key(word, lang) in self._by_key

    def toggle(
        self,
        word: str,
        pos_summary: str = "",
        top_definition: str = "",
        lang: str = "en",
    ) -> bool:
        """Toggle favorite status. Returns True if added, False if removed."""
        k = self._key(word, lang)
        if not k[0]:
            return False
        if k in self._by_key:
            self._items = [it for it in self._items if self._key(it["word"], it.get("lang", "en")) != k]
            self._by_key.pop(k, None)
            self.save()
            return False

        entry = {
            "word": word.strip(),
            "lang": k[1],
            "pos_summary": pos_summary.strip(),
            "top_definition": top_definition.strip(),
            "added_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self._items.insert(0, entry)
        self._by_key[k] = entry
        self.save()
        return True

    def remove(self, word: str, lang: str = "en") -> bool:
        k = self._key(word, lang)
        if k not in self._by_key:
            return False
        self._items = [it for it in self._items if self._key(it["word"], it.get("lang", "en")) != k]
        self._by_key.pop(k, None)
        self.save()
        return True

    def list_all(self, filter_text: str = "") -> list[dict]:
        q = filter_text.strip().lower()
        if not q:
            return list(self._items)
        return [
            it
            for it in self._items
            if q in it.get("word", "").lower()
            or q in it.get("top_definition", "").lower()
            or q in it.get("pos_summary", "").lower()
            or q in it.get("lang", "en").lower()
        ]

    def count(self) -> int:
        return len(self._items)

    def export_markdown(self, path: str | Path) -> None:
        out_path = Path(path)
        lines = ["# Mon Vocabulaire (EN / FR)\n"]
        for it in self._items:
            word = it.get("word", "")
            lang = it.get("lang", "en").upper()
            pos = it.get("pos_summary", "")
            defn = it.get("top_definition", "")
            added = it.get("added_at", "")
            pos_part = f" *({pos})*" if pos else ""
            lines.append(f"- **[{lang}] {word}**{pos_part} — {defn} *(ajouté le {added})*")
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def export_csv(self, path: str | Path) -> None:
        out_path = Path(path)
        with out_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Language", "Word", "Part of Speech", "Definition", "Added At"])
            for it in self._items:
                writer.writerow(
                    [
                        it.get("lang", "en").upper(),
                        it.get("word", ""),
                        it.get("pos_summary", ""),
                        it.get("top_definition", ""),
                        it.get("added_at", ""),
                    ]
                )
