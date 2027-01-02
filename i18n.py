"""Site translations (French is the source language, English the translation).

Pages are generated once per language. French pages keep their historical names
(index.html, difficulte.html, ...); English pages sit next to them with an
".en" suffix (index.en.html, difficulte.en.html, ...), so every relative link to
the shared PDF/MP3/PDF.js files stays valid. Category names, song titles and the
LilyPond sources are not translated.
"""
import os

LANGS = ("fr", "en")
DEFAULT_LANG = "fr"


def page_name(name: str, lang: str) -> str:
    """'index.html' -> 'index.html' (fr) / 'index.en.html' (en); keeps any directory part."""
    if lang == DEFAULT_LANG:
        return name
    root, ext = os.path.splitext(name)
    return f"{root}.{lang}{ext}"


def lang_urls(name: str) -> dict[str, str]:
    """Same page in every language, as relative links from the page itself."""
    return {lang: os.path.basename(page_name(name, lang)) for lang in LANGS}


def fmt_num(x: float, lang: str) -> str:
    """Format a number for the language (0.5 -> '0,5' in French, '0.5' in English)."""
    s = f"{x:g}"
    return s.replace(".", ",") if lang == "fr" else s


# key -> {lang: text}. Placeholders use str.format fields ({n}, ...).
STRINGS: dict[str, dict[str, str]] = {
    # --- shared chrome ---
    "theme": {"fr": "Thème", "en": "Theme"},
    "theme_dark": {"fr": "Sombre", "en": "Dark"},
    "theme_light": {"fr": "Clair", "en": "Light"},
    "language": {"fr": "Langue", "en": "Language"},
    "nav_scores": {"fr": "← Partitions", "en": "← Sheet music"},
    "nav_gammes": {"fr": "📖 Gammes & Scales", "en": "📖 Scales"},
    "nav_links": {"fr": "🔗 Liens utiles", "en": "🔗 Useful links"},
    "nav_notes": {"fr": "🎼 Notes des harmonicas", "en": "🎼 Harmonica notes"},
    "nav_difficulty": {"fr": "🎯 Calcul de la difficulté", "en": "🎯 Difficulty calculation"},
    "nav_stats": {"fr": "📊 Statistiques", "en": "📊 Statistics"},
    "back": {"fr": "← Retour", "en": "← Back"},
    "skip_to_content": {"fr": "Aller au contenu principal", "en": "Skip to main content"},
    "main_navigation": {"fr": "Navigation principale", "en": "Main navigation"},
    "wcag_badge_label": {
        "fr": "Référence WCAG 2.2 niveau AA",
        "en": "WCAG 2.2 Level AA reference",
    },
    # --- index / private ---
    "site_title": {"fr": "Partitions Harmonica", "en": "Harmonica Sheet Music"},
    "counts": {
        "fr": "{n} partitions · {free} libres de droits · {locked} sous droits",
        "en": "{n} scores · {free} public domain · {locked} under copyright",
    },
    "filter_category": {"fr": "Filtrer par catégorie", "en": "Filter by category"},
    "all_categories": {"fr": "Toutes les catégories", "en": "All categories"},
    "full_access": {"fr": "Accès complet", "en": "Full access"},
    "private_page_title": {"fr": "Partitions — Accès privé", "en": "Sheet music — Private access"},
    "private_h1": {"fr": "Partitions Harmonica — Accès complet", "en": "Harmonica Sheet Music — Full access"},
    "protected": {"fr": "🔒 Accès protégé", "en": "🔒 Protected access"},
    "enter_password": {
        "fr": "Entrez le mot de passe pour accéder aux partitions complètes.",
        "en": "Enter the password to access the complete scores.",
    },
    "password": {"fr": "Mot de passe", "en": "Password"},
    "login": {"fr": "Connexion", "en": "Log in"},
    "wrong_password": {"fr": "Mot de passe incorrect.", "en": "Wrong password."},
    "all_diatonic_pdf": {"fr": "Toutes les partitions diatoniques (PDF)", "en": "All diatonic scores (PDF)"},
    "all_chromatic_pdf": {"fr": "Toutes les partitions chromatiques (PDF)", "en": "All chromatic scores (PDF)"},
    "all_plain_pdf": {
        "fr": "Toutes les partitions sans tablature harmonica (PDF)",
        "en": "All scores without harmonica tablature (PDF)",
    },
    "all_suzuki_pdf": {"fr": "Toutes les partitions pour Suzuki 5 trous (PDF)", "en": "All scores for the 5-hole Suzuki (PDF)"},
    "private_counts": {
        "fr": "{n} partitions (toutes, y compris sous droits)",
        "en": "{n} scores (all of them, including copyrighted ones)",
    },
    # --- table columns ---
    "col_title": {"fr": "Œuvre", "en": "Title"},
    "col_category": {"fr": "Catégorie", "en": "Category"},
    "col_composer": {"fr": "Compositeur", "en": "Composer"},
    "col_key": {"fr": "Clé", "en": "Key"},
    "col_diatonic": {"fr": "Diatonique", "en": "Diatonic"},
    "col_difficulty": {"fr": "Difficulté 🎵", "en": "Difficulty 🎵"},
    "col_chromatic": {"fr": "Chromatique", "en": "Chromatic"},
    "col_lyrics": {"fr": "Paroles", "en": "Lyrics"},
    "col_rights": {"fr": "Droits", "en": "Rights"},
    "col_added": {"fr": "Ajouté", "en": "Added"},
    "col_gamme_title": {"fr": "Titre", "en": "Title"},
    "col_score": {"fr": "Partition", "en": "Score"},
    "difficulty_help": {
        "fr": "🟢 facile · 🟡 moyen · 🔴 difficile — ↕ bends · ⊕ overblows · ⊗ overdraws · ↔ grands écarts · ▲ aigus — vitesse",
        "en": "🟢 easy · 🟡 medium · 🔴 hard — ↕ bends · ⊕ overblows · ⊗ overdraws · ↔ big jumps · ▲ high notes — speed",
    },
    # --- table cells ---
    "tip_listen_score_key": {
        "fr": "Écouter + partition — harmonica {harp}",
        "en": "Listen + sheet music — {harp} harmonica",
    },
    "tip_listen_score": {"fr": "Écouter + partition", "en": "Listen + sheet music"},
    "copy_free": {"fr": "Domaine public — libre de droits", "en": "Public domain — free of rights"},
    "copy_unknown": {"fr": "Statut inconnu", "en": "Unknown status"},
    "copy_forbidden": {"fr": "Reproduction interdite", "en": "Reproduction forbidden"},
    "copy_free_from": {
        "fr": "Sous droits — libre à partir du 1er janvier {year} (70 ans après la mort de l'auteur)",
        "en": "Under copyright — free from 1 January {year} (70 years after the author's death)",
    },
    "copy_locked": {
        "fr": "Sous droits — libre 70 ans après la mort de l'auteur",
        "en": "Under copyright — free 70 years after the author's death",
    },
    # --- gammes ---
    "gammes_title": {"fr": "Gammes Harmonica", "en": "Harmonica Scales"},
    "gammes_h1": {"fr": "Gammes & Références", "en": "Scales & References"},
    "gammes_count": {"fr": "{n} fiches de gammes", "en": "{n} scale sheets"},
    "all_gammes_diatonic": {"fr": "Toutes les gammes diatoniques (PDF)", "en": "All diatonic scales (PDF)"},
    "all_gammes_chromatic": {"fr": "Toutes les gammes chromatiques (PDF)", "en": "All chromatic scales (PDF)"},
    # --- player ---
    "prev": {"fr": "Précédent : {title}", "en": "Previous: {title}"},
    "next": {"fr": "Suivant : {title}", "en": "Next: {title}"},
    "no_audio_support": {
        "fr": "Votre navigateur ne supporte pas la lecture audio.",
        "en": "Your browser does not support audio playback.",
    },
    "no_audio": {"fr": "Pas d'enregistrement audio disponible", "en": "No audio recording available"},
    "tip_play": {"fr": "Démarrer depuis le début", "en": "Start from the beginning"},
    "tip_play_delay": {
        "fr": "Démarrer depuis le début après un compte à rebours de 3 secondes",
        "en": "Start from the beginning after a 3-second countdown",
    },
    "tip_pause": {"fr": "Mettre en pause / reprendre", "en": "Pause / resume"},
    "tip_stop": {"fr": "Arrêter et revenir au début", "en": "Stop and go back to the start"},
    "tip_restart_delay": {
        "fr": "Arrêter puis redémarrer après un compte à rebours de 3 secondes",
        "en": "Stop, then restart after a 3-second countdown",
    },
    "tip_speed": {"fr": "Vitesse de lecture", "en": "Playback speed"},
    "open_pdf": {"fr": "Ouvrir le PDF", "en": "Open the PDF"},
    "yt_player": {"fr": "Lecteur YouTube", "en": "YouTube player"},
    "yt_close_tip": {"fr": "Fermer la vidéo", "en": "Close the video"},
    "yt_close": {"fr": "✕ Fermer", "en": "✕ Close"},
    "yt_fallback": {"fr": "📺 Voir la vidéo sur YouTube", "en": "📺 Watch the video on YouTube"},
    # --- "play on another harmonica" block ---
    "compat_summary": {"fr": "Jouer sur un autre harmonica", "en": "Play on another harmonica"},
    "compat_intro": {
        "fr": "Cette tablature est écrite pour un harmonica en <b>{harp}</b>.{tonic} {alt}",
        "en": "This tablature is written for a harmonica in <b>{harp}</b>.{tonic} {alt}",
    },
    "compat_explain": {
        "fr": "Pour jouer le même morceau sur un harmonica d'une autre tonalité, une partition transposée est proposée : "
              "les numéros de tablature restent identiques (donc les mêmes altérations), seule la hauteur du morceau change du décalage indiqué. "
              "Ces partitions n'ont pas d'enregistrement audio.",
        "en": "To play the same piece on a harmonica in another key, a transposed score is provided: "
              "the tablature numbers stay the same (hence the same bends), only the pitch of the piece changes by the indicated shift. "
              "These scores have no audio recording.",
    },
    "compat_harmonica": {"fr": "Harmonica", "en": "Harmonica"},
    "compat_score": {"fr": "Partition", "en": "Score"},
    "compat_alterations": {
        "fr": "Elle demande {n} altération(s) : {detail}.",
        "en": "It requires {n} alteration(s): {detail}.",
    },
    "compat_no_alterations": {
        "fr": "Elle ne demande aucune altération (bend, overblow, overdraw).",
        "en": "It requires no alteration (bend, overblow, overdraw).",
    },
    "compat_tonic": {
        "fr": " Tonalité du morceau : {harp} {mode}.",
        "en": " Key of the piece: {harp} {mode}.",
    },
    "major": {"fr": "majeur", "en": "major"},
    "minor": {"fr": "mineur", "en": "minor"},
    "compat_below": {"fr": "tablature ci-dessous", "en": "tablature below"},
    "compat_half_tone": {"fr": "{shift} ½ ton", "en": "{shift} ½ tone"},
    "compat_title": {"fr": "{title} — harmonica en {harp}", "en": "{title} — {harp} harmonica"},
    "compat_link_tip": {
        "fr": "Même tablature, partition transposée",
        "en": "Same tablature, transposed score",
    },
    "compat_link": {"fr": "partition en {harp}", "en": "score in {harp}"},
    # --- difficulty cell ---
    "diff_easy": {"fr": "facile", "en": "easy"},
    "diff_medium": {"fr": "moyen", "en": "medium"},
    "diff_hard": {"fr": "difficile", "en": "hard"},
    # --- notes page ---
    "notes_title": {"fr": "Notes des harmonicas", "en": "Harmonica notes"},
    "notes_intro": {
        "fr": "Notes de chaque trou selon le modèle d'harmonica. Les octaves ne sont pas indiquées : elles montent de "
              "gauche à droite. Les bends (en pointillés) font descendre la note ; les overblows et overdraws (en rouge) "
              "la font monter. Chromatique : « bouton » = coulisse enfoncée (+ ½ ton).",
        "en": "Notes of each hole for every harmonica model. Octaves are not shown: they go up from "
              "left to right. Bends (dashed) lower the note; overblows and overdraws (in red) "
              "raise it. Chromatic: \"button\" = slide pushed in (+ ½ tone).",
    },
    "legend_blow": {"fr": "soufflé", "en": "blow"},
    "legend_draw": {"fr": "aspiré", "en": "draw"},
    "legend_bend": {"fr": "bend", "en": "bend"},
    "legend_over": {"fr": "overblow / overdraw", "en": "overblow / overdraw"},
    # --- statistics page ---
    "stats_title": {"fr": "Statistiques des tonalités", "en": "Key statistics"},
}


def t(key: str, lang: str, **fmt) -> str:
    text = STRINGS[key][lang]
    return text.format(**fmt) if fmt else text
