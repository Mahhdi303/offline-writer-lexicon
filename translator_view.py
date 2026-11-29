"""UI widget for the 3rd primary tab: Offline Bidirectional Translator FR <-> EN."""

from __future__ import annotations

import html

from PySide6.QtCore import QEvent, Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from i18n import tr
from translator_engine import TranslatorEngine

TRANSLATOR_QSS = """
QPlainTextEdit#TranslatorInput {
    background-color: #21242B;
    color: #F0F2F5;
    border: 1.5px solid #2E333F;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 15px;
    selection-background-color: #2B5B73;
}
QPlainTextEdit#TranslatorInput:focus {
    border-color: #6EC1E4;
}

QPushButton#DirBtn {
    background-color: #1E2128;
    color: #9AA3B2;
    border: 1px solid #2B303C;
    border-radius: 6px;
    padding: 5px 12px;
    font-size: 12.5px;
    font-weight: 700;
}
QPushButton#DirBtn:hover {
    color: #F0F2F5;
    background-color: #252933;
}
QPushButton#DirBtn[active="true"] {
    background-color: #1B2D38;
    color: #6EC1E4;
    border-color: #315D75;
}

QFrame#HistorySidebar {
    background-color: #16181D;
    border: 1px solid #262A34;
    border-radius: 12px;
}

QListWidget#HistoryList {
    background-color: transparent;
    border: none;
    outline: none;
}
QListWidget#HistoryList::item {
    background-color: #1C1F26;
    border: 1px solid #262A34;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 6px;
    color: #E2E6EE;
}
QListWidget#HistoryList::item:hover {
    background-color: #222731;
    border-color: #384959;
}

QScrollArea#TranslatorScroll {
    background-color: transparent;
    border: none;
}

QFrame#ResultCard {
    background-color: #1A1C21;
    border: 1px solid #282C36;
    border-radius: 11px;
}

QFrame#CopyRowCard {
    background-color: #1F232B;
    border: 1px solid #2D323E;
    border-radius: 8px;
}
QFrame#CopyRowCard:hover {
    background-color: #242933;
    border-color: #3E596E;
}
"""

POS_FR_COLORS = {
    "Verbe": ("#7AD6A3", "#1A2E24"),
    "Nom": ("#6EC1E4", "#1A2933"),
    "Adjectif": ("#F2B84B", "#2F2617"),
    "Adverbe": ("#C59BF2", "#261E33"),
}


class SentenceTranslateWorker(QThread):
    """Runs offline Argos + Phrasier + WordNet variant pipeline without freezing the UI."""

    finished_result = Signal(dict)
    failed = Signal(str)

    def __init__(self, engine: TranslatorEngine, text: str, direction: str) -> None:
        super().__init__()
        self._engine = engine
        self._text = text
        self._direction = direction

    def run(self) -> None:
        try:
            res = self._engine.translate_full(self._text, direction=self._direction)
            self.finished_result.emit(res)
        except Exception as exc:
            self.failed.emit(str(exc))


class ClickableCopyCard(QFrame):
    """Card that copies `copy_text` to clipboard on click and shows brief visual feedback."""

    clicked = Signal(str, object)

    def __init__(self, title_badge: str, main_text: str, subtitle: str = "", accent: str = "#6EC1E4") -> None:
        super().__init__()
        self.setObjectName("CopyRowCard")
        self.setCursor(Qt.PointingHandCursor)
        self._copy_text = main_text

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(5)

        top = QHBoxLayout()
        top.setSpacing(8)

        badge = QLabel(title_badge)
        badge.setStyleSheet(
            f"color: {accent}; background-color: #172028; border: 1px solid #293A47; "
            "border-radius: 4px; padding: 1px 7px; font-size: 11px; font-weight: 700;"
        )
        top.addWidget(badge)

        top.addStretch()

        self.copied_lbl = QLabel(tr("tr_toast"))
        self.copied_lbl.setStyleSheet(
            "color: #7AD6A3; font-size: 11.5px; font-weight: 700; "
            "background-color: #1A2E24; border: 1px solid #2B543E; "
            "border-radius: 4px; padding: 1px 7px;"
        )
        self.copied_lbl.hide()
        top.addWidget(self.copied_lbl)

        hint_lbl = QLabel(tr("tr_click_copy"))
        hint_lbl.setStyleSheet("color: #6B7485; font-size: 11px; background: transparent;")
        top.addWidget(hint_lbl)
        layout.addLayout(top)

        text_lbl = QLabel(main_text)
        text_lbl.setWordWrap(True)
        text_lbl.setStyleSheet("color: #F2F4F8; font-size: 15.5px; font-weight: 500; background: transparent;")
        layout.addWidget(text_lbl)

        if subtitle:
            sub_lbl = QLabel(subtitle)
            sub_lbl.setWordWrap(True)
            sub_lbl.setStyleSheet("color: #9AA3B2; font-size: 12px; background: transparent;")
            layout.addWidget(sub_lbl)

    def flash_copied(self) -> None:
        self.copied_lbl.show()
        QTimer.singleShot(1200, self.copied_lbl.hide)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._copy_text, self)
        super().mouseReleaseEvent(event)


class TranslatorWidget(QWidget):
    """3rd primary tab: Instant bidirectional FR <-> EN word & sentence offline translator."""

    open_english_word = Signal(str)

    def __init__(self, engine: TranslatorEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        self._direction = "fr-en"
        self._last_direct_output = ""
        self._last_result: dict | None = None
        self._worker: SentenceTranslateWorker | None = None
        self._pending_query: str | None = None

        self.setStyleSheet(TRANSLATOR_QSS)
        self._build_ui()
        self._refresh_history()
        self._apply_direction_ui()
        self._show_placeholder_state()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 16)
        root.setSpacing(14)

        # --- Left Main Column ---
        main_col = QVBoxLayout()
        main_col.setSpacing(10)

        # Direction Switch Bar
        dir_row = QHBoxLayout()
        dir_row.setSpacing(8)

        self.dir_fr_en_btn = QPushButton("FR → EN")
        self.dir_fr_en_btn.setObjectName("DirBtn")
        self.dir_fr_en_btn.setProperty("active", "true")
        self.dir_fr_en_btn.setCursor(Qt.PointingHandCursor)
        self.dir_fr_en_btn.clicked.connect(lambda: self.set_direction("fr-en"))
        dir_row.addWidget(self.dir_fr_en_btn)

        self.dir_en_fr_btn = QPushButton("EN → FR")
        self.dir_en_fr_btn.setObjectName("DirBtn")
        self.dir_en_fr_btn.setProperty("active", "false")
        self.dir_en_fr_btn.setCursor(Qt.PointingHandCursor)
        self.dir_en_fr_btn.clicked.connect(lambda: self.set_direction("en-fr"))
        dir_row.addWidget(self.dir_en_fr_btn)

        self.swap_btn = QPushButton(tr("tr_swap"))
        self.swap_btn.setCursor(Qt.PointingHandCursor)
        self.swap_btn.setToolTip(tr("tr_swap_tip"))
        self.swap_btn.clicked.connect(self._swap_direction)
        dir_row.addWidget(self.swap_btn)

        dir_row.addStretch()
        main_col.addLayout(dir_row)

        self.input_edit = QPlainTextEdit()
        self.input_edit.setObjectName("TranslatorInput")
        self.input_edit.setFixedHeight(86)
        self.input_edit.installEventFilter(self)
        main_col.addWidget(self.input_edit)

        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(8)

        self.translate_btn = QPushButton(tr("tr_btn_fr_en"))
        self.translate_btn.setObjectName("PrimaryActionBtn")
        self.translate_btn.setCursor(Qt.PointingHandCursor)
        self.translate_btn.clicked.connect(self.run_translation)
        ctrl_row.addWidget(self.translate_btn)

        self.clear_btn = QPushButton(tr("tr_clear"))
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self._clear_input)
        ctrl_row.addWidget(self.clear_btn)

        self.mode_badge = QLabel(tr("tr_mode_default"))
        self.mode_badge.setObjectName("StatusBadge")
        ctrl_row.addWidget(self.mode_badge)

        ctrl_row.addStretch()

        self.toast_lbl = QLabel(tr("tr_toast"))
        self.toast_lbl.setStyleSheet(
            "color: #7AD6A3; font-size: 12.5px; font-weight: 600; "
            "background-color: #1A2E24; border: 1px solid #2B543E; "
            "border-radius: 6px; padding: 3px 10px;"
        )
        self.toast_lbl.hide()
        ctrl_row.addWidget(self.toast_lbl)

        main_col.addLayout(ctrl_row)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("TranslatorScroll")
        self.scroll.setWidgetResizable(True)
        self.results_container = QWidget()
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setContentsMargins(0, 0, 4, 0)
        self.results_layout.setSpacing(12)
        self.results_layout.addStretch()
        self.scroll.setWidget(self.results_container)

        main_col.addWidget(self.scroll, 1)
        root.addLayout(main_col, 1)

        # --- Right History Sidebar ---
        sidebar = QFrame()
        sidebar.setObjectName("HistorySidebar")
        sidebar.setFixedWidth(270)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12, 12, 12, 12)
        side_layout.setSpacing(10)

        hist_header = QHBoxLayout()
        self.hist_lbl = QLabel(tr("tr_hist_title"))
        self.hist_lbl.setStyleSheet("color: #7E8797; font-size: 11px; font-weight: 700; letter-spacing: 0.8px;")
        hist_header.addWidget(self.hist_lbl)
        hist_header.addStretch()

        self.clear_hist_btn = QPushButton(tr("tr_hist_clear"))
        self.clear_hist_btn.setCursor(Qt.PointingHandCursor)
        self.clear_hist_btn.setStyleSheet("padding: 2px 8px; font-size: 11px;")
        self.clear_hist_btn.clicked.connect(self._clear_history)
        hist_header.addWidget(self.clear_hist_btn)
        side_layout.addLayout(hist_header)

        self.history_list = QListWidget()
        self.history_list.setObjectName("HistoryList")
        self.history_list.itemClicked.connect(self._on_history_clicked)
        side_layout.addWidget(self.history_list, 1)

        root.addWidget(sidebar)

    def _apply_direction_ui(self) -> None:
        is_fr_en = self._direction == "fr-en"
        self.dir_fr_en_btn.setProperty("active", "true" if is_fr_en else "false")
        self.dir_en_fr_btn.setProperty("active", "false" if is_fr_en else "true")
        for btn in (self.dir_fr_en_btn, self.dir_en_fr_btn):
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        if is_fr_en:
            self.input_edit.setPlaceholderText(tr("tr_ph_fr_en"))
            self.translate_btn.setText(tr("tr_btn_fr_en"))
        else:
            self.input_edit.setPlaceholderText(tr("tr_ph_en_fr"))
            self.translate_btn.setText(tr("tr_btn_en_fr"))

    def retranslate_ui(self) -> None:
        self.swap_btn.setText(tr("tr_swap"))
        self.swap_btn.setToolTip(tr("tr_swap_tip"))
        self.clear_btn.setText(tr("tr_clear"))
        self.toast_lbl.setText(tr("tr_toast"))
        self.hist_lbl.setText(tr("tr_hist_title"))
        self.clear_hist_btn.setText(tr("tr_hist_clear"))
        self._apply_direction_ui()
        if self._last_result is not None:
            self._display_result(self._last_result)
        else:
            self.mode_badge.setText(tr("tr_mode_default"))
            self._show_placeholder_state()

    def set_direction(self, direction: str) -> None:
        if direction not in ("fr-en", "en-fr"):
            return
        if self._direction == direction:
            return
        self._direction = direction
        self._apply_direction_ui()
        if not self.input_edit.toPlainText().strip():
            self._show_placeholder_state()

    def _swap_direction(self) -> None:
        new_dir = "en-fr" if self._direction == "fr-en" else "fr-en"
        self.set_direction(new_dir)
        if self._last_direct_output:
            self.input_edit.setPlainText(self._last_direct_output)
            self.run_translation()
        elif self.input_edit.toPlainText().strip():
            self.run_translation()

    def eventFilter(self, obj, event) -> bool:
        if obj is self.input_edit and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not (
                event.modifiers() & Qt.ShiftModifier
            ):
                self.run_translation()
                return True
            if event.key() == Qt.Key_Escape:
                self._clear_input()
                return True
        return super().eventFilter(obj, event)

    def _clear_input(self) -> None:
        self._last_direct_output = ""
        self._last_result = None
        self.input_edit.clear()
        self.input_edit.setFocus()
        self._show_placeholder_state()

    def translate_external(self, text: str, direction: str = "fr-en") -> None:
        """Called when jumping from Dictionary tab or clicking history."""
        self.set_direction(direction)
        self.input_edit.setPlainText(text.strip())
        self.run_translation()
        self.input_edit.setFocus()

    def _clear_results(self) -> None:
        while self.results_layout.count() > 0:
            item = self.results_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _show_placeholder_state(self) -> None:
        self._clear_results()
        card = QFrame()
        card.setObjectName("ResultCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(8)

        is_fr_en = self._direction == "fr-en"
        title_txt = tr("tr_welcome_fr_en") if is_fr_en else tr("tr_welcome_en_fr")
        title = QLabel(title_txt)
        title.setStyleSheet("color: #F5F7FA; font-size: 18px; font-weight: 700;")
        lay.addWidget(title)

        if is_fr_en:
            desc_txt = tr("tr_desc_fr_en")
            samples = ("esquiver", "effroi", "Il serra la mâchoire pour cacher sa colère")
        else:
            desc_txt = tr("tr_desc_en_fr")
            samples = ("ephemeral", "flinch", "He clenched his jaw to hide his anger")

        desc = QLabel(desc_txt)
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #9AA3B2; font-size: 13.5px; line-height: 1.5;")
        lay.addWidget(desc)

        samples_row = QHBoxLayout()
        samples_row.setSpacing(8)
        for sample in samples:
            btn = QPushButton(sample)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, s=sample, d=self._direction: self.translate_external(s, d))
            samples_row.addWidget(btn)
        samples_row.addStretch()
        lay.addLayout(samples_row)

        self.results_layout.addWidget(card)
        self.results_layout.addStretch()

    def run_translation(self) -> None:
        text = self.input_edit.toPlainText().strip()
        if not text:
            return

        # Fast synchronous path if single word exists in local WordNet DB
        is_single = len(text.split()) == 1
        if is_single:
            word_detail = (
                self.engine.lookup_english_word(text)
                if self._direction == "en-fr"
                else self.engine.lookup_french_word(text)
            )
            if word_detail is not None:
                res = self.engine.translate_full(text, direction=self._direction)
                self._display_result(res)
                self.engine.add_history(res)
                self._refresh_history()
                return

        if self._worker is not None and self._worker.isRunning():
            self._pending_query = text
            return

        self.translate_btn.setEnabled(False)
        self.mode_badge.setText(tr("tr_running"))
        self._pending_query = None

        self._worker = SentenceTranslateWorker(self.engine, text, self._direction)
        self._worker.finished_result.connect(self._on_worker_finished)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.start()

    def _on_worker_finished(self, res: dict) -> None:
        self.translate_btn.setEnabled(True)
        self._display_result(res)
        self.engine.add_history(res)
        self._refresh_history()
        if self._pending_query:
            q = self._pending_query
            self._pending_query = None
            self.input_edit.setPlainText(q)
            self.run_translation()

    def _on_worker_failed(self, err: str) -> None:
        self.translate_btn.setEnabled(True)
        self.mode_badge.setText(tr("tr_error_badge"))
        self._clear_results()
        card = QFrame()
        card.setObjectName("ResultCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lbl = QLabel(tr("tr_error_msg", err=err))
        lbl.setWordWrap(True)
        lbl.setStyleSheet("color: #E88388; font-size: 13.5px;")
        lay.addWidget(lbl)
        self.results_layout.addWidget(card)
        self.results_layout.addStretch()

    def _display_result(self, res: dict) -> None:
        self._last_result = res
        self._clear_results()
        direction = res.get("direction", "fr-en")
        word_detail = res.get("word_detail")
        direct = res.get("direct_translation", res.get("direct_en", ""))
        narrative = res.get("narrative", [])
        variants = res.get("variants", [])

        self._last_direct_output = direct
        if not self._last_direct_output and word_detail:
            pos0 = word_detail["pos_list"][0]
            key = "fr_words" if direction == "en-fr" else "en_words"
            words0 = word_detail["senses_by_pos"][pos0][0].get(key, [])
            if words0:
                self._last_direct_output = words0[0]

        arrow = "EN → FR" if direction == "en-fr" else "FR → EN"
        if word_detail and not direct:
            self.mode_badge.setText(f"WordNet {arrow}")
        elif direct and word_detail:
            self.mode_badge.setText(f"WordNet + Argos {arrow}")
        else:
            self.mode_badge.setText(f"Argos Neural {arrow}")

        # 1. Direct Sentence Translation Card
        if direct:
            sec = self._make_section_card(tr("tr_sec_direct"), "#6EC1E4")
            badge_lbl = tr("tr_badge_fr") if direction == "en-fr" else tr("tr_badge_en")
            card = ClickableCopyCard(badge_lbl, direct, accent="#6EC1E4")
            card.clicked.connect(self._copy_text)
            sec.layout().addWidget(card)
            self.results_layout.addWidget(sec)

        # 2. Level 1 WordNet Card
        if word_detail:
            header_note = tr("tr_note_en_fr") if direction == "en-fr" else tr("tr_note_fr_en")
            sec = self._make_section_card(
                tr("tr_sec_lexical", word=word_detail["word"].upper(), note=header_note),
                "#6EC1E4",
            )
            browser = QTextBrowser()
            browser.setOpenLinks(False)
            browser.setStyleSheet(
                "QTextBrowser { background: transparent; border: none; color: #F0F2F5; padding: 2px; }"
            )
            browser.anchorClicked.connect(self._on_word_anchor_clicked)
            browser.setHtml(self._render_word_detail_html(word_detail, direction))
            browser.document().setTextWidth(620)
            doc_h = int(browser.document().size().height()) + 16
            browser.setMinimumHeight(min(max(130, doc_h), 380))
            sec.layout().addWidget(browser)
            self.results_layout.addWidget(sec)

        # 3. Narrative Equivalents from Phrasier (FR -> EN)
        if narrative:
            sec = self._make_section_card(tr("tr_sec_narrative"), "#F2B84B")
            for item in narrative:
                accent = "#6EC1E4" if item["pov"] == "MAIN POV" else "#F2B84B"
                badge = f"{item['pov']} · {item['subcategory']}"
                card = ClickableCopyCard(badge, item["text"], accent=accent)
                card.clicked.connect(self._copy_text)
                sec.layout().addWidget(card)
            self.results_layout.addWidget(sec)

        # 4. WordNet Register Variants (FR -> EN)
        if variants:
            sec = self._make_section_card(tr("tr_sec_variants"), "#7AD6A3")
            for var in variants:
                swaps_txt = " · ".join(var.get("swaps", []))
                card = ClickableCopyCard(var["label"], var["text"], subtitle=swaps_txt, accent="#7AD6A3")
                card.clicked.connect(self._copy_text)
                sec.layout().addWidget(card)
            self.results_layout.addWidget(sec)

        self.results_layout.addStretch()

    @staticmethod
    def _make_section_card(title: str, color: str) -> QFrame:
        card = QFrame()
        card.setObjectName("ResultCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(10)

        lbl = QLabel(title)
        lbl.setStyleSheet(
            f"color: {color}; font-size: 11.5px; font-weight: 700; letter-spacing: 0.7px;"
        )
        lay.addWidget(lbl)
        return card

    @staticmethod
    def _render_word_detail_html(detail: dict, direction: str) -> str:
        blocks: list[str] = []
        is_en_fr = direction == "en-fr"

        if is_en_fr:
            en_w = detail.get("word", "")
            blocks.append(
                f"<div style='margin-bottom:8px;'>"
                f"<a href='en:{html.escape(en_w)}' style='color:#F2B84B; font-size:12.5px; "
                f"font-weight:600; text-decoration:none;'>"
                f"{html.escape(tr('tr_open_dict_link', word=en_w))}</a>"
                f"</div>"
            )

        for pos in detail.get("pos_list", []):
            fg, bg = POS_FR_COLORS.get(pos, ("#6EC1E4", "#1A2933"))
            blocks.append(
                f"<div style='margin-top:8px; margin-bottom:6px;'>"
                f"<span style='background-color:{bg}; color:{fg}; padding:2px 8px; "
                f"border-radius:4px; font-size:11.5px; font-weight:700;'>{html.escape(pos)}</span></div>"
            )
            for idx, sense in enumerate(detail.get("senses_by_pos", {}).get(pos, [])[:6], start=1):
                if is_en_fr:
                    words = sense.get("fr_words", [])
                    links = ", ".join(
                        f"<a href='copy:{html.escape(w)}' style='color:#7AD6A3; font-weight:600; "
                        f"text-decoration:none;'>{html.escape(w)}</a>"
                        for w in words
                    )
                else:
                    words = sense.get("en_words", [])
                    links = ", ".join(
                        f"<a href='en:{html.escape(w)}' style='color:#6EC1E4; font-weight:600; "
                        f"text-decoration:none;'>{html.escape(w)}</a>"
                        for w in words
                    )
                defn = html.escape(sense.get("definition", ""))
                blocks.append(
                    f"<div style='margin-left:8px; margin-bottom:7px; line-height:1.45;'>"
                    f"<span style='color:#7E8899; font-weight:700;'>{idx}.</span> "
                    f"<span style='font-size:14.5px;'>{links}</span>"
                    f"<div style='color:#9AA3B2; font-size:12.5px; margin-left:16px;'>{defn}</div>"
                    f"</div>"
                )
        return "<html><body style='font-family:Segoe UI, sans-serif; color:#F0F2F5;'>" + "".join(blocks) + "</body></html>"

    def _on_word_anchor_clicked(self, url) -> None:
        raw = url.toString()
        if raw.startswith("en:"):
            self.open_english_word.emit(raw[3:])
        elif raw.startswith("copy:"):
            self._copy_text(raw[5:])

    def _copy_text(self, text: str, card_widget=None) -> None:
        QApplication.clipboard().setText(text)
        if card_widget is not None and hasattr(card_widget, "flash_copied"):
            card_widget.flash_copied()
        self.toast_lbl.show()
        QTimer.singleShot(1400, self.toast_lbl.hide)

    def _refresh_history(self) -> None:
        self.history_list.clear()
        for item in self.engine.get_history():
            direction = item.get("direction", "fr-en")
            tag = "EN→FR" if direction == "en-fr" else "FR→EN"
            src = item.get("source", "")
            prev = item.get("preview", "")
            ts = item.get("timestamp", "")
            label = f"{src}\n→ {prev}" if prev else src
            prefix = f"[{ts} · {tag}] " if ts else f"[{tag}] "
            lw = QListWidgetItem(prefix + label)
            lw.setData(Qt.UserRole, (src, direction))
            self.history_list.addItem(lw)

    def _on_history_clicked(self, item: QListWidgetItem) -> None:
        data = item.data(Qt.UserRole)
        if isinstance(data, tuple) and len(data) == 2:
            src, direction = data
            self.translate_external(src, direction)

    def _clear_history(self) -> None:
        self.engine.clear_history()
        self._refresh_history()
