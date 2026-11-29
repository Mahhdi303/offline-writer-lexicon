# Lexicon — Offline Dictionary, Show-Don't-Tell Phrasebook & Translator

![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square)
![Offline](https://img.shields.io/badge/Mode-100%25%20Offline-2EA043?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-F2B84B?style=flat-square)

**Lexicon** is a 100% offline, dark-mode Windows writing studio—not just a translator. Built for English, French, and bilingual authors, it originated as a personal project to unify everyday writing tools in one distraction-free window and eliminate the ads, slow page loads, and scattered browser tabs that break creative flow.

---

## 📸 Screenshots

### Dictionary & Thesaurus (`EN | FR`, < 10 ms)
![Dictionary & Thesaurus](docs/screenshot-dictionary.png)

### Narrative Phrasebook ("Show, Don't Tell") (`EN | FR`)
![Narrative Phrasebook](docs/screenshot-phrasebook.jpg)

### Offline Bidirectional Translator (`FR ⇄ EN`)
![Offline FR ⇄ EN Translator](docs/screenshot-translator.png)

---

## ✨ Core Features

### 1. Instant Dictionary & Thesaurus (`EN | FR`, < 200 ms)
- **147,306 English words** (Princeton WordNet) and **205,007 French headwords** (WiktionaryX / CNRS + WordNet `omw-1.4/fra`).
- **Sub-10 ms autocomplete** with accent-insensitive matching (`ephemere` → `éphémère`) and typo-tolerant fuzzy search.
- **Rich word cards**: parts of speech, numbered definitions with usage examples, **clickable synonyms & antonyms**, cross-language equivalents, browser-style navigation history (`Alt + Left / Right`), and **offline pronunciation** (Windows SAPI5).
- **Optional global hotkey (`Ctrl + Alt + D`)**: bring Lexicon to the foreground and look up whatever word is in your clipboard.

### 2. Narrative Phrasebook ("Show, Don't Tell") (`EN | FR`)
- **612 English** + **510 native French** crisp, sensory literary phrases (`expressions.json` & `expressions_fr.json`), organized into **8 major categories** and **51 subcategories**.
- Strict separation between **`MAIN POV`** (internal sensation and perception) and **`OTHER POV`** (observed body language and micro-expressions).
- **Instant bilingual search** (accent-insensitive).
- **Grammatical pronoun adapter**: switch between `Auto / I / He / She / They` (EN) or `Auto / Je / Il / Elle / Ils / Elles` (FR) with full verb and gender agreement before **1-click copy**.
- **1-click `⇄ EN` / `⇄ FR` bridge** on every card to jump to the matching category in the other language, plus favorites (`★`) and custom phrase creation (`+ Add`).

### 3. Offline Bidirectional Translator (`FR ⇄ EN`)
- **Word lookup**: fast WordNet `omw-1.4` equivalents grouped by sense; click any English word to open its full Dictionary card.
- **Full-sentence neural translation**: 100% offline via **Argos Translate** (`fr → en` & `en → fr`), paired with matching **Show, Don't Tell** equivalents from your phrasebook and **WordNet register variants**.

### 4. Bilingual Vocabulary Notebook & Live UI Switcher
- Save favorite **EN** and **FR** words in `vocab_list.json`, filter instantly, and export to **Markdown** or **CSV**.
- Switch the entire UI between **English and French (`🌐 EN` / `🌐 FR`)** on the fly without restarting.

---

## 🚀 Installation & Launch (Windows)

1. Install **Python 3.11** (or 3.12) from [python.org](https://www.python.org/downloads/) *(check **"Add Python to PATH"** during setup)*.
2. Download the repository (or the zip from **Releases**) and extract it to a folder.
3. Double-click **`LAUNCH_LEXICON.bat`**:
   - On the **very first launch only** (internet required), it automatically creates `.venv`, installs dependencies, and builds the offline SQLite databases and translation models.
   - Every launch after that is instant and **100% offline**.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl + 1` / `Ctrl + 2` / `Ctrl + 3` | Switch between Dictionary, Phrasebook, and Translator |
| `Ctrl + F` / `Ctrl + L` | Focus the active tab's search input |
| `Down` / `Up` | Navigate autocomplete suggestions |
| `Enter` | Open selected word / Run translation |
| `Esc` | Clear search bar and refocus |
| `Alt + Left` / `Alt + Right` | Dictionary navigation history |
| `Ctrl + Alt + D` | Global clipboard lookup (when enabled in top bar) |

---

## 🤝 Contributing

Want to expand the *Show, Don't Tell* phrasebooks?
Edit `generate_expressions.py` (English) or `generate_expressions_fr.py` (French) and submit a Pull Request! Short, sensory, non-cliché formulations are always welcome.

---

## 📜 Credits & Open-Source Licenses

- Application code: **MIT License** (see [`LICENSE`](LICENSE)).
- [Princeton WordNet](https://wordnet.princeton.edu/) & [Open Multilingual Wordnet (OMW-1.4 / WOLF)](https://omwn.org/) via NLTK.
- [French WiktionaryX / `Kartmaan/french-dictionary`](https://huggingface.co/datasets/Kartmaan/french-dictionary) (CC BY-SA 4.0, CNRS / Franck Sajous).
- [Argos Translate](https://github.com/argosopentech/argos-translate) for offline neural machine translation.
- [PySide6](https://wiki.qt.io/Qt_for_Python) & [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz).
