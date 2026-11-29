"""Bilingual UI localization (French / English) with persistent user preference."""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SETTINGS_PATH = BASE_DIR / "data" / "settings.json"

_current_lang: str | None = None

_STRINGS: dict[str, dict[str, str]] = {
    "fr": {
        "window_title": "Lexicon — Dictionnaire, Phrasier & Traducteur FR ⇄ EN",
        "tab_dict": "Dictionnaire & Synonymes",
        "tab_phrase": "Phrasier Narratif",
        "tab_trans": "Traducteur FR ⇄ EN",
        "tab_trans_tip": "Traducteur bilingue FR ⇄ EN hors-ligne (Ctrl+3)",
        "tab_vocab": "★ Vocabulaire ({n})",
        "ready": "Prêt",
        "fuzzy": "floue",
        "status_offline": "{count} mots · 100% Hors-ligne",
        "hotkey_off": "Ctrl+Alt+D : Inactif",
        "hotkey_on": "Ctrl+Alt+D : Actif ✓",
        "hotkey_tip": "Activer le raccourci global Windows (Ctrl+Alt+D) pour chercher le mot du presse-papiers",
        "hotkey_err_title": "Raccourci indisponible",
        "hotkey_err_msg": "Impossible d'enregistrer Ctrl+Alt+D (peut-être déjà utilisé par une autre application).",
        "lang_btn": "🌐 FR",
        "lang_tip": "Basculer l'interface en anglais (Switch UI to English)",
        "back_tip": "Précédent (Alt+Gauche)",
        "fwd_tip": "Suivant (Alt+Droite)",
        "search_placeholder": "Rechercher un mot ou une expression anglaise (ex. ephemeral, serendipity)…",
        "search_placeholder_fr": "Rechercher un mot français sans ou avec accents (ex. éphémère, colère, esquiver)…",
        "fr_detected": "Mot ou texte français détecté : « {preview} »",
        "fr_open_dico_btn": "Ouvrir dans Dico FR",
        "fr_translate_btn": "Traduire en anglais (FR → EN) →",
        "en_equivalents_lbl": "Équivalents anglais :",
        "speak": "🔊 Prononcer",
        "copy": "📋 Copier",
        "copied": "Copié ✓",
        "fav_on": "★ Favori",
        "fav_off": "☆ Favori",
        "synonyms_lbl": "Synonymes :",
        "antonyms_lbl": "Antonymes :",
        "related_header": "Exploration lexicale & Mots liés",
        "rel_similar": "Nuances proches",
        "rel_derived": "Formes dérivées",
        "rel_broader": "Termes plus généraux",
        "rel_narrower": "Termes plus précis",
        "welcome_title": "Dictionnaire &amp; Thésaurus WordNet",
        "welcome_desc": "Base lexicale complète chargée en mémoire pour une auto-complétion instantanée (&lt; 10 ms) et une exploration 100 % hors-ligne.",
        "welcome_samples": "EXEMPLES À EXPLORER",
        "welcome_shortcuts": "Raccourcis clavier :",
        "sc_arrows": "naviguer dans les suggestions",
        "sc_enter": "ouvrir le mot sélectionné",
        "sc_esc": "vider la barre et recentrer la saisie",
        "sc_history": "historique d'exploration",
        "sc_find": "focaliser la recherche",
        "not_found_title": "Aucun résultat exact pour « {query} »",
        "not_found_desc": "Vérifiez l'orthographe ou essayez un mot voisin.",
        "not_found_sug": "Suggestions proches :",
        "not_found_tr": "→ Traduire « {query} » du français vers l'anglais (FR → EN)",
        "vocab_filter": "Filtrer mon carnet de vocabulaire…",
        "export_md": "Exporter Markdown",
        "export_csv": "Exporter CSV",
        "vocab_empty": "Votre carnet est vide. Cliquez sur « ☆ Favori » sur n'importe quelle fiche pour enregistrer un mot.",
        "vocab_open": "Ouvrir",
        "vocab_del_tip": "Retirer du carnet",
        "export_ok_title": "Export réussi",
        "export_ok_msg": "Carnet exporté vers :\n{path}",
        # Phrasebook
        "pb_pov_title": "POINT DE VUE",
        "pb_pov_all": "TOUT",
        "pb_pov_main": "MAIN POV",
        "pb_pov_other": "POV AUTRE",
        "pb_fav_filter": "★ Favoris ({n})",
        "pb_cat_title": "CATÉGORIES & SITUATIONS",
        "pb_all_cats": "Toutes les catégories ({n})",
        "pb_search_ph": "Rechercher en français ou anglais (ex. mensonge, colère froide, esquive, jaw, breath, flinch)…",
        "pb_add": "+ Ajouter",
        "pb_add_tip": "Ajouter votre propre tournure dans expressions.json",
        "pb_pronoun": "Pronom :",
        "pb_toast": "Copié dans le presse-papiers ! ✓",
        "pb_count_one": "{n} phrase",
        "pb_count_many": "{n} phrases",
        "pb_card_copied": "Copié ! ✓",
        "pb_fav_tip": "Mettre en favori",
        "pb_del_tip": "Supprimer cette phrase personnalisée",
        "pb_dlg_title": "Ajouter une tournure au Phrasier",
        "pb_dlg_pov": "Point de vue :",
        "pb_dlg_cat": "Catégorie :",
        "pb_dlg_sub": "Sous-catégorie :",
        "pb_dlg_text": "Phrase en anglais :",
        "pb_dlg_tags": "Tags français :",
        "pb_dlg_add": "Ajouter",
        "pb_dlg_cancel": "Annuler",
        "pb_dlg_req_title": "Champ requis",
        "pb_dlg_req_msg": "Veuillez saisir la phrase en anglais.",
        # Translator
        "tr_swap": "⇄ Inverser",
        "tr_swap_tip": "Inverser la langue et réutiliser le résultat traduit",
        "tr_ph_fr_en": "Entrez un mot français (ex. esquiver, effroi, murmurer) ou une phrase complète (ex. Il serra la mâchoire pour cacher sa colère)…",
        "tr_ph_en_fr": "Entrez un mot anglais (ex. ephemeral, dodge, flinch) ou une phrase complète (ex. He clenched his jaw to hide his anger)…",
        "tr_btn_fr_en": "Traduire FR → EN (Entrée)",
        "tr_btn_en_fr": "Traduire EN → FR (Entrée)",
        "tr_clear": "Effacer",
        "tr_mode_default": "WordNet OMW + Argos Offline",
        "tr_running": "Traduction hors-ligne en cours…",
        "tr_error_badge": "Erreur traduction",
        "tr_error_msg": "Impossible de traduire : {err}",
        "tr_toast": "Copié ! ✓",
        "tr_hist_title": "HISTORIQUE RÉCENT",
        "tr_hist_clear": "Vider",
        "tr_welcome_fr_en": "Traducteur Littéraire FR → EN (100 % Hors-ligne)",
        "tr_welcome_en_fr": "Traducteur Anglais → Français (100 % Hors-ligne)",
        "tr_desc_fr_en": (
            "• Mot seul (ex. « esquiver », « effroi », « murmurer ») : équivalents anglais instantanés "
            "via WordNet, cliquables pour ouvrir leur fiche complète.\n"
            "• Phrase complète (ex. « Il serra la mâchoire pour cacher sa colère ») : traduction directe "
            "hors-ligne (Argos Translate) + équivalents narratifs de votre Phrasier + variantes de registre."
        ),
        "tr_desc_en_fr": (
            "• Mot anglais seul (ex. « ephemeral », « flinch », « dodge ») : équivalents français "
            "regroupés par sens via WordNet + lien direct vers sa fiche complète.\n"
            "• Phrase anglaise complète : traduction directe en français 100 % hors-ligne via Argos Translate."
        ),
        "tr_sec_direct": "TRADUCTION DIRECTE (HORS-LIGNE)",
        "tr_badge_fr": "Français direct",
        "tr_badge_en": "Anglais direct",
        "tr_click_copy": "Cliquer pour copier",
        "tr_note_en_fr": "CLIQUER POUR COPIER OU EXPLORER",
        "tr_note_fr_en": "CLIQUER POUR EXPLORER DANS LE DICTIONNAIRE",
        "tr_sec_lexical": "ÉQUIVALENTS LEXICAUX POUR « {word} » ({note})",
        "tr_sec_narrative": "ÉQUIVALENTS NARRATIFS (« SHOW, DON'T TELL »)",
        "tr_sec_variants": "VARIANTES DE REGISTRE (SYNONYMES WORDNET)",
        "tr_open_dict_link": "📖 Ouvrir la fiche anglaise complète de « {word} » dans le Dictionnaire →",
    },
    "en": {
        "window_title": "Lexicon — Dictionary, Phrasebook & FR ⇄ EN Translator",
        "tab_dict": "Dictionary & Thesaurus",
        "tab_phrase": "Narrative Phrasebook",
        "tab_trans": "Translator FR ⇄ EN",
        "tab_trans_tip": "Offline bidirectional FR ⇄ EN translator (Ctrl+3)",
        "tab_vocab": "★ Vocabulary ({n})",
        "ready": "Ready",
        "fuzzy": "fuzzy",
        "status_offline": "{count} words · 100% Offline",
        "hotkey_off": "Ctrl+Alt+D: Off",
        "hotkey_on": "Ctrl+Alt+D: On ✓",
        "hotkey_tip": "Enable global Windows shortcut (Ctrl+Alt+D) to look up clipboard text",
        "hotkey_err_title": "Shortcut unavailable",
        "hotkey_err_msg": "Could not register Ctrl+Alt+D (it may already be in use by another app).",
        "lang_btn": "🌐 EN",
        "lang_tip": "Switch UI to French (Basculer l'interface en français)",
        "back_tip": "Back (Alt+Left)",
        "fwd_tip": "Forward (Alt+Right)",
        "search_placeholder": "Search an English word or phrase (e.g. ephemeral, serendipity)…",
        "search_placeholder_fr": "Search a French word with or without accents (e.g. ephemere, colere, esquiver)…",
        "fr_detected": "French word or text detected: “{preview}”",
        "fr_open_dico_btn": "Open in FR Dict",
        "fr_translate_btn": "Translate to English (FR → EN) →",
        "en_equivalents_lbl": "English equivalents:",
        "speak": "🔊 Pronounce",
        "copy": "📋 Copy",
        "copied": "Copied ✓",
        "fav_on": "★ Saved",
        "fav_off": "☆ Save",
        "synonyms_lbl": "Synonyms:",
        "antonyms_lbl": "Antonyms:",
        "related_header": "Lexical Exploration & Related Terms",
        "rel_similar": "Similar nuances",
        "rel_derived": "Derived forms",
        "rel_broader": "Broader terms",
        "rel_narrower": "Narrower terms",
        "welcome_title": "WordNet Dictionary &amp; Thesaurus",
        "welcome_desc": "Full lexical database loaded in memory for instant autocomplete (&lt; 10 ms) and 100% offline exploration.",
        "welcome_samples": "TRY THESE WORDS",
        "welcome_shortcuts": "Keyboard shortcuts:",
        "sc_arrows": "navigate suggestions",
        "sc_enter": "open selected word",
        "sc_esc": "clear bar and refocus input",
        "sc_history": "navigation history",
        "sc_find": "focus search bar",
        "not_found_title": "No exact match for “{query}”",
        "not_found_desc": "Check spelling or try a close suggestion.",
        "not_found_sug": "Close suggestions:",
        "not_found_tr": "→ Translate “{query}” from French to English (FR → EN)",
        "vocab_filter": "Filter my saved vocabulary…",
        "export_md": "Export Markdown",
        "export_csv": "Export CSV",
        "vocab_empty": "Your vocabulary list is empty. Click “☆ Save” on any word card to bookmark it.",
        "vocab_open": "Open",
        "vocab_del_tip": "Remove from list",
        "export_ok_title": "Export complete",
        "export_ok_msg": "Vocabulary exported to:\n{path}",
        # Phrasebook
        "pb_pov_title": "POINT OF VIEW",
        "pb_pov_all": "ALL",
        "pb_pov_main": "MAIN POV",
        "pb_pov_other": "OTHER POV",
        "pb_fav_filter": "★ Favorites ({n})",
        "pb_cat_title": "CATEGORIES & SITUATIONS",
        "pb_all_cats": "All categories ({n})",
        "pb_search_ph": "Search in French or English (e.g. mensonge, colère froide, jaw, breath, flinch)…",
        "pb_add": "+ Add",
        "pb_add_tip": "Add your own custom phrase to expressions.json",
        "pb_pronoun": "Pronoun:",
        "pb_toast": "Copied to clipboard! ✓",
        "pb_count_one": "{n} phrase",
        "pb_count_many": "{n} phrases",
        "pb_card_copied": "Copied! ✓",
        "pb_fav_tip": "Toggle favorite",
        "pb_del_tip": "Delete custom phrase",
        "pb_dlg_title": "Add Phrase to Phrasebook",
        "pb_dlg_pov": "Point of view:",
        "pb_dlg_cat": "Category:",
        "pb_dlg_sub": "Subcategory:",
        "pb_dlg_text": "English phrase:",
        "pb_dlg_tags": "French tags:",
        "pb_dlg_add": "Add",
        "pb_dlg_cancel": "Cancel",
        "pb_dlg_req_title": "Required field",
        "pb_dlg_req_msg": "Please enter the English phrase.",
        # Translator
        "tr_swap": "⇄ Swap",
        "tr_swap_tip": "Swap direction and reuse translated output",
        "tr_ph_fr_en": "Enter a French word (e.g. esquiver, effroi, murmurer) or full sentence (e.g. Il serra la mâchoire pour cacher sa colère)…",
        "tr_ph_en_fr": "Enter an English word (e.g. ephemeral, dodge, flinch) or full sentence (e.g. He clenched his jaw to hide his anger)…",
        "tr_btn_fr_en": "Translate FR → EN (Enter)",
        "tr_btn_en_fr": "Translate EN → FR (Enter)",
        "tr_clear": "Clear",
        "tr_mode_default": "WordNet OMW + Argos Offline",
        "tr_running": "Translating offline…",
        "tr_error_badge": "Translation error",
        "tr_error_msg": "Translation failed: {err}",
        "tr_toast": "Copied! ✓",
        "tr_hist_title": "RECENT HISTORY",
        "tr_hist_clear": "Clear",
        "tr_welcome_fr_en": "Literary Translator FR → EN (100% Offline)",
        "tr_welcome_en_fr": "English → French Translator (100% Offline)",
        "tr_desc_fr_en": (
            "• Single French word (e.g. “esquiver”, “effroi”, “murmurer”): instant English equivalents "
            "via WordNet — click any English word to open its full Dictionary card.\n"
            "• Full French sentence: direct offline translation (Argos Translate) + matching "
            "Show, Don't Tell narrative equivalents + WordNet register variants."
        ),
        "tr_desc_en_fr": (
            "• Single English word (e.g. “ephemeral”, “flinch”, “dodge”): French equivalents grouped by "
            "sense via WordNet + quick link to open its full Dictionary card.\n"
            "• Full English sentence: direct offline French translation via Argos Translate."
        ),
        "tr_sec_direct": "DIRECT TRANSLATION (OFFLINE)",
        "tr_badge_fr": "Direct French",
        "tr_badge_en": "Direct English",
        "tr_click_copy": "Click to copy",
        "tr_note_en_fr": "CLICK TO COPY OR EXPLORE",
        "tr_note_fr_en": "CLICK TO OPEN IN DICTIONARY",
        "tr_sec_lexical": "LEXICAL EQUIVALENTS FOR “{word}” ({note})",
        "tr_sec_narrative": "NARRATIVE EQUIVALENTS (“SHOW, DON'T TELL”)",
        "tr_sec_variants": "REGISTER VARIANTS (WORDNET SYNONYMS)",
        "tr_open_dict_link": "📖 Open full English entry for “{word}” in Dictionary →",
    },
}

_CAT_EN: dict[str, str] = {
    # 8 Major categories
    "Émotions & Micro-expressions": "Emotions & Micro-expressions",
    "Dialogues & Tension sociale": "Dialogue & Social Tension",
    "Action, Combat & Magie": "Action, Combat & Magic",
    "Atmosphère & Rythme": "Atmosphere & Pacing",
    "Psychologie & Pensées intérieures": "Psychology & Inner Thoughts",
    "Regards, Observation & Intrigue": "Gazes, Observation & Intrigue",
    "Relations, Attachement & Conflit": "Relationships, Bonding & Conflict",
    "Corps, Douleur & Survie": "Body, Pain & Survival",
    # 51 Sub-categories
    "Confusion": "Confusion",
    "Confusion → Compréhension": "Confusion → Realization",
    "Colère contenue": "Suppressed Anger",
    "Explosion de colère": "Outburst of Anger",
    "Peur & Effroi": "Fear & Dread",
    "Soulagement": "Relief",
    "Honte & Culpabilité": "Shame & Guilt",
    "Joie retenue": "Restrained Joy",
    "Dégoût": "Disgust",
    "Méfiance": "Distrust",
    "Stoïcisme sous pression": "Stoicism Under Pressure",
    "Émotion dissimulée": "Concealed Emotion",
    "Hésitation": "Hesitation",
    "Mensonge détecté": "Detected Lie",
    "Malaise silencieux": "Awkward Silence",
    "Dialogue calme et menaçant": "Calm & Threatening Dialogue",
    "Dialogue agressif": "Aggressive Dialogue",
    "Interruption": "Interruption",
    "Incises & Actions (sans « he said »)": "Action Beats (without 'he said')",
    "Esquive": "Dodge & Evasion",
    "Impact d'un coup": "Impact of a Blow",
    "Montée d'adrénaline": "Adrenaline Surge",
    "Fatigue extrême": "Extreme Exhaustion",
    "Fuite": "Flight & Escape",
    "Concentration & Canalisation d'énergie": "Focus & Energy Channeling",
    "Contrecoup physique ou mental": "Physical or Mental Backlash",
    "Description rapide d'un lieu": "Quick Setting Description",
    "Bruits soudains": "Sudden Sounds",
    "Ambiance oppressante": "Oppressive Atmosphere",
    "Transitions temporelles": "Time Transitions",
    "Connecteurs de cause & conséquence": "Cause & Effect Connectors",
    "Décision & Détermination": "Decision & Resolve",
    "Doute & Remise en question": "Doubt & Self-Questioning",
    "Déni & Mensonge à soi-même": "Denial & Self-Deception",
    "Souvenir & Flashback": "Memory & Flashback",
    "Obsession & Fixation mentale": "Obsession & Fixation",
    "Observer discrètement": "Observing Discreetly",
    "Se sentir observé": "Feeling Watched",
    "Échange de regards": "Exchanging Glances",
    "Indice & Découverte": "Clues & Discovery",
    "Furtivité & Infiltration": "Stealth & Infiltration",
    "Tension romantique & Proximité": "Romantic Tension & Proximity",
    "Complicité & Confiance": "Complicity & Trust",
    "Trahison & Rupture": "Betrayal & Rupture",
    "Deuil & Perte": "Grief & Loss",
    "Manipulation & Domination": "Manipulation & Dominance",
    "Blessure & Douleur aiguë": "Injury & Sharp Pain",
    "Froid, Chaleur & Faim": "Cold, Heat & Hunger",
    "Vertige & Perte de repères": "Vertigo & Disorientation",
    "Geste nerveux & Tic corporel": "Nervous Habit & Physical Tic",
    "Réveil & Retour à soi": "Waking Up & Coming To",
}


def get_lang() -> str:
    global _current_lang
    if _current_lang in ("fr", "en"):
        return _current_lang
    if SETTINGS_PATH.exists():
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            lang = data.get("ui_lang", "fr")
            if lang in ("fr", "en"):
                _current_lang = lang
                return _current_lang
        except Exception:
            pass
    _current_lang = "fr"
    return _current_lang


def set_lang(lang: str) -> None:
    global _current_lang
    if lang not in ("fr", "en"):
        return
    _current_lang = lang
    try:
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(
            json.dumps({"ui_lang": lang}, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def tr(key: str, **kwargs) -> str:
    lang = get_lang()
    template = _STRINGS.get(lang, _STRINGS["fr"]).get(key)
    if template is None:
        template = _STRINGS["fr"].get(key, key)
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template


def tr_cat(fr_name: str) -> str:
    if get_lang() == "en":
        return _CAT_EN.get(fr_name, fr_name)
    return fr_name
