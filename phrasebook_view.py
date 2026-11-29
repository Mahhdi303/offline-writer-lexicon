"""Phrasier Narratif (« Show, Don't Tell ») UI widget supporting EN and FR phrasebooks."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from i18n import get_lang, tr, tr_cat
from phrasebook_store import CATEGORY_ORDER, PhrasebookStore, adapt_pronouns, adapt_pronouns_fr

PHRASEBOOK_QSS = """
QFrame#PhraseSidebar {
    background-color: #16181D;
    border: 1px solid #262A34;
    border-radius: 12px;
}

QPushButton#PovBtn, QPushButton#PronounBtn, QPushButton#PhraseFavFilterBtn, QPushButton#LangToggleBtn {
    background-color: #1E2128;
    color: #9AA3B2;
    border: 1px solid #2B303C;
    border-radius: 6px;
    padding: 5px 9px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#PovBtn:hover, QPushButton#PronounBtn:hover, QPushButton#PhraseFavFilterBtn:hover, QPushButton#LangToggleBtn:hover {
    color: #F0F2F5;
    background-color: #252933;
}
QPushButton#PovBtn[active="true"], QPushButton#PronounBtn[active="true"], QPushButton#LangToggleBtn[active="true"] {
    background-color: #1B2D38;
    color: #6EC1E4;
    border-color: #315D75;
}
QPushButton#PhraseFavFilterBtn[active="true"] {
    background-color: #2D2414;
    color: #F2B84B;
    border-color: #664D1E;
}

QTreeWidget#CategoryTree {
    background-color: transparent;
    border: none;
    color: #CFD6E3;
    font-size: 13px;
    outline: none;
}
QTreeWidget#CategoryTree::item {
    padding: 5px 6px;
    border-radius: 6px;
}
QTreeWidget#CategoryTree::item:hover {
    background-color: #20242D;
}
QTreeWidget#CategoryTree::item:selected {
    background-color: #1D2D38;
    color: #6EC1E4;
}

QListWidget#PhraseList {
    background-color: #16181D;
    border: 1px solid #262A34;
    border-radius: 12px;
    padding: 6px;
    outline: none;
}
QListWidget#PhraseList::item {
    background-color: #1C1F26;
    border: 1px solid #272B35;
    border-radius: 8px;
    margin: 4px 2px;
}
QListWidget#PhraseList::item:hover {
    background-color: #21252E;
    border-color: #384959;
}
QListWidget#PhraseList::item:selected {
    background-color: #202934;
    border-color: #467894;
}

QComboBox {
    background-color: #21242B;
    color: #F0F2F5;
    border: 1px solid #2E333F;
    border-radius: 6px;
    padding: 6px 10px;
}
"""

PRONOUN_SETS = {
    "en": (("AUTO", "Auto"), ("I", "I"), ("He", "He"), ("She", "She"), ("They", "They")),
    "fr": (("AUTO", "Auto"), ("Je", "Je"), ("Il", "Il"), ("Elle", "Elle"), ("Ils", "Ils"), ("Elles", "Elles")),
}


class AddPhraseDialog(QDialog):
    """Modal dialog to add a custom literary phrase to the active phrasebook JSON."""

    def __init__(self, store: PhrasebookStore, content_lang: str, parent=None) -> None:
        super().__init__(parent)
        self.store = store
        self.setWindowTitle(tr("pb_dlg_title"))
        self.setMinimumWidth(480)
        self.setStyleSheet(
            "QDialog { background-color: #16181D; color: #F0F2F5; } "
            "QLabel { color: #CFD6E3; font-size: 13px; } "
            "QLineEdit, QComboBox { background-color: #21242B; color: #F0F2F5; "
            "border: 1px solid #2E333F; border-radius: 6px; padding: 7px 10px; font-size: 13px; }"
        )

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.pov_combo = QComboBox()
        self.pov_combo.addItems(["MAIN POV", "POV AUTRE"])
        form.addRow(tr("pb_dlg_pov"), self.pov_combo)

        self.cat_combo = QComboBox()
        self.cat_combo.setEditable(True)
        self.cat_combo.addItems(store.categories() or CATEGORY_ORDER)
        self.cat_combo.currentTextChanged.connect(self._on_category_changed)
        form.addRow(tr("pb_dlg_cat"), self.cat_combo)

        self.sub_combo = QComboBox()
        self.sub_combo.setEditable(True)
        form.addRow(tr("pb_dlg_sub"), self.sub_combo)
        self._on_category_changed(self.cat_combo.currentText())

        self.text_edit = QLineEdit()
        if content_lang == "fr":
            self.text_edit.setPlaceholderText("Ex. Sa mâchoire se figea avant même la fin des excuses.")
            lbl_text = "Phrase en français :"
        else:
            self.text_edit.setPlaceholderText("Ex. His jaw locked before the apology even landed.")
            lbl_text = tr("pb_dlg_text")
        form.addRow(lbl_text, self.text_edit)

        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("Ex. colère froide, mâchoire, tension")
        form.addRow(tr("pb_dlg_tags"), self.tags_edit)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText(tr("pb_dlg_add"))
        buttons.button(QDialogButtonBox.Cancel).setText(tr("pb_dlg_cancel"))
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_category_changed(self, cat: str) -> None:
        self.sub_combo.clear()
        subs = self.store.subcategories_for(cat)
        if subs:
            self.sub_combo.addItems(subs)

    def _validate_and_accept(self) -> None:
        if not self.text_edit.text().strip():
            QMessageBox.warning(self, tr("pb_dlg_req_title"), tr("pb_dlg_req_msg"))
            return
        self.accept()

    def values(self) -> dict:
        tags = [t.strip() for t in self.tags_edit.text().split(",") if t.strip()]
        return {
            "pov": self.pov_combo.currentText(),
            "category": self.cat_combo.currentText().strip(),
            "subcategory": self.sub_combo.currentText().strip(),
            "text": self.text_edit.text().strip(),
            "tags_fr": tags,
        }


class PhraseCardWidget(QWidget):
    """Single clickable phrase card with POV badge, EN/FR bridge button, favorite toggle & copy."""

    copy_clicked = Signal(str, object)
    favorite_clicked = Signal(str)
    delete_clicked = Signal(str)
    bridge_clicked = Signal(str, str)

    def __init__(self, entry: dict, adapted_text: str, content_lang: str) -> None:
        super().__init__()
        self.entry_id = entry["id"]
        self.adapted_text = adapted_text
        self._category = entry.get("category", "")
        self._subcategory = entry.get("subcategory", "")
        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(6)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        self.phrase_lbl = QLabel(adapted_text)
        self.phrase_lbl.setWordWrap(True)
        self.phrase_lbl.setStyleSheet(
            "color: #F2F4F8; font-size: 14.5px; font-weight: 500; background: transparent;"
        )
        top_row.addWidget(self.phrase_lbl, 1)

        self.copied_lbl = QLabel(tr("pb_card_copied"))
        self.copied_lbl.setStyleSheet(
            "color: #7AD6A3; font-size: 12px; font-weight: 700; "
            "background-color: #1A2E24; border: 1px solid #2B543E; "
            "border-radius: 4px; padding: 2px 7px;"
        )
        self.copied_lbl.hide()
        top_row.addWidget(self.copied_lbl)

        other_lang = "FR" if content_lang == "en" else "EN"
        bridge_btn = QPushButton(f"⇄ {other_lang}")
        bridge_btn.setFixedHeight(26)
        bridge_btn.setToolTip(
            f"Voir la même catégorie en {'français' if other_lang == 'FR' else 'anglais'}"
        )
        bridge_btn.setCursor(Qt.PointingHandCursor)
        bridge_btn.setStyleSheet(
            "QPushButton { color: #9AA3B2; background-color: #20242C; border: 1px solid #2D323E; "
            "border-radius: 5px; padding: 0 7px; font-size: 11px; font-weight: 600; } "
            "QPushButton:hover { color: #6EC1E4; border-color: #35586E; }"
        )
        bridge_btn.clicked.connect(lambda: self.bridge_clicked.emit(self._category, self._subcategory))
        top_row.addWidget(bridge_btn)

        is_fav = bool(entry.get("favorite"))
        self.fav_btn = QPushButton("★" if is_fav else "☆")
        self.fav_btn.setFixedSize(28, 26)
        self.fav_btn.setToolTip(tr("pb_fav_tip"))
        self.fav_btn.setCursor(Qt.PointingHandCursor)
        self._style_fav(is_fav)
        self.fav_btn.clicked.connect(lambda: self.favorite_clicked.emit(self.entry_id))
        top_row.addWidget(self.fav_btn)

        if entry.get("custom"):
            del_btn = QPushButton("✕")
            del_btn.setFixedSize(28, 26)
            del_btn.setToolTip(tr("pb_del_tip"))
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.setStyleSheet(
                "QPushButton { color: #E88388; border: 1px solid #3D282C; border-radius: 5px; padding: 0; } "
                "QPushButton:hover { background-color: #362024; }"
            )
            del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.entry_id))
            top_row.addWidget(del_btn)

        layout.addLayout(top_row)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(8)

        is_main = entry.get("pov") == "MAIN POV"
        pov_fg, pov_bg, pov_bd = (
            ("#6EC1E4", "#182833", "#29485C")
            if is_main
            else ("#F2B84B", "#2D2414", "#54411C")
        )
        pov_display = tr("pb_pov_main") if is_main else tr("pb_pov_other")
        pov_lbl = QLabel(pov_display)
        pov_lbl.setStyleSheet(
            f"color: {pov_fg}; background-color: {pov_bg}; border: 1px solid {pov_bd}; "
            "border-radius: 4px; padding: 1px 6px; font-size: 10.5px; font-weight: 700;"
        )
        meta_row.addWidget(pov_lbl)

        sub_lbl = QLabel(tr_cat(entry.get("subcategory", "")))
        sub_lbl.setStyleSheet(
            "color: #AEB7C7; background-color: #232730; border-radius: 4px; "
            "padding: 1px 7px; font-size: 11px; font-weight: 500;"
        )
        meta_row.addWidget(sub_lbl)

        tags = entry.get("tags_fr", [])
        if tags:
            tags_lbl = QLabel("· " + ", ".join(tags[:4]))
            tags_lbl.setStyleSheet("color: #707887; font-size: 11px; background: transparent;")
            meta_row.addWidget(tags_lbl)

        meta_row.addStretch()
        layout.addLayout(meta_row)

    def _style_fav(self, is_fav: bool) -> None:
        if is_fav:
            self.fav_btn.setStyleSheet(
                "QPushButton { color: #F2B84B; background-color: #2D2414; "
                "border: 1px solid #664D1E; border-radius: 5px; padding: 0; font-size: 14px; }"
            )
        else:
            self.fav_btn.setStyleSheet(
                "QPushButton { color: #7C8596; background-color: #20242C; "
                "border: 1px solid #2D323E; border-radius: 5px; padding: 0; font-size: 14px; } "
                "QPushButton:hover { color: #F2B84B; }"
            )

    def flash_copied(self) -> None:
        self.copied_lbl.show()
        QTimer.singleShot(1100, self.copied_lbl.hide)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.copy_clicked.emit(self.adapted_text, self)
        super().mouseReleaseEvent(event)


class PhrasebookWidget(QWidget):
    """Unified bilingual 'Phrasier Narratif' tab supporting EN & FR phrasebooks."""

    def __init__(
        self,
        store_en: PhrasebookStore,
        store_fr: PhrasebookStore | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.stores = {
            "en": store_en,
            "fr": store_fr if store_fr is not None else store_en,
        }
        self._content_lang = "fr" if (store_fr is not None and get_lang() == "fr") else "en"
        self._active_pov = "TOUT"
        self._active_pronoun = "AUTO"
        self._active_category: str | None = None
        self._active_subcategory: str | None = None
        self._favorites_only = False
        self._suppress_tree_signal = False
        self.pronoun_buttons: dict[str, QPushButton] = {}

        self.setStyleSheet(PHRASEBOOK_QSS)
        self._build_ui()
        self._rebuild_pronoun_bar()
        self._rebuild_tree()
        self._refresh_list()

    @property
    def store(self) -> PhrasebookStore:
        return self.stores[self._content_lang]

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 16)
        root.setSpacing(14)

        # --- Left Navigation Sidebar ---
        sidebar = QFrame()
        sidebar.setObjectName("PhraseSidebar")
        sidebar.setFixedWidth(295)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12, 12, 12, 12)
        side_layout.setSpacing(10)

        self.pov_title = QLabel(tr("pb_pov_title"))
        self.pov_title.setStyleSheet("color: #7E8797; font-size: 11px; font-weight: 700; letter-spacing: 0.8px;")
        side_layout.addWidget(self.pov_title)

        pov_row = QHBoxLayout()
        pov_row.setSpacing(6)
        self.pov_buttons: dict[str, QPushButton] = {}
        for key, label in (
            ("TOUT", tr("pb_pov_all")),
            ("MAIN POV", tr("pb_pov_main")),
            ("POV AUTRE", tr("pb_pov_other")),
        ):
            btn = QPushButton(label)
            btn.setObjectName("PovBtn")
            btn.setProperty("active", "true" if key == self._active_pov else "false")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, k=key: self._set_pov(k))
            pov_row.addWidget(btn)
            self.pov_buttons[key] = btn
        side_layout.addLayout(pov_row)

        self.fav_filter_btn = QPushButton(tr("pb_fav_filter", n=self.store.favorite_count()))
        self.fav_filter_btn.setObjectName("PhraseFavFilterBtn")
        self.fav_filter_btn.setProperty("active", "false")
        self.fav_filter_btn.setCursor(Qt.PointingHandCursor)
        self.fav_filter_btn.clicked.connect(self._toggle_favorites_filter)
        side_layout.addWidget(self.fav_filter_btn)

        self.cat_title = QLabel(tr("pb_cat_title"))
        self.cat_title.setStyleSheet(
            "color: #7E8797; font-size: 11px; font-weight: 700; letter-spacing: 0.8px; margin-top: 4px;"
        )
        side_layout.addWidget(self.cat_title)

        self.cat_tree = QTreeWidget()
        self.cat_tree.setObjectName("CategoryTree")
        self.cat_tree.setHeaderHidden(True)
        self.cat_tree.setIndentation(14)
        self.cat_tree.itemSelectionChanged.connect(self._on_tree_selection)
        side_layout.addWidget(self.cat_tree, 1)

        root.addWidget(sidebar)

        # --- Right Content Column ---
        right_col = QVBoxLayout()
        right_col.setSpacing(10)

        search_row = QHBoxLayout()
        search_row.setSpacing(8)

        # EN | FR Content Language Toggle
        self.lang_buttons: dict[str, QPushButton] = {}
        for code, lbl in (("en", "EN"), ("fr", "FR")):
            lbtn = QPushButton(lbl)
            lbtn.setObjectName("LangToggleBtn")
            lbtn.setFixedWidth(44)
            lbtn.setProperty("active", "true" if code == self._content_lang else "false")
            lbtn.setCursor(Qt.PointingHandCursor)
            lbtn.clicked.connect(lambda _=False, c=code: self.set_content_lang(c))
            search_row.addWidget(lbtn)
            self.lang_buttons[code] = lbtn

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText(tr("pb_search_ph"))
        self.search_input.textChanged.connect(lambda _text: self._refresh_list())
        self.search_input.installEventFilter(self)
        search_row.addWidget(self.search_input, 1)

        self.add_btn = QPushButton(tr("pb_add"))
        self.add_btn.setObjectName("PrimaryActionBtn")
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.setToolTip(tr("pb_add_tip"))
        self.add_btn.clicked.connect(self._open_add_dialog)
        search_row.addWidget(self.add_btn)

        right_col.addLayout(search_row)

        # Pronoun selector + results count + toast
        self.ctrl_row = QHBoxLayout()
        self.ctrl_row.setSpacing(6)

        self.pron_lbl = QLabel(tr("pb_pronoun"))
        self.pron_lbl.setStyleSheet("color: #9AA3B2; font-size: 12.5px; font-weight: 600;")
        self.ctrl_row.addWidget(self.pron_lbl)

        self.pronoun_container = QHBoxLayout()
        self.pronoun_container.setSpacing(6)
        self.ctrl_row.addLayout(self.pronoun_container)

        self.ctrl_row.addStretch()

        self.toast_lbl = QLabel(tr("pb_toast"))
        self.toast_lbl.setStyleSheet(
            "color: #7AD6A3; font-size: 12.5px; font-weight: 600; "
            "background-color: #1A2E24; border: 1px solid #2B543E; "
            "border-radius: 6px; padding: 3px 10px;"
        )
        self.toast_lbl.hide()
        self.ctrl_row.addWidget(self.toast_lbl)

        self.count_lbl = QLabel("0")
        self.count_lbl.setObjectName("StatusBadge")
        self.ctrl_row.addWidget(self.count_lbl)

        right_col.addLayout(self.ctrl_row)

        self.phrase_list = QListWidget()
        self.phrase_list.setObjectName("PhraseList")
        self.phrase_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.phrase_list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.phrase_list.itemClicked.connect(self._on_list_item_clicked)
        right_col.addWidget(self.phrase_list, 1)

        root.addLayout(right_col, 1)

    def _rebuild_pronoun_bar(self) -> None:
        while self.pronoun_container.count() > 0:
            item = self.pronoun_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self.pronoun_buttons = {}
        self._active_pronoun = "AUTO"
        for key, label in PRONOUN_SETS[self._content_lang]:
            btn = QPushButton(label)
            btn.setObjectName("PronounBtn")
            btn.setProperty("active", "true" if key == self._active_pronoun else "false")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, k=key: self._set_pronoun(k))
            self.pronoun_container.addWidget(btn)
            self.pronoun_buttons[key] = btn

    def set_content_lang(self, lang: str) -> None:
        if lang not in ("en", "fr") or lang == self._content_lang:
            return
        self._content_lang = lang
        for k, btn in self.lang_buttons.items():
            btn.setProperty("active", "true" if k == lang else "false")
            self._repolish(btn)
        self._rebuild_pronoun_bar()
        self._rebuild_tree()
        self._refresh_list()

    def _bridge_to_other_lang(self, category: str, subcategory: str) -> None:
        target_lang = "fr" if self._content_lang == "en" else "en"
        self._active_category = category or None
        self._active_subcategory = subcategory or None
        self.search_input.clear()
        self.set_content_lang(target_lang)

    def eventFilter(self, obj, event) -> bool:
        if obj is self.search_input and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Escape:
                self.search_input.clear()
                self.search_input.setFocus()
                return True
        return super().eventFilter(obj, event)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._relayout_phrase_items()

    def _relayout_phrase_items(self) -> None:
        viewport_w = max(280, self.phrase_list.viewport().width() - 16)
        for i in range(self.phrase_list.count()):
            item = self.phrase_list.item(i)
            widget = self.phrase_list.itemWidget(item)
            if widget is not None:
                widget.setFixedWidth(viewport_w)
                widget.adjustSize()
                item.setSizeHint(QSize(viewport_w, widget.sizeHint().height()))

    @staticmethod
    def _repolish(btn: QPushButton) -> None:
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _set_pov(self, pov: str) -> None:
        self._active_pov = pov
        for k, btn in self.pov_buttons.items():
            btn.setProperty("active", "true" if k == pov else "false")
            self._repolish(btn)
        self._rebuild_tree()
        self._refresh_list()

    def _set_pronoun(self, pronoun: str) -> None:
        self._active_pronoun = pronoun
        for k, btn in self.pronoun_buttons.items():
            btn.setProperty("active", "true" if k == pronoun else "false")
            self._repolish(btn)
        self._refresh_list()

    def _toggle_favorites_filter(self) -> None:
        self._favorites_only = not self._favorites_only
        self.fav_filter_btn.setProperty("active", "true" if self._favorites_only else "false")
        self._repolish(self.fav_filter_btn)
        self._rebuild_tree()
        self._refresh_list()

    def _update_fav_counter(self) -> None:
        self.fav_filter_btn.setText(tr("pb_fav_filter", n=self.store.favorite_count()))

    def retranslate_ui(self) -> None:
        self.pov_title.setText(tr("pb_pov_title"))
        self.pov_buttons["TOUT"].setText(tr("pb_pov_all"))
        self.pov_buttons["MAIN POV"].setText(tr("pb_pov_main"))
        self.pov_buttons["POV AUTRE"].setText(tr("pb_pov_other"))
        self.cat_title.setText(tr("pb_cat_title"))
        self.search_input.setPlaceholderText(tr("pb_search_ph"))
        self.add_btn.setText(tr("pb_add"))
        self.add_btn.setToolTip(tr("pb_add_tip"))
        self.pron_lbl.setText(tr("pb_pronoun"))
        self.toast_lbl.setText(tr("pb_toast"))
        self._update_fav_counter()
        self._rebuild_tree()
        self._refresh_list()

    def _rebuild_tree(self) -> None:
        self._suppress_tree_signal = True
        prev_cat = self._active_category
        prev_sub = self._active_subcategory

        self.cat_tree.clear()
        total, hierarchy = self.store.get_hierarchy_counts(
            pov=self._active_pov, favorites_only=self._favorites_only
        )

        root_item = QTreeWidgetItem([tr("pb_all_cats", n=total)])
        root_item.setData(0, Qt.UserRole, (None, None))
        self.cat_tree.addTopLevelItem(root_item)

        item_to_select = root_item
        for cat, cat_count, subs in hierarchy:
            cat_item = QTreeWidgetItem([f"{tr_cat(cat)} ({cat_count})"])
            cat_item.setData(0, Qt.UserRole, (cat, None))
            self.cat_tree.addTopLevelItem(cat_item)
            if prev_cat == cat and prev_sub is None:
                item_to_select = cat_item

            for sub, sub_count in subs:
                sub_item = QTreeWidgetItem([f"{tr_cat(sub)} ({sub_count})"])
                sub_item.setData(0, Qt.UserRole, (cat, sub))
                cat_item.addChild(sub_item)
                if prev_cat == cat and prev_sub == sub:
                    item_to_select = sub_item

            cat_item.setExpanded(prev_cat == cat)

        self.cat_tree.setCurrentItem(item_to_select)
        data = item_to_select.data(0, Qt.UserRole)
        self._active_category, self._active_subcategory = data if data else (None, None)
        self._suppress_tree_signal = False

    def _on_tree_selection(self) -> None:
        if self._suppress_tree_signal:
            return
        selected = self.cat_tree.selectedItems()
        if not selected:
            self._active_category = None
            self._active_subcategory = None
        else:
            data = selected[0].data(0, Qt.UserRole)
            self._active_category, self._active_subcategory = data if data else (None, None)
        self._refresh_list()

    def _refresh_list(self) -> None:
        query = self.search_input.text()
        entries = self.store.search(
            query=query,
            pov=self._active_pov,
            category=self._active_category,
            subcategory=self._active_subcategory,
            favorites_only=self._favorites_only,
        )

        self.phrase_list.clear()
        viewport_w = max(280, self.phrase_list.viewport().width() - 16)

        for entry in entries:
            if self._content_lang == "fr":
                adapted = adapt_pronouns_fr(entry, entry["pov"], self._active_pronoun)
            else:
                adapted = adapt_pronouns(entry["text"], entry["pov"], self._active_pronoun)

            card = PhraseCardWidget(entry, adapted, self._content_lang)
            card.copy_clicked.connect(self._copy_phrase)
            card.favorite_clicked.connect(self._toggle_phrase_favorite)
            card.delete_clicked.connect(self._delete_custom_phrase)
            card.bridge_clicked.connect(self._bridge_to_other_lang)
            card.setFixedWidth(viewport_w)
            card.adjustSize()

            lw_item = QListWidgetItem(self.phrase_list)
            lw_item.setData(Qt.UserRole, adapted)
            lw_item.setSizeHint(QSize(viewport_w, card.sizeHint().height()))
            self.phrase_list.addItem(lw_item)
            self.phrase_list.setItemWidget(lw_item, card)

        n = len(entries)
        self.count_lbl.setText(tr("pb_count_one", n=n) if n == 1 else tr("pb_count_many", n=n))
        self._update_fav_counter()

    def _on_list_item_clicked(self, item: QListWidgetItem) -> None:
        widget = self.phrase_list.itemWidget(item)
        text = item.data(Qt.UserRole)
        if text:
            self._copy_phrase(text, widget)

    def _copy_phrase(self, text: str, card_widget=None) -> None:
        QApplication.clipboard().setText(text)
        if card_widget is not None and hasattr(card_widget, "flash_copied"):
            card_widget.flash_copied()
        self.toast_lbl.show()
        QTimer.singleShot(1400, self.toast_lbl.hide)

    def _toggle_phrase_favorite(self, expr_id: str) -> None:
        self.store.toggle_favorite(expr_id)
        self._rebuild_tree()
        self._refresh_list()

    def _delete_custom_phrase(self, expr_id: str) -> None:
        if self.store.delete_custom(expr_id):
            self._rebuild_tree()
            self._refresh_list()

    def _open_add_dialog(self) -> None:
        dlg = AddPhraseDialog(self.store, self._content_lang, self)
        if self._active_pov in ("MAIN POV", "POV AUTRE"):
            dlg.pov_combo.setCurrentText(self._active_pov)
        if self._active_category:
            dlg.cat_combo.setCurrentText(self._active_category)
        if self._active_subcategory:
            dlg.sub_combo.setCurrentText(self._active_subcategory)

        if dlg.exec() == QDialog.Accepted:
            vals = dlg.values()
            self.store.add_custom(
                pov=vals["pov"],
                category=vals["category"],
                subcategory=vals["subcategory"],
                text=vals["text"],
                tags_fr=vals["tags_fr"],
            )
            self._rebuild_tree()
            self._refresh_list()
