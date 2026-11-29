"""Offline English Dictionary, Thesaurus & Vocabulary Notebook (PySide6)."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

from PySide6.QtCore import QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QKeySequence, QPalette, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from build_lexicon import DB_PATH, build_database
from build_lexicon_fr import FR_LEXICON_PATH, build_french_database
from generate_expressions import EXPRESSIONS_PATH, generate_expressions_file
from generate_expressions_fr import EXPRESSIONS_FR_PATH, generate_expressions_fr_file
from hotkey_win import GlobalHotkeyManager, bring_to_front
from i18n import get_lang, set_lang, tr
from lexicon_engine import LexiconEngine
from phrasebook_store import PhrasebookStore
from phrasebook_view import PhrasebookWidget
from setup_translator import FR_DB_PATH, build_fr_en_db
from translator_engine import TranslatorEngine
from translator_view import TranslatorWidget
from tts_service import TTSService
from vocab_store import VocabStore

BASE_DIR = Path(__file__).resolve().parent
VOCAB_PATH = BASE_DIR / "vocab_list.json"

POS_COLORS = {
    "Noun": ("#6EC1E4", "#1A2933"),
    "Verb": ("#7AD6A3", "#1A2E24"),
    "Adjective": ("#F2B84B", "#2F2617"),
    "Adverb": ("#C59BF2", "#261E33"),
    "Nom": ("#6EC1E4", "#1A2933"),
    "Verbe": ("#7AD6A3", "#1A2E24"),
    "Adjectif": ("#F2B84B", "#2F2617"),
    "Adverbe": ("#C59BF2", "#261E33"),
}

STYLESHEET = """
QMainWindow, QWidget#CentralRoot {
    background-color: #121316;
    color: #F0F2F5;
    font-family: "Segoe UI", "Inter", sans-serif;
}

QFrame#TopBar {
    background-color: #16181D;
    border-bottom: 1px solid #252932;
}

QPushButton {
    background-color: #1E2128;
    color: #E2E6EE;
    border: 1px solid #2D323E;
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 13px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #262A34;
    border-color: #3D4454;
}
QPushButton:pressed {
    background-color: #1A1D24;
}
QPushButton:disabled {
    color: #565E6E;
    background-color: #17191E;
    border-color: #22262E;
}

QPushButton#NavTab {
    background-color: transparent;
    border: 1px solid transparent;
    color: #9AA3B2;
    padding: 6px 14px;
    font-weight: 600;
}
QPushButton#NavTab:hover {
    color: #F0F2F5;
    background-color: #1D2028;
}
QPushButton#NavTab[active="true"] {
    background-color: #202632;
    color: #6EC1E4;
    border: 1px solid #2E4657;
}

QPushButton#HotkeyBtn {
    color: #9AA3B2;
    font-size: 12px;
    padding: 5px 10px;
}
QPushButton#HotkeyBtn[active="true"] {
    background-color: #192A33;
    color: #6EC1E4;
    border-color: #325C73;
}

QPushButton#FavBtn[active="true"] {
    background-color: #2D2414;
    color: #F2B84B;
    border-color: #664D1E;
}

QPushButton#PrimaryActionBtn {
    background-color: #1B2933;
    color: #6EC1E4;
    border-color: #2C4859;
}
QPushButton#PrimaryActionBtn:hover {
    background-color: #223542;
}

QLineEdit#SearchInput {
    background-color: #21242B;
    color: #F0F2F5;
    border: 1.5px solid #2E333F;
    border-radius: 10px;
    padding: 11px 16px;
    font-size: 16px;
    selection-background-color: #2B5B73;
}
QLineEdit#SearchInput:focus {
    border-color: #6EC1E4;
    background-color: #232730;
}

QLineEdit#VocabFilter {
    background-color: #21242B;
    color: #F0F2F5;
    border: 1px solid #2E333F;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
}
QLineEdit#VocabFilter:focus {
    border-color: #6EC1E4;
}

QListWidget#AutocompletePopup {
    background-color: #1B1E24;
    border: 1px solid #353B48;
    border-radius: 10px;
    padding: 4px;
    outline: none;
}
QListWidget#AutocompletePopup::item {
    border-radius: 6px;
    padding: 2px;
    margin: 1px 0px;
}
QListWidget#AutocompletePopup::item:selected {
    background-color: #243340;
}
QListWidget#AutocompletePopup::item:hover {
    background-color: #222630;
}

QFrame#WordHeaderCard {
    background-color: #1A1C21;
    border: 1px solid #282C36;
    border-radius: 12px;
}

QTextBrowser#ContentBrowser {
    background-color: #1A1C21;
    border: 1px solid #282C36;
    border-radius: 12px;
    padding: 8px 14px;
    selection-background-color: #2B5B73;
}

QListWidget#VocabList {
    background-color: #1A1C21;
    border: 1px solid #282C36;
    border-radius: 12px;
    padding: 6px;
    outline: none;
}
QListWidget#VocabList::item {
    border-bottom: 1px solid #232730;
    padding: 4px;
    border-radius: 6px;
}
QListWidget#VocabList::item:hover {
    background-color: #20242C;
}

QLabel#StatusBadge {
    color: #8B94A5;
    font-size: 12px;
    padding: 3px 8px;
    background-color: #1A1D24;
    border: 1px solid #272B35;
    border-radius: 6px;
}

QLabel#LatencyBadge {
    color: #6EC1E4;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 8px;
    background-color: #17232B;
    border: 1px solid #253D4C;
    border-radius: 6px;
}

QScrollBar:vertical {
    background: #16181D;
    width: 10px;
    border-radius: 5px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #303642;
    min-height: 28px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #424A5B;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


class SuggestionRow(QWidget):
    """Custom row widget inside the autocomplete dropdown."""

    def __init__(self, item: dict) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)

        word_lbl = QLabel(item["word"])
        word_lbl.setStyleSheet("color: #F0F2F5; font-size: 14px; font-weight: 600; background: transparent;")
        layout.addWidget(word_lbl)

        if item.get("fuzzy"):
            fuzzy_lbl = QLabel("orthographe proche")
            fuzzy_lbl.setStyleSheet(
                "color: #F2B84B; font-size: 11px; background-color: #2D2414; "
                "border: 1px solid #59431B; border-radius: 4px; padding: 1px 6px;"
            )
            layout.addWidget(fuzzy_lbl)

        layout.addStretch()

        pos_text = item.get("pos_summary", "")
        if pos_text:
            pos_lbl = QLabel(pos_text)
            pos_lbl.setStyleSheet("color: #8E98A8; font-size: 12px; background: transparent;")
            layout.addWidget(pos_lbl)


class VocabRowWidget(QWidget):
    """Row widget for an entry in the personal vocabulary tab."""

    open_requested = Signal(str, str)
    delete_requested = Signal(str, str)

    def __init__(self, entry: dict) -> None:
        super().__init__()
        self._word = entry["word"]
        self._lang = entry.get("lang", "en").lower()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        text_col = QVBoxLayout()
        text_col.setSpacing(3)

        top_line = QHBoxLayout()
        top_line.setSpacing(8)

        lang_fg, lang_bg, lang_bd = (
            ("#7AD6A3", "#1A2E24", "#2B543E")
            if self._lang == "fr"
            else ("#6EC1E4", "#182833", "#29485C")
        )
        lang_lbl = QLabel(self._lang.upper())
        lang_lbl.setStyleSheet(
            f"color: {lang_fg}; background-color: {lang_bg}; border: 1px solid {lang_bd}; "
            "border-radius: 4px; padding: 1px 6px; font-size: 10.5px; font-weight: 700;"
        )
        top_line.addWidget(lang_lbl)

        word_lbl = QLabel(self._word)
        word_lbl.setStyleSheet("color: #6EC1E4; font-size: 15px; font-weight: 700; background: transparent;")
        top_line.addWidget(word_lbl)

        pos = entry.get("pos_summary", "")
        if pos:
            pos_lbl = QLabel(pos)
            pos_lbl.setStyleSheet(
                "color: #F2B84B; font-size: 11px; font-weight: 600; background-color: #2B2315; "
                "border: 1px solid #4D3D1E; border-radius: 4px; padding: 1px 6px;"
            )
            top_line.addWidget(pos_lbl)

        added = entry.get("added_at", "")
        if added:
            date_lbl = QLabel(added)
            date_lbl.setStyleSheet("color: #6E7685; font-size: 11px; background: transparent;")
            top_line.addWidget(date_lbl)

        top_line.addStretch()
        text_col.addLayout(top_line)

        defn = entry.get("top_definition", "")
        if defn:
            def_lbl = QLabel(defn)
            def_lbl.setWordWrap(True)
            def_lbl.setStyleSheet("color: #C7CEDB; font-size: 13px; background: transparent;")
            text_col.addWidget(def_lbl)

        layout.addLayout(text_col, 1)

        open_btn = QPushButton(tr("vocab_open"))
        open_btn.setCursor(Qt.PointingHandCursor)
        open_btn.clicked.connect(lambda: self.open_requested.emit(self._word, self._lang))
        layout.addWidget(open_btn)

        del_btn = QPushButton("✕")
        del_btn.setToolTip(tr("vocab_del_tip"))
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.setFixedWidth(34)
        del_btn.setStyleSheet(
            "QPushButton { color: #E88388; border-color: #3D282C; } "
            "QPushButton:hover { background-color: #362024; }"
        )
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._word, self._lang))
        layout.addWidget(del_btn)


class DictionaryWindow(QMainWindow):
    """Main desktop window for the offline bilingual dictionary, phrasebook & translator."""

    def __init__(
        self,
        engine: LexiconEngine,
        tts: TTSService,
        vocab: VocabStore,
        phrasebook: PhrasebookStore | None = None,
        translator: TranslatorEngine | None = None,
        engine_fr: LexiconEngine | None = None,
        phrasebook_fr: PhrasebookStore | None = None,
    ) -> None:
        super().__init__()
        self.engine_en = engine
        self.engine_fr = engine_fr
        self._dict_lang = "en"
        self.tts = tts
        self.vocab = vocab
        self.phrasebook = phrasebook or PhrasebookStore(EXPRESSIONS_PATH)
        self.phrasebook_fr = phrasebook_fr or (
            PhrasebookStore(EXPRESSIONS_FR_PATH) if EXPRESSIONS_FR_PATH.exists() else None
        )
        self.translator = translator or TranslatorEngine(FR_DB_PATH, self.engine_en, self.phrasebook)
        self.hotkey_mgr = GlobalHotkeyManager(QApplication.instance())
        self.hotkey_mgr.triggered.connect(self._on_global_hotkey)

        self._history: list[tuple[str, str]] = []
        self._history_idx: int = -1
        self._current_detail: dict | None = None
        self._suppress_search_events = False
        self._pending_fr_query: str = ""

        self.setWindowTitle(tr("window_title"))
        self.resize(1120, 770)
        self.setMinimumSize(820, 580)

        self._build_ui()
        self._bind_shortcuts()
        self._show_welcome()
        self._refresh_vocab_tab()
        self._update_nav_buttons()

        QTimer.singleShot(50, self.search_input.setFocus)

    @property
    def engine(self) -> LexiconEngine:
        if self._dict_lang == "fr":
            return self._get_fr_engine()
        return self.engine_en

    def _get_fr_engine(self) -> LexiconEngine:
        if self.engine_fr is None:
            if not FR_LEXICON_PATH.exists():
                build_french_database(FR_LEXICON_PATH)
            self.engine_fr = LexiconEngine(FR_LEXICON_PATH)
        return self.engine_fr

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("CentralRoot")
        self.setCentralWidget(root)

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # --- Top Bar ---
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 10, 16, 10)
        top_layout.setSpacing(8)

        self.back_btn = QPushButton("←")
        self.back_btn.setToolTip(tr("back_tip"))
        self.back_btn.setFixedWidth(36)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.clicked.connect(self._go_back)
        top_layout.addWidget(self.back_btn)

        self.fwd_btn = QPushButton("→")
        self.fwd_btn.setToolTip(tr("fwd_tip"))
        self.fwd_btn.setFixedWidth(36)
        self.fwd_btn.setCursor(Qt.PointingHandCursor)
        self.fwd_btn.clicked.connect(self._go_forward)
        top_layout.addWidget(self.fwd_btn)

        top_layout.addSpacing(8)

        self.tab_dict_btn = QPushButton(tr("tab_dict"))
        self.tab_dict_btn.setObjectName("NavTab")
        self.tab_dict_btn.setProperty("active", "true")
        self.tab_dict_btn.setCursor(Qt.PointingHandCursor)
        self.tab_dict_btn.clicked.connect(lambda: self._switch_tab(0))
        top_layout.addWidget(self.tab_dict_btn)

        self.tab_phrase_btn = QPushButton(tr("tab_phrase"))
        self.tab_phrase_btn.setObjectName("NavTab")
        self.tab_phrase_btn.setProperty("active", "false")
        self.tab_phrase_btn.setCursor(Qt.PointingHandCursor)
        self.tab_phrase_btn.clicked.connect(lambda: self._switch_tab(1))
        top_layout.addWidget(self.tab_phrase_btn)

        self.tab_trans_btn = QPushButton(tr("tab_trans"))
        self.tab_trans_btn.setObjectName("NavTab")
        self.tab_trans_btn.setProperty("active", "false")
        self.tab_trans_btn.setToolTip(tr("tab_trans_tip"))
        self.tab_trans_btn.setCursor(Qt.PointingHandCursor)
        self.tab_trans_btn.clicked.connect(lambda: self._switch_tab(2))
        top_layout.addWidget(self.tab_trans_btn)

        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFixedHeight(18)
        sep.setStyleSheet("color: #2B303C;")
        top_layout.addWidget(sep)

        self.tab_vocab_btn = QPushButton(tr("tab_vocab", n=self.vocab.count()))
        self.tab_vocab_btn.setObjectName("NavTab")
        self.tab_vocab_btn.setProperty("active", "false")
        self.tab_vocab_btn.setCursor(Qt.PointingHandCursor)
        self.tab_vocab_btn.clicked.connect(lambda: self._switch_tab(3))
        top_layout.addWidget(self.tab_vocab_btn)

        top_layout.addStretch()

        self.latency_badge = QLabel(tr("ready"))
        self.latency_badge.setObjectName("LatencyBadge")
        top_layout.addWidget(self.latency_badge)

        count_fmt = f"{self.engine.word_count:,}".replace(",", " ")
        self.status_badge = QLabel(tr("status_offline", count=count_fmt))
        self.status_badge.setObjectName("StatusBadge")
        top_layout.addWidget(self.status_badge)

        self.hotkey_btn = QPushButton(tr("hotkey_off"))
        self.hotkey_btn.setObjectName("HotkeyBtn")
        self.hotkey_btn.setProperty("active", "false")
        self.hotkey_btn.setCursor(Qt.PointingHandCursor)
        self.hotkey_btn.setToolTip(tr("hotkey_tip"))
        self.hotkey_btn.clicked.connect(self._toggle_global_hotkey)
        top_layout.addWidget(self.hotkey_btn)

        self.lang_btn = QPushButton(tr("lang_btn"))
        self.lang_btn.setObjectName("HotkeyBtn")
        self.lang_btn.setToolTip(tr("lang_tip"))
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.clicked.connect(self._toggle_ui_language)
        top_layout.addWidget(self.lang_btn)

        root_layout.addWidget(top_bar)

        # --- Stacked Pages ---
        self.stack = QStackedWidget()
        root_layout.addWidget(self.stack, 1)

        # Page 0: Dictionary
        self.dict_page = QWidget()
        dict_layout = QVBoxLayout(self.dict_page)
        dict_layout.setContentsMargins(20, 16, 20, 18)
        dict_layout.setSpacing(14)

        # Search row with EN | FR toggle
        search_row = QHBoxLayout()
        search_row.setSpacing(8)

        self.dict_lang_btns: dict[str, QPushButton] = {}
        for code, label in (("en", "EN"), ("fr", "FR")):
            dbtn = QPushButton(label)
            dbtn.setFixedSize(44, 42)
            dbtn.setCursor(Qt.PointingHandCursor)
            dbtn.setStyleSheet(
                "QPushButton { background-color: #1E2128; color: #9AA3B2; border: 1.5px solid #2E333F; "
                "border-radius: 8px; font-size: 13px; font-weight: 700; padding: 0; } "
                "QPushButton[active='true'] { background-color: #1B2D38; color: #6EC1E4; border-color: #3E6D87; }"
            )
            dbtn.setProperty("active", "true" if code == self._dict_lang else "false")
            dbtn.clicked.connect(lambda _=False, c=code: self.set_dict_lang(c))
            search_row.addWidget(dbtn)
            self.dict_lang_btns[code] = dbtn

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText(
            tr("search_placeholder_fr") if self._dict_lang == "fr" else tr("search_placeholder")
        )
        self.search_input.setClearButtonEnabled(False)
        self.search_input.textChanged.connect(self._on_search_text_changed)
        self.search_input.installEventFilter(self)
        search_row.addWidget(self.search_input, 1)

        dict_layout.addLayout(search_row)

        # Smart French-detection suggestion banner (hidden unless likely French input)
        self.fr_suggest_bar = QFrame()
        self.fr_suggest_bar.setStyleSheet(
            "QFrame { background-color: #192630; border: 1px solid #2C4C61; border-radius: 8px; }"
        )
        fr_bar_layout = QHBoxLayout(self.fr_suggest_bar)
        fr_bar_layout.setContentsMargins(12, 6, 10, 6)
        fr_bar_layout.setSpacing(10)

        self.fr_suggest_lbl = QLabel("Ce texte semble être en français.")
        self.fr_suggest_lbl.setStyleSheet("color: #B7D8EA; font-size: 13px; border: none; background: transparent;")
        fr_bar_layout.addWidget(self.fr_suggest_lbl, 1)

        self.fr_open_dico_btn = QPushButton(tr("fr_open_dico_btn"))
        self.fr_open_dico_btn.setCursor(Qt.PointingHandCursor)
        self.fr_open_dico_btn.clicked.connect(self._open_in_fr_dict_from_search)
        fr_bar_layout.addWidget(self.fr_open_dico_btn)

        self.fr_suggest_btn = QPushButton("Traduire FR → EN")
        self.fr_suggest_btn.setObjectName("PrimaryActionBtn")
        self.fr_suggest_btn.setCursor(Qt.PointingHandCursor)
        self.fr_suggest_btn.clicked.connect(self._jump_to_translator_from_search)
        fr_bar_layout.addWidget(self.fr_suggest_btn)

        self.fr_suggest_bar.hide()
        dict_layout.addWidget(self.fr_suggest_bar)

        # Word Header Card
        self.header_card = QFrame()
        self.header_card.setObjectName("WordHeaderCard")
        header_layout = QHBoxLayout(self.header_card)
        header_layout.setContentsMargins(18, 14, 18, 14)
        header_layout.setSpacing(12)

        title_col = QVBoxLayout()
        title_col.setSpacing(6)
        self.word_title_lbl = QLabel("")
        self.word_title_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.word_title_lbl.setStyleSheet("color: #F5F7FA; font-size: 28px; font-weight: 700;")
        title_col.addWidget(self.word_title_lbl)

        self.pos_pills_lbl = QLabel("")
        self.pos_pills_lbl.setTextFormat(Qt.RichText)
        title_col.addWidget(self.pos_pills_lbl)
        header_layout.addLayout(title_col, 1)

        self.speak_btn = QPushButton(tr("speak"))
        self.speak_btn.setObjectName("PrimaryActionBtn")
        self.speak_btn.setCursor(Qt.PointingHandCursor)
        self.speak_btn.clicked.connect(self._speak_current)
        header_layout.addWidget(self.speak_btn)

        self.copy_btn = QPushButton(tr("copy"))
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.clicked.connect(self._copy_current)
        header_layout.addWidget(self.copy_btn)

        self.fav_btn = QPushButton(tr("fav_off"))
        self.fav_btn.setObjectName("FavBtn")
        self.fav_btn.setProperty("active", "false")
        self.fav_btn.setCursor(Qt.PointingHandCursor)
        self.fav_btn.clicked.connect(self._toggle_favorite)
        header_layout.addWidget(self.fav_btn)

        self.header_card.hide()
        dict_layout.addWidget(self.header_card)

        # Content Browser
        self.browser = QTextBrowser()
        self.browser.setObjectName("ContentBrowser")
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self._on_anchor_clicked)
        dict_layout.addWidget(self.browser, 1)

        self.stack.addWidget(self.dict_page)

        # Page 1: Phrasier Narratif
        self.phrasebook_view = PhrasebookWidget(self.phrasebook, self.phrasebook_fr)
        self.stack.addWidget(self.phrasebook_view)

        # Page 2: Traducteur FR -> EN
        self.translator_view = TranslatorWidget(self.translator)
        self.translator_view.open_english_word.connect(self._open_word_from_translator)
        self.stack.addWidget(self.translator_view)

        # Page 3: Mon Vocabulaire
        self.vocab_page = QWidget()
        vocab_layout = QVBoxLayout(self.vocab_page)
        vocab_layout.setContentsMargins(20, 16, 20, 18)
        vocab_layout.setSpacing(12)

        vocab_top = QHBoxLayout()
        vocab_top.setSpacing(10)

        self.vocab_filter = QLineEdit()
        self.vocab_filter.setObjectName("VocabFilter")
        self.vocab_filter.setPlaceholderText(tr("vocab_filter"))
        self.vocab_filter.textChanged.connect(self._refresh_vocab_tab)
        vocab_top.addWidget(self.vocab_filter, 1)

        self.export_md_btn = QPushButton(tr("export_md"))
        self.export_md_btn.setCursor(Qt.PointingHandCursor)
        self.export_md_btn.clicked.connect(self._export_markdown)
        vocab_top.addWidget(self.export_md_btn)

        self.export_csv_btn = QPushButton(tr("export_csv"))
        self.export_csv_btn.setCursor(Qt.PointingHandCursor)
        self.export_csv_btn.clicked.connect(self._export_csv)
        vocab_top.addWidget(self.export_csv_btn)

        vocab_layout.addLayout(vocab_top)

        self.vocab_list = QListWidget()
        self.vocab_list.setObjectName("VocabList")
        self.vocab_list.itemDoubleClicked.connect(self._on_vocab_double_clicked)
        vocab_layout.addWidget(self.vocab_list, 1)

        self.vocab_empty_lbl = QLabel(tr("vocab_empty"))
        self.vocab_empty_lbl.setAlignment(Qt.AlignCenter)
        self.vocab_empty_lbl.setStyleSheet("color: #8E98A8; font-size: 14px; padding: 30px;")
        vocab_layout.addWidget(self.vocab_empty_lbl)

        self.stack.addWidget(self.vocab_page)

        # Floating autocomplete popup anchored inside dict_page
        self.popup = QListWidget(self.dict_page)
        self.popup.setObjectName("AutocompletePopup")
        self.popup.setFocusPolicy(Qt.NoFocus)
        self.popup.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.popup.itemClicked.connect(self._on_popup_item_clicked)
        self.popup.hide()

    def _bind_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+F"), self, activated=self._focus_search)
        QShortcut(QKeySequence("Ctrl+L"), self, activated=self._focus_search)
        QShortcut(QKeySequence("Ctrl+1"), self, activated=lambda: self._switch_tab(0))
        QShortcut(QKeySequence("Ctrl+2"), self, activated=lambda: self._switch_tab(1))
        QShortcut(QKeySequence("Ctrl+3"), self, activated=lambda: self._switch_tab(2))
        QShortcut(QKeySequence("Alt+Left"), self, activated=self._go_back)
        QShortcut(QKeySequence("Alt+Right"), self, activated=self._go_forward)

    def _focus_search(self) -> None:
        idx = self.stack.currentIndex()
        if idx == 1:
            self.phrasebook_view.search_input.setFocus()
            self.phrasebook_view.search_input.selectAll()
        elif idx == 2:
            self.translator_view.input_edit.setFocus()
            self.translator_view.input_edit.selectAll()
        elif idx == 3:
            self.vocab_filter.setFocus()
            self.vocab_filter.selectAll()
        else:
            self._switch_tab(0)
            self.search_input.setFocus()
            self.search_input.selectAll()

    def _switch_tab(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        self.tab_dict_btn.setProperty("active", "true" if index == 0 else "false")
        self.tab_phrase_btn.setProperty("active", "true" if index == 1 else "false")
        self.tab_trans_btn.setProperty("active", "true" if index == 2 else "false")
        self.tab_vocab_btn.setProperty("active", "true" if index == 3 else "false")
        for btn in (self.tab_dict_btn, self.tab_phrase_btn, self.tab_trans_btn, self.tab_vocab_btn):
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if index != 0:
            self.popup.hide()
        if index == 1:
            QTimer.singleShot(20, self.phrasebook_view._relayout_phrase_items)
        elif index == 2:
            QTimer.singleShot(20, self.translator_view.input_edit.setFocus)
        elif index == 3:
            self._refresh_vocab_tab()

    # --- Event handling for search & layout ---

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.popup.isVisible():
            self._position_popup()

    def eventFilter(self, obj, event) -> bool:
        if obj is self.search_input and event.type() == QEvent.KeyPress:
            key = event.key()
            if key == Qt.Key_Down:
                if not self.popup.isVisible() and self.search_input.text().strip():
                    self._update_autocomplete(self.search_input.text())
                if self.popup.isVisible() and self.popup.count() > 0:
                    cur = self.popup.currentRow()
                    nxt = 0 if cur < 0 else min(cur + 1, self.popup.count() - 1)
                    self.popup.setCurrentRow(nxt)
                return True
            if key == Qt.Key_Up:
                if self.popup.isVisible() and self.popup.count() > 0:
                    cur = self.popup.currentRow()
                    prv = max(cur - 1, 0)
                    self.popup.setCurrentRow(prv)
                return True
            if key in (Qt.Key_Return, Qt.Key_Enter):
                self._commit_search()
                return True
            if key == Qt.Key_Escape:
                self.popup.hide()
                self._suppress_search_events = True
                self.search_input.clear()
                self._suppress_search_events = False
                self.search_input.setFocus()
                return True
        return super().eventFilter(obj, event)

    def _position_popup(self) -> None:
        pos = self.search_input.pos()
        width = self.search_input.width()
        row_h = 34
        visible_rows = min(self.popup.count(), 10)
        height = max(44, visible_rows * row_h + 10)
        self.popup.setGeometry(pos.x(), pos.y() + self.search_input.height() + 4, width, height)
        self.popup.raise_()

    def set_dict_lang(self, lang: str, refresh_search: bool = True) -> None:
        if lang not in ("en", "fr"):
            return
        if self._dict_lang == lang:
            return
        self._dict_lang = lang
        for k, btn in self.dict_lang_btns.items():
            btn.setProperty("active", "true" if k == lang else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # Ensure FR engine loads lazily on demand
        active_eng = self.engine
        count_fmt = f"{active_eng.word_count:,}".replace(",", " ")
        self.status_badge.setText(tr("status_offline", count=count_fmt))
        self.search_input.setPlaceholderText(
            tr("search_placeholder_fr") if lang == "fr" else tr("search_placeholder")
        )
        self.popup.hide()
        self.fr_suggest_bar.hide()

        if refresh_search and self.search_input.text().strip():
            self._update_autocomplete(self.search_input.text())
        elif self._current_detail is None:
            self._show_welcome()

    def _on_search_text_changed(self, text: str) -> None:
        if self._suppress_search_events:
            return
        self._update_autocomplete(text)

    def _update_autocomplete(self, text: str) -> None:
        q = text.strip()
        if not q:
            self.popup.hide()
            self.popup.clear()
            self.fr_suggest_bar.hide()
            self.latency_badge.setText(tr("ready"))
            return

        if self._dict_lang == "en" and not self.engine_en.has_word(q) and self.translator.is_likely_french(q):
            self._pending_fr_query = q
            preview = q if len(q) <= 32 else q[:29] + "…"
            self.fr_suggest_lbl.setText(tr("fr_detected", preview=preview))
            self.fr_open_dico_btn.setText(tr("fr_open_dico_btn"))
            self.fr_suggest_btn.setText(tr("fr_translate_btn"))
            self.fr_suggest_bar.show()
        else:
            self.fr_suggest_bar.hide()

        matches, elapsed_ms, is_fuzzy = self.engine.autocomplete(q, limit=14)
        self.latency_badge.setText(f"{elapsed_ms:.2f} ms" + (f" · {tr('fuzzy')}" if is_fuzzy else ""))

        self.popup.clear()
        if not matches:
            self.popup.hide()
            return

        for item in matches:
            lw_item = QListWidgetItem(self.popup)
            lw_item.setData(Qt.UserRole, item["word"])
            lw_item.setSizeHint(QSize(0, 34))
            row_widget = SuggestionRow(item)
            self.popup.addItem(lw_item)
            self.popup.setItemWidget(lw_item, row_widget)

        self.popup.setCurrentRow(0)
        self._position_popup()
        self.popup.show()

    def _on_popup_item_clicked(self, item: QListWidgetItem) -> None:
        word = item.data(Qt.UserRole)
        if word:
            self._select_word(word)

    def _commit_search(self) -> None:
        q = self.search_input.text().strip()
        if self.popup.isVisible() and self.popup.currentItem() is not None:
            word = self.popup.currentItem().data(Qt.UserRole)
            if word:
                self._select_word(word)
                return

        if not q:
            return

        if self.engine.has_word(q):
            self._select_word(q)
            return

        matches, elapsed_ms, _ = self.engine.autocomplete(q, limit=1)
        self.latency_badge.setText(f"{elapsed_ms:.2f} ms")
        if matches:
            self._select_word(matches[0]["word"])
        else:
            self.popup.hide()
            self._show_not_found(q)

    # --- Navigation & Rendering ---

    def _select_word(
        self, word: str, record_history: bool = True, lang: str | None = None
    ) -> None:
        target_lang = (lang or self._dict_lang).lower()
        if target_lang != self._dict_lang:
            self.set_dict_lang(target_lang, refresh_search=False)

        detail = self.engine.get_word_detail(word)
        if not detail:
            self._show_not_found(word)
            return

        self.popup.hide()
        self.fr_suggest_bar.hide()
        self._switch_tab(0)

        canonical = detail["word"]
        self._suppress_search_events = True
        self.search_input.setText(canonical)
        self.search_input.setCursorPosition(len(canonical))
        self._suppress_search_events = False

        if record_history:
            if self._history_idx < len(self._history) - 1:
                self._history = self._history[: self._history_idx + 1]
            if not self._history or (
                self._history[-1][0].lower() != canonical.lower()
                or self._history[-1][1] != target_lang
            ):
                self._history.append((canonical, target_lang))
                self._history_idx = len(self._history) - 1

        self._current_detail = detail
        self._render_word_detail(detail)
        self._update_nav_buttons()

    def _go_back(self) -> None:
        if self._history_idx > 0:
            self._history_idx -= 1
            w, lang = self._history[self._history_idx]
            self._select_word(w, record_history=False, lang=lang)

    def _go_forward(self) -> None:
        if self._history_idx < len(self._history) - 1:
            self._history_idx += 1
            w, lang = self._history[self._history_idx]
            self._select_word(w, record_history=False, lang=lang)

    def _update_nav_buttons(self) -> None:
        self.back_btn.setEnabled(self._history_idx > 0)
        self.fwd_btn.setEnabled(self._history_idx < len(self._history) - 1)

    def _open_in_fr_dict_from_search(self) -> None:
        q = self._pending_fr_query or self.search_input.text().strip()
        if not q:
            return
        self.set_dict_lang("fr", refresh_search=False)
        if self.engine.has_word(q):
            self._select_word(q, lang="fr")
        else:
            matches, _, _ = self.engine.autocomplete(q, limit=1)
            if matches:
                self._select_word(matches[0]["word"], lang="fr")
            else:
                self._update_autocomplete(q)

    def _jump_to_translator_from_search(self) -> None:
        q = self._pending_fr_query or self.search_input.text().strip()
        if not q:
            return
        self.popup.hide()
        self._switch_tab(2)
        self.translator_view.translate_external(q)

    def _open_word_from_translator(self, word: str) -> None:
        if self.engine_en.has_word(word):
            self._select_word(word, lang="en")
        else:
            matches, _, _ = self.engine_en.autocomplete(word, limit=1)
            if matches:
                self._select_word(matches[0]["word"], lang="en")
            else:
                self.set_dict_lang("en", refresh_search=False)
                self._switch_tab(0)
                self._show_not_found(word)

    def _on_anchor_clicked(self, url) -> None:
        raw = url.toString()
        if raw.startswith("translate:"):
            target = unquote(raw[10:])
            self._switch_tab(2)
            self.translator_view.translate_external(target)
            return
        if raw.startswith("en:"):
            target = unquote(raw[3:])
            self._open_word_from_translator(target)
            return
        if raw.startswith("word:"):
            target = unquote(raw[5:])
            if self.engine.has_word(target):
                self._select_word(target)
            else:
                matches, _, _ = self.engine.autocomplete(target, limit=1)
                if matches:
                    self._select_word(matches[0]["word"])

    def _render_word_detail(self, detail: dict) -> None:
        word = detail["word"]
        pos_list = detail.get("pos_list", [])
        self.word_title_lbl.setText(word)

        pills_html = []
        for pos in pos_list:
            fg, bg = POS_COLORS.get(pos, ("#6EC1E4", "#1A2933"))
            pills_html.append(
                f"<span style='background-color:{bg}; color:{fg}; "
                f"padding:2px 9px; border-radius:4px; font-size:12px; font-weight:600;'>"
                f"{html.escape(pos)}</span>"
            )
        if detail.get("gender"):
            pills_html.append(
                f"<span style='background-color:#22252E; color:#9AA3B2; "
                f"padding:2px 8px; border-radius:4px; font-size:11.5px;'>"
                f"{html.escape(detail['gender'])}</span>"
            )
        self.pos_pills_lbl.setText("&nbsp;&nbsp;".join(pills_html))
        self.header_card.show()
        self._update_fav_button()

        sections: list[str] = []
        senses_by_pos: dict = detail.get("senses_by_pos", {})

        for pos in pos_list:
            senses = senses_by_pos.get(pos, [])
            if not senses:
                continue
            fg, _ = POS_COLORS.get(pos, ("#6EC1E4", "#1A2933"))
            sections.append(
                f"<h2 style='color:{fg}; font-size:15px; font-weight:700; "
                f"text-transform:uppercase; letter-spacing:1px; margin-top:18px; margin-bottom:10px; "
                f"border-bottom:1px solid #282C36; padding-bottom:4px;'>"
                f"{html.escape(pos)} <span style='color:#6E7685; font-size:12px; font-weight:500;'>"
                f"({len(senses)})</span></h2>"
            )

            for idx, sense in enumerate(senses, start=1):
                defn = html.escape(sense.get("definition", ""))
                examples = sense.get("examples", [])
                syns = sense.get("synonyms", [])
                ants = sense.get("antonyms", [])

                block = [
                    f"<div style='margin-bottom:14px;'>",
                    f"<div style='font-size:15px; line-height:1.5; color:#F0F2F5;'>"
                    f"<span style='color:#6EC1E4; font-weight:700;'>{idx}.</span> {defn}</div>",
                ]

                if examples:
                    ex_lines = "".join(
                        f"<div style='color:#A2ACBD; font-style:italic; font-size:13.5px; "
                        f"margin-top:4px; margin-left:18px;'>“{html.escape(ex)}”</div>"
                        for ex in examples
                    )
                    block.append(ex_lines)

                if syns:
                    links = ", ".join(self._word_link_html(s, "#6EC1E4") for s in syns)
                    block.append(
                        f"<div style='margin-top:6px; margin-left:18px; font-size:13px; color:#8A94A6;'>"
                        f"<span style='color:#7E8899; font-weight:600;'>{html.escape(tr('synonyms_lbl'))}</span> {links}</div>"
                    )

                if ants:
                    links = ", ".join(self._word_link_html(a, "#E88388") for a in ants)
                    block.append(
                        f"<div style='margin-top:4px; margin-left:18px; font-size:13px; color:#8A94A6;'>"
                        f"<span style='color:#C4757A; font-weight:600;'>{html.escape(tr('antonyms_lbl'))}</span> {links}</div>"
                    )

                block.append("</div>")
                sections.append("".join(block))

        # French WordNet Synonyms grouped by sense + Antonyms + English equivalents
        syn_groups = detail.get("synonyms_by_sense", [])
        if syn_groups:
            sections.append(
                "<h2 style='color:#6EC1E4; font-size:14px; font-weight:700; "
                "text-transform:uppercase; letter-spacing:1px; margin-top:20px; margin-bottom:10px; "
                "border-bottom:1px solid #282C36; padding-bottom:4px;'>"
                f"{html.escape(tr('synonyms_lbl').rstrip(' :'))}</h2>"
            )
            for grp in syn_groups:
                links = ", ".join(self._word_link_html(s, "#6EC1E4") for s in grp.get("synonyms", []))
                hint = html.escape(grp.get("en_hint", ""))
                gpos = html.escape(grp.get("pos", ""))
                sections.append(
                    f"<div style='margin-bottom:7px; font-size:13.5px; line-height:1.55;'>"
                    f"<span style='color:#F2B84B; font-weight:600;'>[{gpos}]</span> "
                    f"<span style='color:#7E8899; font-size:12px;'>({hint})</span> : {links}</div>"
                )

        fr_ants = detail.get("antonyms", [])
        if fr_ants:
            links = ", ".join(self._word_link_html(a, "#E88388") for a in fr_ants)
            sections.append(
                f"<div style='margin-top:10px; font-size:13.5px;'>"
                f"<span style='color:#C4757A; font-weight:700;'>{html.escape(tr('antonyms_lbl'))}</span> {links}</div>"
            )

        en_eq = detail.get("en_equivalents", [])
        if en_eq:
            eq_links = ", ".join(
                f"<a href='en:{quote(w)}' style='color:#7AD6A3; text-decoration:none; font-weight:600;'>"
                f"{html.escape(w)}</a>"
                for w in en_eq
            )
            sections.append(
                f"<div style='margin-top:10px; font-size:13.5px;'>"
                f"<span style='color:#7AD6A3; font-weight:700;'>{html.escape(tr('en_equivalents_lbl'))}</span> {eq_links}</div>"
            )

        # Related terms section
        related = detail.get("related", {})
        rel_groups = [
            (tr("rel_similar"), related.get("similar", []), "#6EC1E4"),
            (tr("rel_derived"), related.get("derived", []), "#F2B84B"),
            (tr("rel_broader"), related.get("broader", []), "#9AA3B2"),
            (tr("rel_narrower"), related.get("narrower", []), "#9AA3B2"),
        ]
        non_empty_rel = [(title, items, col) for title, items, col in rel_groups if items]
        if non_empty_rel:
            sections.append(
                "<h2 style='color:#F2B84B; font-size:14px; font-weight:700; "
                "text-transform:uppercase; letter-spacing:1px; margin-top:22px; margin-bottom:10px; "
                "border-bottom:1px solid #282C36; padding-bottom:4px;'>"
                f"{html.escape(tr('related_header'))}</h2>"
            )
            for title, items, col in non_empty_rel:
                links = ", ".join(self._word_link_html(it, col) for it in items)
                sections.append(
                    f"<div style='margin-bottom:8px; font-size:13.5px; line-height:1.6;'>"
                    f"<span style='color:#9AA3B2; font-weight:600;'>{html.escape(title)} :</span> "
                    f"{links}</div>"
                )

        html_doc = (
            "<html><body style='font-family:Segoe UI, sans-serif; color:#F0F2F5;'>"
            + "".join(sections)
            + "</body></html>"
        )
        self.browser.setHtml(html_doc)

    @staticmethod
    def _word_link_html(word: str, color: str) -> str:
        href = "word:" + quote(word)
        return (
            f"<a href='{href}' style='color:{color}; text-decoration:none; font-weight:500;'>"
            f"{html.escape(word)}</a>"
        )

    def _show_welcome(self) -> None:
        self.header_card.hide()
        samples = (
            ["éphémère", "sérendipité", "esquiver", "effroi", "éloquent", "lucide"]
            if self._dict_lang == "fr"
            else ["ephemeral", "serendipity", "ubiquitous", "eloquent", "resilient", "lucid"]
        )
        sample_links = "&nbsp;&nbsp;·&nbsp;&nbsp;".join(self._word_link_html(w, "#6EC1E4") for w in samples)
        arrows_lbl = "Down / Up Arrows" if get_lang() == "en" else "Flèche Bas / Haut"
        enter_lbl = "Enter" if get_lang() == "en" else "Entrée"
        esc_lbl = "Esc" if get_lang() == "en" else "Échap"
        hist_lbl = "Alt + Left / Right" if get_lang() == "en" else "Alt + Gauche / Droite"
        self.browser.setHtml(
            f"""
            <html><body style='font-family:Segoe UI, sans-serif; color:#D5DCE6; padding:20px;'>
              <h1 style='color:#F5F7FA; font-size:24px; margin-bottom:6px;'>{tr('welcome_title')}</h1>
              <p style='color:#9AA3B2; font-size:14px; line-height:1.6;'>
                {tr('welcome_desc')}
              </p>
              <div style='margin-top:18px; padding:14px; background-color:#20232A; border-radius:8px;'>
                <div style='color:#F2B84B; font-weight:600; font-size:13px; margin-bottom:8px;'>
                  {tr('welcome_samples')}
                </div>
                <div style='font-size:15px;'>{sample_links}</div>
              </div>
              <div style='margin-top:18px; color:#9AA3B2; font-size:13.5px; line-height:1.8;'>
                <b style='color:#F0F2F5;'>{tr('welcome_shortcuts')}</b><br/>
                • <span style='color:#6EC1E4;'>{arrows_lbl}</span> : {tr('sc_arrows')}<br/>
                • <span style='color:#6EC1E4;'>{enter_lbl}</span> : {tr('sc_enter')}<br/>
                • <span style='color:#6EC1E4;'>{esc_lbl}</span> : {tr('sc_esc')}<br/>
                • <span style='color:#6EC1E4;'>{hist_lbl}</span> : {tr('sc_history')}<br/>
                • <span style='color:#6EC1E4;'>Ctrl + F</span> : {tr('sc_find')}
              </div>
            </body></html>
            """
        )

    def _show_not_found(self, query: str) -> None:
        self.header_card.hide()
        self._current_detail = None
        matches, _, _ = self.engine.autocomplete(query, limit=6)
        sug_html = ""
        if matches:
            links = ", ".join(self._word_link_html(m["word"], "#6EC1E4") for m in matches)
            sug_html = f"<p style='margin-top:12px;'>{html.escape(tr('not_found_sug'))} {links}</p>"
        tr_href = "translate:" + quote(query)
        tr_html = (
            f"<p style='margin-top:14px;'>"
            f"<a href='{tr_href}' style='color:#7AD6A3; font-weight:600; text-decoration:none;'>"
            f"{html.escape(tr('not_found_tr', query=query))}</a></p>"
        )
        self.browser.setHtml(
            f"""
            <html><body style='font-family:Segoe UI, sans-serif; color:#D5DCE6; padding:24px;'>
              <h2 style='color:#E88388;'>{html.escape(tr('not_found_title', query=query))}</h2>
              <p style='color:#9AA3B2;'>{html.escape(tr('not_found_desc'))}</p>
              {sug_html}
              {tr_html}
            </body></html>
            """
        )

    # --- Header Actions ---

    def _speak_current(self) -> None:
        if self._current_detail:
            lang = self._current_detail.get("lang", self._dict_lang)
            self.tts.speak(self._current_detail["word"], lang=lang)

    def _copy_current(self) -> None:
        if not self._current_detail:
            return
        word = self._current_detail["word"]
        top_def = self._extract_top_definition(self._current_detail)
        payload = f"{word} — {top_def}" if top_def else word
        QApplication.clipboard().setText(payload)
        self.copy_btn.setText(tr("copied"))
        QTimer.singleShot(1400, lambda: self.copy_btn.setText(tr("copy")))

    @staticmethod
    def _extract_top_definition(detail: dict) -> str:
        senses_by_pos = detail.get("senses_by_pos", {})
        for pos in detail.get("pos_list", []):
            senses = senses_by_pos.get(pos, [])
            if senses:
                return senses[0].get("definition", "")
        return ""

    def _update_fav_button(self) -> None:
        if self._current_detail:
            w = self._current_detail["word"]
            lang = self._current_detail.get("lang", self._dict_lang)
            is_fav = self.vocab.is_favorite(w, lang=lang)
        else:
            is_fav = False
        self.fav_btn.setText(tr("fav_on") if is_fav else tr("fav_off"))
        self.fav_btn.setProperty("active", "true" if is_fav else "false")
        self.fav_btn.style().unpolish(self.fav_btn)
        self.fav_btn.style().polish(self.fav_btn)

    def _toggle_favorite(self) -> None:
        if not self._current_detail:
            return
        word = self._current_detail["word"]
        lang = self._current_detail.get("lang", self._dict_lang)
        pos_sum = self._current_detail.get("pos_summary", "")
        top_def = self._extract_top_definition(self._current_detail)
        self.vocab.toggle(word, pos_sum, top_def, lang=lang)
        self._update_fav_button()
        self._update_vocab_tab_count()

    def _update_vocab_tab_count(self) -> None:
        self.tab_vocab_btn.setText(tr("tab_vocab", n=self.vocab.count()))

    # --- Vocab Tab ---

    def _refresh_vocab_tab(self) -> None:
        self._update_vocab_tab_count()
        flt = self.vocab_filter.text() if hasattr(self, "vocab_filter") else ""
        items = self.vocab.list_all(flt)
        self.vocab_list.clear()

        has_items = len(items) > 0
        self.vocab_list.setVisible(has_items)
        self.vocab_empty_lbl.setVisible(not has_items)

        for entry in items:
            lw_item = QListWidgetItem(self.vocab_list)
            lw_item.setData(Qt.UserRole, (entry["word"], entry.get("lang", "en")))
            row = VocabRowWidget(entry)
            row.open_requested.connect(lambda w, l: self._select_word(w, lang=l))
            row.delete_requested.connect(self._delete_vocab_word)
            lw_item.setSizeHint(row.sizeHint())
            self.vocab_list.addItem(lw_item)
            self.vocab_list.setItemWidget(lw_item, row)

    def _on_vocab_double_clicked(self, item: QListWidgetItem) -> None:
        data = item.data(Qt.UserRole)
        if isinstance(data, tuple) and len(data) == 2:
            self._select_word(data[0], lang=data[1])

    def _delete_vocab_word(self, word: str, lang: str = "en") -> None:
        self.vocab.remove(word, lang=lang)
        self._refresh_vocab_tab()
        self._update_fav_button()

    def _export_markdown(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("export_md"),
            str(BASE_DIR / "mon_vocabulaire.md"),
            "Markdown (*.md)",
        )
        if path:
            self.vocab.export_markdown(path)
            QMessageBox.information(self, tr("export_ok_title"), tr("export_ok_msg", path=path))

    def _export_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("export_csv"),
            str(BASE_DIR / "mon_vocabulaire.csv"),
            "CSV (*.csv)",
        )
        if path:
            self.vocab.export_csv(path)
            QMessageBox.information(self, tr("export_ok_title"), tr("export_ok_msg", path=path))

    # --- UI Language Switcher (FR / EN) ---

    def _toggle_ui_language(self) -> None:
        new_lang = "en" if get_lang() == "fr" else "fr"
        set_lang(new_lang)
        self.set_dict_lang(new_lang, refresh_search=False)
        self.phrasebook_view.set_content_lang(new_lang)
        self._retranslate_ui()

    def _retranslate_ui(self) -> None:
        self.setWindowTitle(tr("window_title"))
        self.back_btn.setToolTip(tr("back_tip"))
        self.fwd_btn.setToolTip(tr("fwd_tip"))
        self.tab_dict_btn.setText(tr("tab_dict"))
        self.tab_phrase_btn.setText(tr("tab_phrase"))
        self.tab_trans_btn.setText(tr("tab_trans"))
        self.tab_trans_btn.setToolTip(tr("tab_trans_tip"))
        self._update_vocab_tab_count()

        count_fmt = f"{self.engine.word_count:,}".replace(",", " ")
        self.status_badge.setText(tr("status_offline", count=count_fmt))
        if not self.search_input.text().strip():
            self.latency_badge.setText(tr("ready"))

        self.hotkey_btn.setText(tr("hotkey_on") if self.hotkey_mgr.is_registered else tr("hotkey_off"))
        self.hotkey_btn.setToolTip(tr("hotkey_tip"))
        self.lang_btn.setText(tr("lang_btn"))
        self.lang_btn.setToolTip(tr("lang_tip"))

        self.search_input.setPlaceholderText(
            tr("search_placeholder_fr") if self._dict_lang == "fr" else tr("search_placeholder")
        )
        self.speak_btn.setText(tr("speak"))
        self.copy_btn.setText(tr("copy"))
        self._update_fav_button()

        if self._current_detail is not None:
            self._render_word_detail(self._current_detail)
        else:
            self._show_welcome()

        self.vocab_filter.setPlaceholderText(tr("vocab_filter"))
        self.export_md_btn.setText(tr("export_md"))
        self.export_csv_btn.setText(tr("export_csv"))
        self.vocab_empty_lbl.setText(tr("vocab_empty"))
        self._refresh_vocab_tab()

        self.phrasebook_view.retranslate_ui()
        self.translator_view.retranslate_ui()

    # --- Global Windows Hotkey (Ctrl+Alt+D) ---

    def _toggle_global_hotkey(self) -> None:
        if self.hotkey_mgr.is_registered:
            self.hotkey_mgr.unregister()
            self.hotkey_btn.setText(tr("hotkey_off"))
            self.hotkey_btn.setProperty("active", "false")
        else:
            ok = self.hotkey_mgr.register()
            if ok:
                self.hotkey_btn.setText(tr("hotkey_on"))
                self.hotkey_btn.setProperty("active", "true")
            else:
                QMessageBox.warning(
                    self,
                    tr("hotkey_err_title"),
                    tr("hotkey_err_msg"),
                )
        self.hotkey_btn.style().unpolish(self.hotkey_btn)
        self.hotkey_btn.style().polish(self.hotkey_btn)

    def _on_global_hotkey(self) -> None:
        bring_to_front(self)
        self._switch_tab(0)
        clip = QApplication.clipboard().text() or ""
        first_line = clip.strip().splitlines()[0] if clip.strip() else ""
        cleaned = re.sub(r"^[^\w]+|[^\w'-]+$", "", first_line).strip()
        if cleaned and len(cleaned) <= 64:
            if self.engine.has_word(cleaned):
                self._select_word(cleaned)
                return
            self.search_input.setText(cleaned)
            self.search_input.setFocus()
            self.search_input.selectAll()
            matches, _, _ = self.engine.autocomplete(cleaned, limit=1)
            if matches:
                self._select_word(matches[0]["word"])
        else:
            self._focus_search()

    def closeEvent(self, event) -> None:
        self.hotkey_mgr.unregister()
        self.tts.shutdown()
        self.translator.close()
        self.engine_en.close()
        if self.engine_fr is not None:
            self.engine_fr.close()
        super().closeEvent(event)


def apply_dark_palette(app: QApplication) -> None:
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor("#121316"))
    pal.setColor(QPalette.WindowText, QColor("#F0F2F5"))
    pal.setColor(QPalette.Base, QColor("#1A1C21"))
    pal.setColor(QPalette.AlternateBase, QColor("#21242B"))
    pal.setColor(QPalette.Text, QColor("#F0F2F5"))
    pal.setColor(QPalette.Button, QColor("#1E2128"))
    pal.setColor(QPalette.ButtonText, QColor("#E2E6EE"))
    pal.setColor(QPalette.Highlight, QColor("#2B5B73"))
    pal.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(pal)
    app.setStyleSheet(STYLESHEET)


def main() -> int:
    if not DB_PATH.exists():
        build_database(DB_PATH)
    if not EXPRESSIONS_PATH.exists():
        generate_expressions_file(EXPRESSIONS_PATH)
    if not EXPRESSIONS_FR_PATH.exists():
        generate_expressions_fr_file(EXPRESSIONS_FR_PATH)
    if not FR_DB_PATH.exists():
        build_fr_en_db(FR_DB_PATH)

    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    apply_dark_palette(app)

    engine_en = LexiconEngine(DB_PATH)
    tts = TTSService()
    vocab = VocabStore(VOCAB_PATH)
    phrasebook = PhrasebookStore(EXPRESSIONS_PATH)
    phrasebook_fr = PhrasebookStore(EXPRESSIONS_FR_PATH)
    translator = TranslatorEngine(FR_DB_PATH, engine_en, phrasebook)

    win = DictionaryWindow(
        engine_en,
        tts,
        vocab,
        phrasebook,
        translator,
        phrasebook_fr=phrasebook_fr,
    )
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
