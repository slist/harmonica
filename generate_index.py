"""Generate index.html, gammes/index.html, private.html, difficulte.html and statistiques.html for the harmonica site."""

import hashlib
import logging
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from html import escape

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown.extensions.toc import slugify_unicode

import complexity
from complexity import analyze_difficulty, brace_block, difficulty_cell, strip_comments
from harmonica_compat import (
    HARP_KEYS,
    analyze_compatibility,
    fmt_counts,
    fmt_key,
)
from i18n import LANGS, fmt_num, lang_urls, page_name, t

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
_jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html", "svg", "xml"]),
    keep_trailing_newline=True,
    trim_blocks=True,
    lstrip_blocks=True,
)


def render(template_name: str, lang: str = "fr", page: str = "index.html", **context) -> str:
    """Render a template in `lang`. `page` is the file name (without language suffix) of the
    page being written, used to link to its other-language versions."""
    context.setdefault("t", lambda key, **fmt: t(key, lang, **fmt))
    context.setdefault("lang", lang)
    context.setdefault("lang_urls", lang_urls(page))
    context.setdefault("pages", {
        name: page_name(f"{name_}.html", lang) for name, name_ in (
            ("index", "index"), ("private", "private"), ("links", "liens-utiles"),
            ("notes", "notes-harmonica"), ("difficulty", "difficulte"), ("stats", "statistiques"),
        )
    })
    context.setdefault("gammes_href", "gammes/" + page_name("index.html", lang))
    return _jinja_env.get_template(template_name).render(**context)


# --------- Constants ---------

# Non-key-letter \diatonic*HarmonicaTab suffixes, mapped to their display label.
SPECIAL_TAB_LABELS: dict[str, str] = {
    'SuzukiFive': 'Suzuki 5',
}

COUNTRY_FLAGS: dict[str, str] = {
    'ar': '🇦🇷', 'at': '🇦🇹', 'ca': '🇨🇦', 'de': '🇩🇪', 'fr': '🇫🇷', 'gb': '🇬🇧',
    'ie': '🇮🇪', 'it': '🇮🇹', 'jp': '🇯🇵', 'mx': '🇲🇽', 'ru': '🇷🇺', 'us': '🇺🇸',
    'en': '🇬🇧',
}

COUNTRY_NAMES: dict[str, str] = {
    'ar': 'Argentine', 'at': 'Autriche', 'ca': 'Canada', 'de': 'Allemagne', 'fr': 'France',
    'gb': 'Royaume-Uni', 'ie': 'Irlande', 'it': 'Italie', 'jp': 'Japon', 'mx': 'Mexique',
    'ru': 'Russie', 'us': 'États-Unis', 'en': 'Angleterre',
}

COUNTRY_NAMES_EN: dict[str, str] = {
    'ar': 'Argentina', 'at': 'Austria', 'ca': 'Canada', 'de': 'Germany', 'fr': 'France',
    'gb': 'United Kingdom', 'ie': 'Ireland', 'it': 'Italy', 'jp': 'Japan', 'mx': 'Mexico',
    'ru': 'Russia', 'us': 'United States', 'en': 'England',
}

OUTPUT_DIR     = "output"
HARP_ORDER = list(HARP_KEYS)  # C, Db, D, ..., B
MOBILE_DIR = "mobile"  # sous-dossier de output/ : PDF en petit format pour téléphone (-dmobile)
TRANSPOSED_DIR = "tonalites"  # sous-dossier de output/ : partitions transposées, par tonalité
PARTITIONS_DIR = "partitions"
GAMMES_DIR     = "gammes"
LIENS_UTILES_MD = "liens_utiles.md"
PDFJS_SRC = os.path.join("static", "pdfjs")  # vendored PDF.js (legacy build)
PDFJS_DIR = "pdfjs"
NOTES_PAGE = os.path.join("static", "notes-harmonica.html")  # built by notes_page.py

# Password hash for the private page (override with PRIVATE_PASSWORD env var)
_pw = os.environ.get("PRIVATE_PASSWORD") or "harmonica"
PRIVATE_HASH = hashlib.sha256(_pw.encode()).hexdigest()

# Cache-busting token: GitHub Pages / browsers cache PDFs and MP3s under the
# same filename across recompiles, so append the commit SHA to force a fresh
# fetch whenever the content actually changes.
CACHE_BUST = os.environ.get("GITHUB_SHA", "")[:7]


# --------- LilyPond metadata parsing ---------

_DIATONIC_TAB_RE = re.compile(r'\\diatonic([A-Za-z]*)HarmonicaTab')


def diatonic_harmonica_keys(content: str) -> str:
    """Harmonica key(s)/model(s) used for the diatonic tab (e.g. 'C', 'D+G' when
    the song needs a tuning change mid-piece, or 'Suzuki 5' for the 5-hole
    model), from \\diatonicHarmonicaTab / \\diatonicXHarmonicaTab calls. Bare
    \\diatonicHarmonicaTab means C."""
    keys = []
    for m in _DIATONIC_TAB_RE.finditer(strip_comments(content)):
        suffix = m.group(1) or "C"
        key = SPECIAL_TAB_LABELS.get(suffix, suffix)
        if key not in keys:
            keys.append(key)
    return "+".join(keys) if keys else "C"


def parse_ly_metadata(ly_path: str) -> dict:
    metadata: dict = {
        "copyrightStatus": "unknown", "lyricsLang": [],
        "key": "unknown", "composer": "", "title": "",
        "composerNationality": "", "category": "Non classée",
        "difficulty": {}, "youtube": "",
        "diatonicHarmonicaKeys": "C", "instrument": "", "hidden": False, "compat": None,
    }
    if not os.path.exists(ly_path):
        logger.warning(f"  ⚠️  Fichier .ly introuvable : '{ly_path}'")
        return metadata

    with open(ly_path, encoding="utf-8") as f:
        content = f.read()

    _QUOTED = r'((?:[^"\\]|\\.)*)'  # matches content inside "..." tolerating \"

    def find(pattern, flags=0):
        m = re.search(pattern, content, flags)
        if not m:
            return ""
        return m.group(1).strip().replace('\\"', '"')

    metadata["copyrightStatus"]      = find(rf'copyrightStatus\s*=\s*"{_QUOTED}"') or "unknown"
    metadata["composer"]             = find(rf'^\s*composer\s*=\s*"{_QUOTED}"', re.MULTILINE)
    if not metadata["composer"]:
        # Fallback: extract text from \markup { ... } form (skip URL strings)
        m_markup = re.search(r'composer\s*=\s*\\markup\s*(?:\\column\s*)?\{', content)
        if m_markup:
            block = brace_block(content, m_markup.end())
            names = [s.strip() for s in re.findall(r'"([^"]+)"', block)
                     if not s.startswith('http') and s.strip()]
            # Plusieurs compositeurs : garder ceux avec dates "(1943–1997)", ignorer les mentions
            dated = [n for n in names if re.search(r'\(\d{4}', n)]
            metadata["composer"] = ", ".join(dated or names[:1])
    metadata["title"]                = find(rf'^\s*title\s*=\s*"{_QUOTED}"', re.MULTILINE)
    metadata["category"]             = find(rf'^\s*category\s*=\s*"{_QUOTED}"', re.MULTILINE) or "Non classée"
    metadata["instrument"]           = find(rf'^\s*instrument\s*=\s*"{_QUOTED}"', re.MULTILINE)
    metadata["composerNationality"]  = find(rf'composerNationality\s*=\s*"{_QUOTED}"')
    metadata["youtube"]               = find(rf'youtube\s*=\s*"{_QUOTED}"')
    # hidden = "true" dans le \header : partition pas prête, exclue du site
    metadata["hidden"] = find(rf'^\s*hidden\s*=\s*"{_QUOTED}"', re.MULTILINE).lower() == "true"

    m = re.search(r'lyricsLang\s*=\s*#\'\(([^)]*)\)', content)
    if m:
        metadata["lyricsLang"] = m.group(1).split()

    m = re.search(r'\\key\s+([a-z]+)\s+\\major', content)
    if m:
        metadata["key"] = m.group(1)

    metadata["difficulty"] = analyze_difficulty(content)
    metadata["compat"] = analyze_compatibility(content)
    metadata["diatonicHarmonicaKeys"] = diatonic_harmonica_keys(content)
    return metadata


def copyright_icon(status: str) -> str:
    return {
        "public-domain": "🆓", "public domain": "🆓", "copyrighted": "©",
        "arrangement-copyrighted": "©✍️", "unknown": "⚠️", "forbidden": "🚫",
    }.get(status, "⚠️")


def copyright_cell(status: str, composer: str, lang: str = "fr") -> str:
    icon = copyright_icon(status)
    if status in ("public-domain", "public domain"):
        tooltip = t("copy_free", lang)
    elif status == "unknown":
        tooltip = t("copy_unknown", lang)
    elif status == "forbidden":
        tooltip = t("copy_forbidden", lang)
    else:
        m = re.search(r'\((?:\d{4})\s*[–\-]\s*(\d{4})\)', composer)
        if m:
            tooltip = t("copy_free_from", lang, year=int(m.group(1)) + 71)
        else:
            tooltip = t("copy_locked", lang)
    return f"<td class='badge' data-sort='{escape(status)}' title='{escape(tooltip)}'>{icon}</td>"


LANG_NAMES = {
    "fr": "Français", "en": "Anglais", "de": "Allemand", "es": "Espagnol",
    "it": "Italien", "pt": "Portugais", "nl": "Néerlandais", "pl": "Polonais",
    "ru": "Russe", "sv": "Suédois", "da": "Danois", "no": "Norvégien",
}
LANG_NAMES_EN = {
    "fr": "French", "en": "English", "de": "German", "es": "Spanish",
    "it": "Italian", "pt": "Portuguese", "nl": "Dutch", "pl": "Polish",
    "ru": "Russian", "sv": "Swedish", "da": "Danish", "no": "Norwegian",
}


def lyrics_icon(langs: list) -> str:
    icons = {
        "fr": "🇫🇷", "en": "🇬🇧", "de": "🇩🇪", "es": "🇪🇸",
        "it": "🇮🇹", "pt": "🇵🇹", "nl": "🇳🇱", "pl": "🇵🇱",
        "ru": "🇷🇺", "sv": "🇸🇪", "da": "🇩🇰", "no": "🇳🇴",
    }
    return "".join(icons.get(lang, f"[{lang}]") for lang in langs) or "🎵"


def key_to_french(key: str) -> str:
    if not key or key == "unknown":
        return "Do"
    mapping = {
        "c": "Do", "d": "Ré", "e": "Mi", "f": "Fa",
        "g": "Sol", "a": "La", "b": "Si",
        "ces": "Do♭", "des": "Ré♭", "ees": "Mi♭", "fes": "Fa♭",
        "ges": "Sol♭", "aes": "La♭", "bes": "Si♭",
        "cis": "Do♯", "dis": "Ré♯", "eis": "Mi♯", "fis": "Fa♯",
        "gis": "Sol♯", "ais": "La♯", "bis": "Si♯",
        "re": "Ré", "reb": "Ré♭", "red": "Ré♯",
    }
    return mapping.get(key.strip().lower(), key.capitalize())


_FR_NOTE_TO_EN = {"Do": "C", "Ré": "D", "Mi": "E", "Fa": "F", "Sol": "G", "La": "A", "Si": "B"}


def key_label(french_key: str, lang: str) -> str:
    """Display name of a key given in French solfège ("Ré♭" -> "D♭" in English)."""
    if lang == "fr":
        return french_key
    m = re.match(r"(Do|Ré|Mi|Fa|Sol|La|Si)(.*)$", french_key)
    return _FR_NOTE_TO_EN[m.group(1)] + m.group(2) if m else french_key


# --------- File collection ---------

def title_sort_key(s: str) -> str:
    """Accent- and case-insensitive sort key for French titles."""
    return unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode('ascii').lower()


def collect_outputs(base: str, output_dir: str) -> dict:
    """Return lists of diatonic PDFs, chromatic PDFs, and MP3s for a base name."""
    if not os.path.exists(output_dir):
        return {'diat': [], 'chro': [], 'mp3s': []}
    files = set(os.listdir(output_dir))
    pat_diat = re.compile(rf'^{re.escape(base)}_diatonique(-\d+)?\.pdf$')
    pat_chro = re.compile(rf'^{re.escape(base)}_chromatique(-\d+)?\.pdf$')
    pat_mp3  = re.compile(rf'^{re.escape(base)}(-\d+)?\.mp3$')
    return {
        'diat': sorted(f for f in files if pat_diat.match(f)),
        'chro': sorted(f for f in files if pat_chro.match(f)),
        'mp3s': sorted(f for f in files if pat_mp3.match(f)),
    }


def git_added_date(path: str) -> str:
    """ISO date (YYYY-MM-DD) of the first commit that added `path`, '' if unknown.

    Follows renames (files moved between folders keep their original date) but stops
    at a copy: git's --follow also reports a new file that merely resembles another
    one as a copy of it, which would otherwise give it that other file's older date.
    """
    try:
        out = subprocess.run(
            ["git", "log", "--follow", "--name-status", "--format=@%as", "--", path],
            capture_output=True, text=True, check=True,
        ).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        return ""
    date = ""
    for line in out:
        if line.startswith("@"):
            date = line[1:]
        elif line[:1] in ("A", "C"):
            break
    return date


def collect_songs() -> list[dict]:
    """Scan partitions/*.ly and return enriched song list."""
    if not os.path.isdir(PARTITIONS_DIR):
        logger.warning(f"⚠️  Dossier '{PARTITIONS_DIR}' introuvable")
        return []
    songs = []
    for fname in sorted(os.listdir(PARTITIONS_DIR)):
        if not fname.endswith(".ly"):
            continue
        full = os.path.join(PARTITIONS_DIR, fname)
        if not os.path.isfile(full):
            continue
        base = fname[:-3]
        meta = parse_ly_metadata(full)
        if meta["hidden"]:
            continue
        meta['base'] = base
        meta['addedDate'] = git_added_date(full)
        meta['outputs'] = collect_outputs(base, OUTPUT_DIR)
        songs.append(meta)
    songs.sort(key=lambda s: title_sort_key(s.get('title') or s['base']))
    return songs


def collect_gammes() -> list[dict]:
    """Scan gammes/*.ly and return enriched gamme list."""
    gammes_out = os.path.join(OUTPUT_DIR, "gammes")
    if not os.path.isdir(GAMMES_DIR):
        return []
    gammes = []
    for fname in sorted(os.listdir(GAMMES_DIR)):
        if not fname.endswith(".ly"):
            continue
        full = os.path.join(GAMMES_DIR, fname)
        if not os.path.isfile(full):
            continue
        base = fname[:-3]
        meta = parse_ly_metadata(full)
        meta['base'] = base
        meta['outputs'] = collect_outputs(base, gammes_out)
        gammes.append(meta)
    gammes.sort(key=lambda g: title_sort_key(g.get('title') or g['base']))
    return gammes


# --------- HTML helpers ---------
#
# Page shells live under templates/ (Jinja2); the helpers below only build
# the small, data-driven HTML snippets (table cells, player controls, ...)
# that get passed into those templates.


def _cache_bust(url: str) -> str:
    return f"{url}?v={CACHE_BUST}" if CACHE_BUST else url


def _mp3_link(files: list[str], prefix: str = "") -> str:
    if not files:
        return "<span class='hidden'>—</span>"
    return f"<a href='{escape(_cache_bust(prefix + files[0]))}'>MP3</a>"


def _youtube_video_id(url: str) -> str:
    if not url:
        return ""
    m = re.search(r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([A-Za-z0-9_-]{11})', url)
    return m.group(1) if m else ""


_SPEED_OPTIONS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2]


def _speed_select_html(onchange_js: str, lang: str = "fr") -> str:
    """Shared 0.25x-2x playback-speed <select>, used by both the MP3 and YouTube controls."""
    opts = "".join(
        f'<option value="{v}"{" selected" if v == 1 else ""}>{v}×</option>'
        for v in _SPEED_OPTIONS
    )
    return f'<select onchange="{onchange_js}" title="{escape(t("tip_speed", lang))}">{opts}</select>'


def _nav_link_html(direction: str, href: str, title: str) -> str:
    """Prev/next-song arrow shown at either end of the player header.
    Rendered as a disabled span (no href) at the start/end of the list."""
    arrow = "◀" if direction == "prev" else "▶"
    cls = f"nav-{direction}"
    if not href:
        return f"<span class='{cls} nav-disabled' aria-hidden='true'>{arrow}</span>"
    return f"<a class='{cls}' href='{escape(href)}' title='{escape(title)}' aria-label='{escape(title)}'>{arrow}</a>"


def _player_page_html(
    title: str, mp3_file: str, pdf_files: list[str], back_href: str, youtube_id: str = "",
    prev_href: str = "", prev_title: str = "", next_href: str = "", next_title: str = "",
    compat_html: str = "", pdfjs_base: str = "pdfjs", mobile_files: list[str] | None = None,
    lang: str = "fr", page: str = "index.html",
) -> str:
    prev_btn = _nav_link_html("prev", prev_href, prev_title)
    next_btn = _nav_link_html("next", next_href, next_title)
    def tip(key: str) -> str:
        return escape(t(key, lang))

    if mp3_file:
        audio_html = f"""\
<div id="audio-controls">
  <audio id='audio-player' controls src='{escape(_cache_bust(mp3_file))}'>
    {escape(t("no_audio_support", lang))}
  </audio>
  <span id="audio-idle-buttons">
    <button class="play-btn" onclick="audioPlay()" title="{tip("tip_play")}">▶ Play</button>
    <button class="play-btn" id="audio-play-delay" onclick="audioPlayDelayed()"
            title="{tip("tip_play_delay")}">▶ Play in 3s</button>
  </span>
  <span id="audio-playing-buttons" hidden>
    <button class="play-btn" id="audio-pause-btn" onclick="audioPause()" title="{tip("tip_pause")}">⏸ Pause</button>
    <button class="play-btn" onclick="audioStop()" title="{tip("tip_stop")}">⏹ Stop</button>
    <button class="play-btn" id="audio-restart-delay" onclick="audioRestartDelayed()"
            title="{tip("tip_restart_delay")}">↻ Restart in 3s</button>
  </span>
  {_speed_select_html("audioSetSpeed(this.value)", lang)}
</div>"""
        audio_script = f"<script>\n{render('partials/audio.js', lang=lang)}</script>"
    else:
        audio_html = f"<span id='no-audio'>{tip('no_audio')}</span>"
        audio_script = ""
    if youtube_id:
        yt_toggle = render("partials/youtube_toggle.html", lang=lang).rstrip("\n")
        yt_html = render(
            "partials/youtube_block.html",
            lang=lang,
            video_id=youtube_id,
            speed_select=_speed_select_html("ytSetSpeed(this.value)", lang),
        ).rstrip("\n")
        yt_script = render("partials/youtube_script.js", lang=lang, video_id=youtube_id).rstrip("\n")
    else:
        yt_toggle = yt_html = yt_script = ""
    mobile_files = mobile_files or [""] * len(pdf_files)
    pdf_html = "".join(
        f"<div class='pdf-viewer' aria-busy='true' data-src='{escape(_cache_bust(f))}'"
        + (f" data-src-mobile='{escape(_cache_bust(m))}'" if m else "")
        + f"><a href='{escape(_cache_bust(f))}'>{tip("open_pdf")}</a></div>"
        for f, m in zip(pdf_files, mobile_files)
    )
    return render(
        "player.html",
        lang=lang, page=page,
        title=title,
        back_href=back_href,
        prev_btn=prev_btn, next_btn=next_btn,
        yt_toggle=yt_toggle, yt_html=yt_html, yt_script=yt_script,
        audio_html=audio_html, audio_script=audio_script,
        pdf_html=pdf_html, compat_html=compat_html, pdfjs_base=pdfjs_base,
    )


def _write_player_page(
    output_dir: str, base: str, tuning: str, title: str,
    pdf_files: list[str], mp3_files: list[str], back_href: str, prefix: str = "",
    youtube_url: str = "", prev_song: dict | None = None, next_song: dict | None = None,
    compat_html: str = "", lang: str = "fr",
) -> str:
    """Write a standalone page combining the sheet music PDF with a sticky audio player."""
    page = f"{base}_{tuning}.html"
    fname = page_name(page, lang)
    mp3_file = prefix + mp3_files[0] if mp3_files else ""

    def _neighbor(song: dict | None) -> tuple[str, str]:
        if not song:
            return "", ""
        return page_name(f"{prefix}{song['base']}_{tuning}.html", lang), song['title'] or song['base']

    prev_href, prev_title = _neighbor(prev_song)
    next_href, next_title = _neighbor(next_song)
    # PDF en petit format (CI : -dmobile -> output/mobile/), s'il a été compilé
    mobile_files = [
        f"{prefix}{MOBILE_DIR}/{f}" if os.path.isfile(os.path.join(output_dir, MOBILE_DIR, f)) else ""
        for f in pdf_files
    ]
    html = _player_page_html(
        title=f"{title} — {tuning.capitalize()}",
        mp3_file=mp3_file,
        pdf_files=[prefix + f for f in pdf_files],
        back_href=back_href,
        youtube_id=_youtube_video_id(youtube_url),
        prev_href=prev_href, prev_title=t("prev", lang, title=prev_title) if prev_title else "",
        next_href=next_href, next_title=t("next", lang, title=next_title) if next_title else "",
        compat_html=compat_html, mobile_files=mobile_files, lang=lang, page=page,
        pdfjs_base=os.path.relpath(os.path.join(OUTPUT_DIR, PDFJS_DIR), output_dir).replace(os.sep, "/"),
    )
    with open(os.path.join(output_dir, fname), "w", encoding="utf-8") as fh:
        fh.write(html)
    return fname


def _transposed_cell(r: dict, base: str, title: str, lang: str = "fr") -> str:
    """Cellule « Partition transposée » : lien vers la page de la variante si elle existe."""
    if r["is_file"]:
        return t("compat_below", lang)
    shift = t("compat_half_tone", lang, shift=f"{r['shift']:+d}").replace("-", "−")
    key_dir = r["harmonica"].replace("#", "sharp")
    folder = os.path.join(OUTPUT_DIR, TRANSPOSED_DIR, key_dir)
    pdfs = collect_outputs(base, folder)["diat"] if base else []
    if not pdfs:
        return shift
    page = _write_player_page(
        folder, base, "diatonique", t("compat_title", lang, title=title, harp=r["harmonica"]),
        pdfs, [], "../../" + page_name("index.html", lang), lang=lang,
    )
    href = escape(f"{TRANSPOSED_DIR}/{key_dir}/{page}")
    return (f"<a href='{href}' title='{escape(t('compat_link_tip', lang))}'>"
            f"{escape(t('compat_link', lang, harp=r['harmonica']))}</a> ({shift})")


def compat_html_for(compat: dict | None, base: str = "", title: str = "", lang: str = "fr") -> str:
    """Bloc repliable « Jouer sur un autre harmonica » de la page joueur diatonique."""
    if not compat:
        return ""

    own = next(r for r in compat["rows"] if r["is_file"])
    if own["alterations"]:
        alt_txt = t("compat_alterations", lang, n=own['alterations'], detail=fmt_counts(own['counts'], lang))
    else:
        alt_txt = t("compat_no_alterations", lang)

    rows = ""
    for r in sorted(compat["rows"], key=lambda r: HARP_ORDER.index(r["harmonica"])):
        rows += (
            f"<tr class='{'current' if r['is_file'] else ''}'>"
            f"<td>{escape(r['harmonica'])}</td><td>{_transposed_cell(r, base, title, lang)}</td></tr>\n"
        )
    tonic = compat["tonic"]
    tonic_txt = ""
    if tonic:
        mode = t("major" if tonic[1] == "major" else "minor", lang)
        tonic_txt = t("compat_tonic", lang, harp=fmt_key(tonic[0]), mode=mode)
    intro = t("compat_intro", lang, harp=escape(compat["file_key"]), tonic=escape(tonic_txt), alt=escape(alt_txt))
    return render("partials/compat.html", lang=lang, rows=rows, intro=intro).rstrip("\n")


def _pdf_cell(
    files: list[str], mp3_files: list[str], output_dir: str, base: str, tuning: str,
    title: str, back_href: str, prefix: str = "", youtube_url: str = "",
    prev_song: dict | None = None, next_song: dict | None = None, harmonica_keys: str = "",
    compat_html: str = "", lang: str = "fr",
) -> str:
    if not files:
        return "<span class='hidden'>—</span>"
    fname = _write_player_page(
        output_dir, base, tuning, title, files, mp3_files, back_href, prefix, youtube_url,
        prev_song, next_song, compat_html, lang,
    )
    href = escape(prefix + fname)
    if harmonica_keys:
        return f"<a class='harmo-key' href='{href}' title='{escape(t("tip_listen_score_key", lang, harp=harmonica_keys))}'>{escape(harmonica_keys)}</a>"
    return f"<a href='{href}' title='{escape(t("tip_listen_score", lang))}'>🎵🎼</a>"


def _table_header(cols: list[tuple]) -> str:
    """cols = list of (label, css_class)."""
    def _th(label: str, cls: str) -> str:
        class_attr = f" class='{cls}'" if cls else ""
        return (f"<th onclick='sortTable(this)' onkeydown=\"if(event.key==='Enter'||event.key===' '){{sortTable(this);event.preventDefault()}}\""
                f" tabindex='0' aria-sort='none' scope='col'{class_attr}>{escape(label)}</th>")
    ths = "".join(_th(label, cls) for label, cls in cols)
    return f"<thead><tr>{ths}</tr></thead>"


def _newest_first(songs: list[dict]) -> list[dict]:
    """Default table order: most recently added first (ties keep title order)."""
    return sorted(songs, key=lambda s: s.get('addedDate', ''), reverse=True)


def _build_nav_maps(songs: list[dict]) -> dict[str, dict[str, tuple]]:
    """For 'diat' and 'chro', map a song's base -> (prev_song, next_song) among the
    songs that actually have a page for that tuning, in table order."""
    maps: dict[str, dict[str, tuple]] = {}
    for tuning_key in ("diat", "chro"):
        ordered = [s for s in songs if s["outputs"][tuning_key]]
        nav = {}
        for i, s in enumerate(ordered):
            prev_s = ordered[i - 1] if i > 0 else None
            next_s = ordered[i + 1] if i + 1 < len(ordered) else None
            nav[s["base"]] = (prev_s, next_s)
        maps[tuning_key] = nav
    return maps


def _added_cell(iso_date: str, lang: str = "fr") -> str:
    if not iso_date:
        return "<td data-sort='0'>—</td>"
    y, m, d = iso_date.split("-")
    key = int(y + m + d)
    shown = f"{d}/{m}/{y}" if lang == "fr" else iso_date
    return f"<td data-sort='{key}'>{shown}</td>"


def _song_row(meta: dict, public_only: bool, pdf_prefix: str = "", nav_maps: dict | None = None,
              lang: str = "fr") -> str:
    base      = meta['base']
    status    = meta['copyrightStatus']
    lyrics    = meta['lyricsLang']
    key_fr    = key_to_french(meta['key'])
    key       = key_label(key_fr, lang)
    composer  = meta['composer']
    title     = meta['title'] or base
    nat        = meta['composerNationality'].lower()
    flag_emoji = COUNTRY_FLAGS.get(nat, '')
    country    = (COUNTRY_NAMES_EN if lang == 'en' else COUNTRY_NAMES).get(nat, '')
    flag       = flag_emoji
    diff       = meta['difficulty']
    youtube    = meta.get('youtube', '')
    diat_keys  = meta.get('diatonicHarmonicaKeys', 'C')
    outputs    = meta['outputs']
    diat       = outputs['diat']
    chro       = outputs['chro']
    mp3s       = outputs['mp3s']

    composer_cell = f"{flag} {escape(composer)}".strip() if composer else flag
    key_num = {
        'do': 0, 'ré': 2, 'mi': 4, 'fa': 5, 'sol': 7, 'la': 9, 'si': 11,
    }.get(key_fr.lower().split('♭')[0].split('♯')[0], 0)

    is_free = status in ("public-domain", "public domain")
    show_links = is_free or not public_only

    nav_maps = nav_maps or {}
    diat_prev, diat_next = nav_maps.get("diat", {}).get(base, (None, None))
    chro_prev, chro_next = nav_maps.get("chro", {}).get(base, (None, None))

    row  = "<tr>"
    row += f"<td data-sort='{escape(title.lower())}'>{escape(title)}</td>"
    category = meta.get("category") or "Non classée"
    row += f"<td class='category' data-sort='{escape(category.lower())}'>{escape(category)}</td>"
    composer_title = f" title='{escape(country)}'" if flag_emoji and country else ""
    row += f"<td data-sort='{escape(composer.lower())}'{composer_title}>{composer_cell}</td>"
    row += f"<td data-sort='{key_num}'>{escape(key)}</td>"
    if show_links:
        row += f"<td class='col-pdf'>{_pdf_cell(diat, mp3s, OUTPUT_DIR, base, 'diatonique', title, page_name('index.html', lang), pdf_prefix, youtube, diat_prev, diat_next, diat_keys, compat_html_for(meta.get('compat'), base, title, lang), lang)}</td>"
        row += difficulty_cell(diff, lang)
        row += f"<td class='col-pdf'>{_pdf_cell(chro, mp3s, OUTPUT_DIR, base, 'chromatique', title, page_name('index.html', lang), pdf_prefix, youtube, chro_prev, chro_next, lang=lang)}</td>"
    else:
        row += "<td class='hidden col-pdf'>—</td>"
        row += difficulty_cell(diff, lang)
        row += "<td class='hidden col-pdf'>—</td>"
    lyrics_names = ", ".join((LANG_NAMES_EN if lang == "en" else LANG_NAMES).get(l, l) for l in lyrics)
    lyrics_title = f" title='{escape(lyrics_names)}'" if lyrics_names else ""
    row += f"<td class='badge'{lyrics_title}>{lyrics_icon(lyrics)}</td>"
    row += copyright_cell(status, composer, lang)
    row += _added_cell(meta.get('addedDate', ''), lang)
    row += "</tr>\n"
    return row


# --------- Page generators ---------

_TABLE_COLS = [  # (translation key, css class)
    ("col_title", ""), ("col_category", ""), ("col_composer", ""), ("col_key", ""),
    ("col_diatonic", "col-pdf"), ("col_difficulty", ""),
    ("col_chromatic", "col-pdf"),
    ("col_lyrics", ""), ("col_rights", ""), ("col_added", "sort-desc-first sort-desc"),
]


def _translated_cols(cols: list[tuple[str, str]], lang: str) -> list[tuple[str, str]]:
    return [(t(key, lang), cls) for key, cls in cols]


def generate_index_html(songs: list[dict]) -> None:
    free   = [s for s in songs if s['copyrightStatus'] in ("public-domain", "public domain")]
    locked = [s for s in songs if s['copyrightStatus'] not in ("public-domain", "public domain")]

    nav_maps = _build_nav_maps(songs)
    for lang in LANGS:
        thead = _table_header(_translated_cols(_TABLE_COLS, lang))
        rows  = "".join(
            _song_row(s, public_only=True, nav_maps=nav_maps, lang=lang) for s in _newest_first(songs)
        )
        title = t("site_title", lang)
        html = render(
            "index.html", lang=lang, page="index.html",
            title=title,
            title_html=f"<h1>{escape(title)}</h1>",
            songs_count=len(songs), free_count=len(free), locked_count=len(locked),
            difficulty_help=t("difficulty_help", lang),
            thead=thead, rows=rows,
        )
        out = os.path.join(OUTPUT_DIR, page_name("index.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info(f"✓ index.html généré ({len(songs)} partitions, {len(free)} libres)")


def generate_gammes_html(gammes: list[dict]) -> None:
    gammes_out = os.path.join(OUTPUT_DIR, "gammes")
    os.makedirs(gammes_out, exist_ok=True)

    for lang in LANGS:
        thead = _table_header([(t("col_gamme_title", lang), ""), (t("col_score", lang), "col-pdf"), ("MP3", "")])

        rows = ""
        for g in gammes:
            title = g['title'] or g['base']
            # each gamme is written for one instrument only (header `instrument`)
            chromatic = 'chromatique' in g.get('instrument', '').lower()
            tuning, files = ('chromatique', g['outputs']['chro']) if chromatic else ('diatonique', g['outputs']['diat'])
            mp3s = g['outputs']['mp3s']
            rows += "<tr>"
            rows += f"<td data-sort='{escape(title.lower())}'>{escape(title)}</td>"
            rows += f"<td class='col-pdf'>{_pdf_cell(files, mp3s, gammes_out, g['base'], tuning, title, page_name('index.html', lang), lang=lang)}</td>"
            rows += f"<td>{_mp3_link(mp3s)}</td>"
            rows += "</tr>\n"

        # links to merged gamme PDFs (if they exist)
        merged_links = ""
        for fname, label_key in [
            ("all_gammes_diatonique.pdf", "all_gammes_diatonic"),
            ("all_gammes_chromatique.pdf", "all_gammes_chromatic"),
        ]:
            if os.path.exists(os.path.join(gammes_out, fname)):
                merged_links += f'<li><a href="{escape(_cache_bust(fname))}">{escape(t(label_key, lang))}</a></li>\n'

        html = render(
            "gammes.html", lang=lang, page="index.html",
            title=t("gammes_title", lang),
            title_html=f"<h1>{escape(t('gammes_h1', lang))}</h1>",
            merged_links=merged_links,
            gammes_count=len(gammes),
            thead=thead, rows=rows,
        )
        out = os.path.join(gammes_out, page_name("index.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info(f"✓ gammes/index.html généré ({len(gammes)} gammes)")


def generate_private_html(songs: list[dict], sha256_hash: str) -> None:
    nav_maps = _build_nav_maps(songs)
    for lang in LANGS:
        thead = _table_header(_translated_cols(_TABLE_COLS, lang))
        rows  = "".join(
            _song_row(s, public_only=False, nav_maps=nav_maps, lang=lang) for s in _newest_first(songs)
        )
        html = render(
            "private.html", lang=lang, page="private.html",
            title=t("private_page_title", lang),
            title_html=f"<h1>{escape(t('private_h1', lang))}</h1>",
            sha256_hash=sha256_hash,
            songs_count=len(songs),
            thead=thead, rows=rows,
            all_diatonique_href=_cache_bust("all_diatonique.pdf"),
            all_chromatique_href=_cache_bust("all_chromatique.pdf"),
            all_partition_href=_cache_bust("all_partition.pdf"),
            all_suzuki5_href=_cache_bust("all_suzuki5.pdf"),
        )
        out = os.path.join(OUTPUT_DIR, page_name("private.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info(f"✓ private.html généré ({len(songs)} partitions, hash={sha256_hash[:8]}…)")


def generate_liens_utiles_html(md_path: str = LIENS_UTILES_MD) -> None:
    """Convert liens_utiles.md (and its translations) to standalone HTML pages in the output dir."""
    extra_style = """\
.content{background:var(--surface);padding:1.5em 2em;border:1px solid var(--border);
         border-radius:4px;max-width:900px}
.content h1{margin-top:0}
.content ul{padding-left:1.4em}
.content a{display:inline-flex;align-items:center;min-height:24px;color:var(--accent)}"""

    for lang in LANGS:
        path = page_name(md_path, lang)  # liens_utiles.md / liens_utiles.en.md
        if not os.path.exists(path):
            logger.warning(f"⚠️  Fichier '{path}' introuvable")
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        body = markdown.markdown(
            text,
            extensions=["toc"],
            extension_configs={"toc": {"slugify": slugify_unicode}},
            tab_length=2,
        )
        html = render(
            "content_page.html", lang=lang, page="liens-utiles.html",
            title=t("nav_links", lang).split(" ", 1)[1],
            extra_style=extra_style,
            content=body,
        )
        out = os.path.join(OUTPUT_DIR, page_name("liens-utiles.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info("✓ liens-utiles.html généré")


def copy_notes_page() -> None:
    """Copy the pre-built static notes pages (see notes_page.py) into the output dir."""
    for lang in LANGS:
        src = page_name(NOTES_PAGE, lang)
        if not os.path.isfile(src):
            logger.warning(f"⚠️  {src} introuvable (lancer python notes_page.py)")
            continue
        shutil.copyfile(src, os.path.join(OUTPUT_DIR, page_name("notes-harmonica.html", lang)))
    logger.info("✓ notes-harmonica.html copié")


def copy_pdfjs() -> None:
    """Copy the vendored PDF.js build used by the player pages into the output dir."""
    dest = os.path.join(OUTPUT_DIR, PDFJS_DIR)
    shutil.copytree(PDFJS_SRC, dest, dirs_exist_ok=True)
    logger.info("✓ PDF.js copié")


def _difficulte_content(lang: str) -> str:
    c = complexity
    s = c.JUMP_MIN_HOLES

    def num(x: float) -> str:
        return fmt_num(x, lang)

    def mn(x: float) -> str:
        return f"<mn>{num(x)}</mn>"

    speed_rows = "".join(
        f"<tr><td>{badge}</td><td>{label if lang == 'fr' else c.SPEED_LABELS_EN[label]}</td>"
        f"<td>V ≥ {num(threshold)}</td></tr>\n"
        for threshold, badge, label in c.SPEED_LEVELS
    )

    if lang == "fr":
        return f"""\
<h1>Calcul de la difficulté</h1>

<p>La difficulté de chaque partition est calculée automatiquement à partir de la mélodie
du fichier LilyPond (variable <code>melodie</code>), pour l'harmonica diatonique utilisé par
la tablature : Richter 10 trous (Do, Ré, Mi, Fa, Sol, La, Si♭) ou Suzuki 5 trous.</p>

<h2>1. Position des notes</h2>
<p>Chaque note est convertie en écart en demi-tons par rapport à la tonique de l'harmonica,
puis associée à un trou <i>h</i> et à une technique (soufflé/aspiré, bend, overblow, overdraw),
avec la même table que la tablature. Les notes hors de la tessiture sont ignorées.</p>

<h2>2. Score technique <i>T</i></h2>
<table>
<thead><tr><th>Symbole</th><th>Variable</th><th>Ce qui est compté</th><th>Poids</th></tr></thead>
<tbody>
<tr><td>↕</td><td><i>B</i></td><td>notes demandant un bend (altération)</td><td>{num(c.WEIGHT_BEND)}</td></tr>
<tr><td>⊕</td><td><i>O</i></td><td>notes demandant un overblow</td><td>{num(c.WEIGHT_OVERBLOW)}</td></tr>
<tr><td>⊗</td><td><i>D</i></td><td>notes demandant un overdraw</td><td>{num(c.WEIGHT_OVERDRAW)}</td></tr>
<tr><td>↔</td><td><i>J</i></td><td>grands écarts : sauts d'au moins {s} trous entre deux notes successives,
  pondérés par leur taille</td><td>{num(c.WEIGHT_JUMP)}</td></tr>
<tr><td>▲</td><td><i>A</i></td><td>notes jouées dans les aigus (trous {c.HIGH_HOLE_MIN} et 10)</td><td>{num(c.WEIGHT_HIGH)}</td></tr>
</tbody>
</table>

<math display="block">
  <mi>T</mi><mo>=</mo>
  <msub><mi>w</mi><mi>B</mi></msub><mi>B</mi><mo>+</mo>
  <msub><mi>w</mi><mi>O</mi></msub><mi>O</mi><mo>+</mo>
  <msub><mi>w</mi><mi>D</mi></msub><mi>D</mi><mo>+</mo>
  <msub><mi>w</mi><mi>J</mi></msub><mi>J</mi><mo>+</mo>
  <msub><mi>w</mi><mi>A</mi></msub><mi>A</mi>
</math>

<p>Avec les poids actuels :</p>
<math display="block">
  <mi>T</mi><mo>=</mo>
  {mn(c.WEIGHT_BEND)}<mi>B</mi><mo>+</mo>
  {mn(c.WEIGHT_OVERBLOW)}<mi>O</mi><mo>+</mo>
  {mn(c.WEIGHT_OVERDRAW)}<mi>D</mi><mo>+</mo>
  {mn(c.WEIGHT_JUMP)}<mi>J</mi><mo>+</mo>
  {mn(c.WEIGHT_HIGH)}<mi>A</mi>
</math>

<p>En notant <i>h<sub>i</sub></i> le trou de la <i>i</i>-ème note et
<i>s</i> = {s} le seuil d'un grand écart :</p>
<math display="block">
  <mi>J</mi><mo>=</mo>
  <munder>
    <mo>∑</mo>
    <mrow><mi>i</mi><mo>:</mo><mo>|</mo><msub><mi>h</mi><mi>i</mi></msub><mo>−</mo>
      <msub><mi>h</mi><mrow><mi>i</mi><mo>−</mo><mn>1</mn></mrow></msub><mo>|</mo><mo>≥</mo><mi>s</mi></mrow>
  </munder>
  <mrow><mo>(</mo><mo>|</mo><msub><mi>h</mi><mi>i</mi></msub><mo>−</mo>
    <msub><mi>h</mi><mrow><mi>i</mi><mo>−</mo><mn>1</mn></mrow></msub><mo>|</mo>
    <mo>−</mo><mi>s</mi><mo>+</mo><mn>1</mn><mo>)</mo></mrow>
  <mspace width="2em"/>
  <mi>A</mi><mo>=</mo>
  <mo>#</mo><mrow><mo>{{</mo><mi>i</mi><mo>:</mo><msub><mi>h</mi><mi>i</mi></msub><mo>≥</mo>{mn(c.HIGH_HOLE_MIN)}<mo>}}</mo></mrow>
</math>

<p>Un saut de {s} trous compte donc 1, un saut de {s + 1} trous compte 2, etc.
Le badge ↔ affiche le nombre de grands écarts, et <i>J</i> leur somme pondérée.</p>

<table>
<thead><tr><th>Niveau</th><th>Condition</th></tr></thead>
<tbody>
<tr><td>🟢 facile</td><td>T = 0</td></tr>
<tr><td>🟡 moyen</td><td>0 &lt; T ≤ {num(c.LEVEL_MEDIUM_MAX)}</td></tr>
<tr><td>🔴 difficile</td><td>T &gt; {num(c.LEVEL_MEDIUM_MAX)}</td></tr>
</tbody>
</table>

<h2>3. Indice de vitesse <i>V</i></h2>
<p>À partir du tempo (<code>\\tempo 4 = …</code>, {c.DEFAULT_TEMPO} par défaut) et de la plus petite
valeur de note <i>d</i> de la mélodie (4 = noire, 8 = croche, 16 = double croche ;
{c.DEFAULT_FASTEST} par défaut) :</p>
<math display="block">
  <mi>V</mi><mo>=</mo>
  <mfrac><mrow><mi>tempo</mi><mo>×</mo><mi>d</mi></mrow>{mn(c.SPEED_DIVISOR)}</mfrac>
</math>
<table>
<thead><tr><th></th><th>Vitesse</th><th>Condition</th></tr></thead>
<tbody>
{speed_rows}</tbody>
</table>

<h2>4. Tri de la colonne Difficulté</h2>
<math display="block"><mi>S</mi><mo>=</mo><mi>T</mi><mo>+</mo><mi>V</mi></math>

<h2>5. Jouer sur un autre harmonica</h2>
<p>Ce bloc, affiché sur les pages des partitions diatoniques Richter, ne fait pas partie du score de
difficulté. Il propose la même partition pour un harmonica d'une autre tonalité (Do, Ré♭, Ré, Mi♭, Mi, Fa,
Fa♯, Sol, La♭, La, Si♭, Si).</p>
<ul>
  <li><b>Même tablature</b> : jouer la tablature sur un harmonica d'une autre tonalité demande exactement les
    mêmes gestes, donc les mêmes altérations (bends, overblows, overdraws). Seule la hauteur du morceau change.</li>
  <li><b>Transposition</b> : la partition est recompilée avec toutes ses notes et ses accords décalés du plus court
    intervalle possible (de −6 à +5 demi-tons). Par exemple, un morceau écrit pour un harmonica en Mi♭ et joué sur
    un harmonica en Do est transposé de 3 demi-tons vers le bas. Les numéros de tablature sont ceux du
    fichier d'origine, calculés avant la transposition.</li>
  <li><b>Fichiers</b> : ces variantes sont générées automatiquement à la compilation (option LilyPond
    <code>-dplay-on</code>, voir <code>include/harmonica.ly</code>), en PDF uniquement, sans enregistrement audio.
    Elles ne sont pas produites pour les partitions Suzuki 5 trous, ni pour celles marquées
    <code>transposition = "false"</code> dans leur en-tête.</li>
</ul>

<h2>Limites</h2>
<ul>
  <li>Les notes sont comptées, pas les passages : une chanson longue a un score plus élevé.</li>
  <li>Les silences et les respirations ne sont pas pris en compte dans les écarts.</li>
  <li>Un seul accordage est utilisé par partition (un changement d'harmonica en cours de morceau est ignoré).</li>
  <li>Les partitions transposées ne sont produites que pour le diatonique Richter (ni Suzuki 5 trous, ni chromatique).</li>
</ul>
"""

    return f"""\
<h1>Difficulty calculation</h1>

<p>The difficulty of each score is computed automatically from the melody in the LilyPond file
(the <code>melodie</code> variable), for the diatonic harmonica used by the tablature:
10-hole Richter (C, D, E, F, G, A, B♭) or 5-hole Suzuki.</p>

<h2>1. Note positions</h2>
<p>Each note is converted into a number of semitones above the harmonica's root, then mapped to a hole <i>h</i>
and a technique (blow/draw, bend, overblow, overdraw), using the same table as the tablature.
Notes outside the range are ignored.</p>

<h2>2. Technique score <i>T</i></h2>
<table>
<thead><tr><th>Symbol</th><th>Variable</th><th>What is counted</th><th>Weight</th></tr></thead>
<tbody>
<tr><td>↕</td><td><i>B</i></td><td>notes requiring a bend</td><td>{num(c.WEIGHT_BEND)}</td></tr>
<tr><td>⊕</td><td><i>O</i></td><td>notes requiring an overblow</td><td>{num(c.WEIGHT_OVERBLOW)}</td></tr>
<tr><td>⊗</td><td><i>D</i></td><td>notes requiring an overdraw</td><td>{num(c.WEIGHT_OVERDRAW)}</td></tr>
<tr><td>↔</td><td><i>J</i></td><td>big jumps: leaps of at least {s} holes between two successive notes,
  weighted by their size</td><td>{num(c.WEIGHT_JUMP)}</td></tr>
<tr><td>▲</td><td><i>A</i></td><td>notes played in the high register (holes {c.HIGH_HOLE_MIN} to 10)</td><td>{num(c.WEIGHT_HIGH)}</td></tr>
</tbody>
</table>
<math display="block">
  <mi>T</mi><mo>=</mo>
  <msub><mi>w</mi><mi>B</mi></msub><mi>B</mi><mo>+</mo>
  <msub><mi>w</mi><mi>O</mi></msub><mi>O</mi><mo>+</mo>
  <msub><mi>w</mi><mi>D</mi></msub><mi>D</mi><mo>+</mo>
  <msub><mi>w</mi><mi>J</mi></msub><mi>J</mi><mo>+</mo>
  <msub><mi>w</mi><mi>A</mi></msub><mi>A</mi>
</math>

<p>With the current weights:</p>
<math display="block">
  <mi>T</mi><mo>=</mo>
  {mn(c.WEIGHT_BEND)}<mi>B</mi><mo>+</mo>
  {mn(c.WEIGHT_OVERBLOW)}<mi>O</mi><mo>+</mo>
  {mn(c.WEIGHT_OVERDRAW)}<mi>D</mi><mo>+</mo>
  {mn(c.WEIGHT_JUMP)}<mi>J</mi><mo>+</mo>
  {mn(c.WEIGHT_HIGH)}<mi>A</mi>
</math>

<p>Writing <i>h<sub>i</sub></i> for the hole of the <i>i</i>-th note and
<i>s</i> = {s} for the big-jump threshold:</p>
<math display="block">
  <mi>J</mi><mo>=</mo>
  <munder>
    <mo>∑</mo>
    <mrow><mi>i</mi><mo>:</mo><mo>|</mo><msub><mi>h</mi><mi>i</mi></msub><mo>−</mo>
      <msub><mi>h</mi><mrow><mi>i</mi><mo>−</mo><mn>1</mn></mrow></msub><mo>|</mo><mo>≥</mo><mi>s</mi></mrow>
  </munder>
  <mrow><mo>(</mo><mo>|</mo><msub><mi>h</mi><mi>i</mi></msub><mo>−</mo>
    <msub><mi>h</mi><mrow><mi>i</mi><mo>−</mo><mn>1</mn></mrow></msub><mo>|</mo>
    <mo>−</mo><mi>s</mi><mo>+</mo><mn>1</mn><mo>)</mo></mrow>
  <mspace width="2em"/>
  <mi>A</mi><mo>=</mo>
  <mo>#</mo><mrow><mo>{{</mo><mi>i</mi><mo>:</mo><msub><mi>h</mi><mi>i</mi></msub><mo>≥</mo>{mn(c.HIGH_HOLE_MIN)}<mo>}}</mo></mrow>
</math>

<p>A leap of {s} holes therefore counts 1, a leap of {s + 1} holes counts 2, and so on.
The ↔ badge shows the number of big jumps, and <i>J</i> their weighted sum.</p>

<table>
<thead><tr><th>Level</th><th>Condition</th></tr></thead>
<tbody>
<tr><td>🟢 easy</td><td>T = 0</td></tr>
<tr><td>🟡 medium</td><td>0 &lt; T ≤ {num(c.LEVEL_MEDIUM_MAX)}</td></tr>
<tr><td>🔴 hard</td><td>T &gt; {num(c.LEVEL_MEDIUM_MAX)}</td></tr>
</tbody>
</table>

<h2>3. Speed index <i>V</i></h2>
<p>From the tempo (<code>\\tempo 4 = …</code>, {c.DEFAULT_TEMPO} by default) and the smallest
note value <i>d</i> of the melody (4 = quarter note, 8 = eighth note, 16 = sixteenth note;
{c.DEFAULT_FASTEST} by default):</p>
<math display="block">
  <mi>V</mi><mo>=</mo>
  <mfrac><mrow><mi>tempo</mi><mo>×</mo><mi>d</mi></mrow>{mn(c.SPEED_DIVISOR)}</mfrac>
</math>
<table>
<thead><tr><th></th><th>Speed</th><th>Condition</th></tr></thead>
<tbody>
{speed_rows}</tbody>
</table>

<h2>4. Sorting the Difficulty column</h2>
<math display="block"><mi>S</mi><mo>=</mo><mi>T</mi><mo>+</mo><mi>V</mi></math>

<h2>5. Playing on another harmonica</h2>
<p>This block, shown on the pages of diatonic Richter scores, is not part of the difficulty score.
It offers the same score for a harmonica in another key (C, D♭, D, E♭, E, F, F♯, G, A♭, A, B♭, B).</p>
<ul>
  <li><b>Same tablature</b>: playing the tablature on a harmonica in another key requires exactly the same
    gestures, hence the same bends, overblows and overdraws. Only the pitch of the piece changes.</li>
  <li><b>Transposition</b>: the score is recompiled with all its notes and chords shifted by the shortest possible
    interval (from −6 to +5 semitones). For example, a piece written for an E♭ harmonica and played on a
    C harmonica is transposed 3 semitones down. The tablature numbers are those of the original
    file, computed before the transposition.</li>
  <li><b>Files</b>: these variants are generated automatically during compilation (LilyPond option
    <code>-dplay-on</code>, see <code>include/harmonica.ly</code>), as PDF only, without audio recording.
    They are not produced for 5-hole Suzuki scores, nor for those marked
    <code>transposition = "false"</code> in their header.</li>
</ul>

<h2>Limitations</h2>
<ul>
  <li>Notes are counted, not passages: a long song gets a higher score.</li>
  <li>Rests and breaths are not taken into account in the jumps.</li>
  <li>Only one tuning is used per score (a harmonica change in the middle of a piece is ignored).</li>
  <li>Transposed scores are only produced for the diatonic Richter (neither 5-hole Suzuki nor chromatic).</li>
</ul>
"""


def generate_difficulte_html() -> None:
    """Document the difficulty formula of complexity.py, with its current weights."""
    extra_style = """\
.content{background:var(--surface);padding:1.5em 2em;border:1px solid var(--border);
         border-radius:4px;max-width:900px}
.content h1{margin-top:0}
.content a{color:var(--accent)}
.content math[display=block]{margin:1em 0;font-size:1.15em}
.content table{width:auto}"""

    for lang in LANGS:
        html = render(
            "content_page.html", lang=lang, page="difficulte.html",
            title=t("nav_difficulty", lang).split(" ", 1)[1],
            extra_style=extra_style,
            content=_difficulte_content(lang),
        )
        out = os.path.join(OUTPUT_DIR, page_name("difficulte.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info("✓ difficulte.html généré")


# Les 7 tonalités d'harmonica diatonique conseillées pour commencer
# (https://harmonicaland.com/fr/de-quelles-tonalites-dharmonica-avez-vous-besoin-2/).
RECOMMENDED_KEYS = ("C", "A", "G", "D", "Bb", "F", "E")
KEY_LABELS_FR = {
    "C": "Do", "Db": "Ré♭", "D": "Ré", "Eb": "Mi♭", "E": "Mi", "F": "Fa",
    "F#": "Fa♯", "G": "Sol", "Ab": "La♭", "A": "La", "Bb": "Si♭", "B": "Si",
}


def harmonica_key_stats(songs: list[dict]) -> dict:
    """Count, per Richter diatonic key, the songs whose diatonic tab targets it.

    A song needing two harmonicas (e.g. 'D+G') counts once for each. Suzuki
    5-hole songs are ignored (they are not a Richter tuning)."""
    by_key: dict[str, list[dict]] = {k: [] for k in KEY_LABELS_FR}
    richter = 0
    for song in songs:
        keys = song["diatonicHarmonicaKeys"].split("+")
        if keys == ["Suzuki 5"]:
            continue
        richter += 1
        for k in keys:
            if k in by_key:
                by_key[k].append(song)
    return {"by_key": by_key, "richter": richter}


def _key_name(k: str, lang: str) -> str:
    """'Do (C)' in French, 'C' in English."""
    return f"{KEY_LABELS_FR[k]} ({k})" if lang == "fr" else k


def _statistiques_content(songs: list[dict], lang: str) -> str:
    fr = lang == "fr"
    st = harmonica_key_stats(songs)
    by_key, total = st["by_key"], st["richter"]

    def pct(n: int) -> str:
        return fmt_num(round(100 * n / total, 1), lang) if total else "0"

    ranked = sorted(by_key, key=lambda k: (-len(by_key[k]), KEY_LABELS_FR[k]))
    top = max((len(v) for v in by_key.values()), default=0) or 1
    rec_label = "✅ conseillé" if fr else "✅ recommended"
    rows = ""
    for k in ranked:
        n = len(by_key[k])
        rec = k in RECOMMENDED_KEYS
        rows += (
            f"<tr><td>{_key_name(k, lang)}</td><td class='num'>{n}</td>"
            f"<td class='num'>{pct(n)} %</td>"
            f"<td><div class='bar{' rec' if rec else ''}' style='width:{100 * n / top:.1f}%'></div></td>"
            f"<td>{rec_label if rec else ''}</td></tr>\n"
        )

    rec_count = sum(len(by_key[k]) for k in RECOMMENDED_KEYS)
    other_keys = [k for k in ranked if k not in RECOMMENDED_KEYS]
    other_count = sum(len(by_key[k]) for k in other_keys)
    unused_rec = [k for k in RECOMMENDED_KEYS if not by_key[k]]
    rec_ranked = [k for k in ranked if k in RECOMMENDED_KEYS]

    other_items = "".join(
        f"<li><b>{_key_name(k, lang)}</b> : "
        + ", ".join(escape(x.get("title") or x["base"]) for x in by_key[k])
        + "</li>\n"
        for k in other_keys if by_key[k]
    )
    most = ", ".join(f"{_key_name(k, lang)} ({len(by_key[k])})" for k in rec_ranked[:3])
    least = ", ".join(f"{_key_name(k, lang)} ({len(by_key[k])})" for k in rec_ranked[:-4:-1])
    unused = ", ".join(_key_name(k, lang) for k in unused_rec)
    link = "https://harmonicaland.com/fr/de-quelles-tonalites-dharmonica-avez-vous-besoin-2/"

    if fr:
        unused_txt = (
            "Toutes les tonalités conseillées sont utilisées par au moins une partition."
            if not unused_rec else f"Tonalités conseillées sans aucune partition : {unused}."
        )
        return f"""\
<h1>Statistiques des tonalités</h1>

<p>Répartition des {total} partitions pour harmonica diatonique Richter selon la tonalité de
l'harmonica utilisée par leur tablature. Une partition qui demande deux harmonicas (par exemple Ré + Sol)
compte pour chacun, donc la somme des pourcentages peut dépasser 100 %.</p>

<h2>Tonalités utilisées</h2>
<table>
<thead><tr><th>Harmonica</th><th>Partitions</th><th>Part</th><th></th><th></th></tr></thead>
<tbody>
{rows}</tbody>
</table>

<h2>Comparaison avec les 7 harmonicas conseillés</h2>
<p>Le jeu de départ conseillé par
<a href="{link}">Harmonicaland</a>
comprend les harmonicas en Do (C), La (A), Sol (G), Ré (D), Si♭ (Bb), Fa (F) et Mi (E).</p>
<ul>
  <li><b>Couverture</b> : ces 7 tonalités couvrent {rec_count} partitions sur {total} ({pct(rec_count)} %).
    Les {len(other_keys)} autres tonalités en couvrent {other_count} ({pct(other_count)} %).</li>
  <li><b>Tonalités conseillées les plus utilisées</b> : {most}.</li>
  <li><b>Tonalités conseillées les moins utilisées</b> : {least}.</li>
  <li>{unused_txt}</li>
</ul>

<h2>Partitions hors du jeu conseillé</h2>
<ul>
{other_items}</ul>
<p>Grâce aux variantes transposées (voir <a href="difficulte.html">le calcul de la difficulté</a>),
ces partitions peuvent aussi se jouer sur un harmonica conseillé.</p>
"""

    unused_txt = (
        "All the recommended keys are used by at least one score."
        if not unused_rec else f"Recommended keys with no score at all: {unused}."
    )
    return f"""\
<h1>Key statistics</h1>

<p>Breakdown of the {total} scores for 10-hole Richter diatonic harmonica by the key of the
harmonica used by their tablature. A score that needs two harmonicas (for example D + G)
counts for each of them, so the percentages can add up to more than 100%.</p>

<h2>Keys in use</h2>
<table>
<thead><tr><th>Harmonica</th><th>Scores</th><th>Share</th><th></th><th></th></tr></thead>
<tbody>
{rows}</tbody>
</table>

<h2>Comparison with the 7 recommended harmonicas</h2>
<p>The starter set recommended by
<a href="{link}">Harmonicaland</a>
(page in French) is made of the harmonicas in C, A, G, D, B♭ (Bb), F and E.</p>
<ul>
  <li><b>Coverage</b>: these 7 keys cover {rec_count} of {total} scores ({pct(rec_count)}%).
    The other {len(other_keys)} keys cover {other_count} ({pct(other_count)}%).</li>
  <li><b>Most used recommended keys</b>: {most}.</li>
  <li><b>Least used recommended keys</b>: {least}.</li>
  <li>{unused_txt}</li>
</ul>

<h2>Scores outside the recommended set</h2>
<ul>
{other_items}</ul>
<p>Thanks to the transposed variants (see <a href="difficulte.en.html">the difficulty calculation</a>),
these scores can also be played on a recommended harmonica.</p>
"""


def generate_statistiques_html(songs: list[dict]) -> None:
    """Page of statistics: harmonica keys used by the scores vs the 7 recommended ones."""
    extra_style = """\
.content{background:var(--surface);padding:1.5em 2em;border:1px solid var(--border);
         border-radius:4px;max-width:900px}
.content h1{margin-top:0}
.content a{color:var(--accent)}
.content table{width:auto}
.content td.num{text-align:right}
.content td .bar{height:1em;min-width:2px;background:var(--muted);border-radius:2px}
.content td .bar.rec{background:var(--accent)}
.content td:nth-child(4){width:250px}"""

    for lang in LANGS:
        html = render(
            "content_page.html", lang=lang, page="statistiques.html",
            title=t("stats_title", lang),
            extra_style=extra_style,
            content=_statistiques_content(songs, lang),
        )
        out = os.path.join(OUTPUT_DIR, page_name("statistiques.html", lang))
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
    logger.info("✓ statistiques.html généré")


# --------- Summary ---------

def log_summary(songs: list[dict]) -> None:
    key_counts: dict[str, int]    = {}
    status_counts: dict[str, int] = {}
    lang_counts: dict[str, int]   = {}
    missing_diat = []
    missing_chro = []

    for meta in songs:
        k = key_to_french(meta.get("key", "unknown"))
        key_counts[k] = key_counts.get(k, 0) + 1
        s = meta.get("copyrightStatus", "unknown")
        status_counts[s] = status_counts.get(s, 0) + 1
        for lang in meta.get("lyricsLang", []):
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
        if not meta['outputs']['diat']:
            missing_diat.append(meta['base'])
        if not meta['outputs']['chro']:
            missing_chro.append(meta['base'])

    logger.info(f"  Statuts copyright : {status_counts}")
    logger.info(f"  Clés : {key_counts}")
    if lang_counts:
        logger.info(f"  Langues : {lang_counts}")
    if missing_diat:
        logger.warning(f"  ⚠️  Sans diatonique : {missing_diat}")
    if missing_chro:
        logger.warning(f"  ⚠️  Sans chromatique : {missing_chro}")


# --------- Entry point ---------

def main() -> None:
    if not os.path.exists(OUTPUT_DIR):
        logger.error(f"❌ ERREUR: Le dossier '{OUTPUT_DIR}' n'existe pas!")
        sys.exit(1)

    logger.info("Lecture des partitions .ly...")
    songs  = collect_songs()
    gammes = collect_gammes()
    logger.info(f"✓ {len(songs)} partitions · {len(gammes)} gammes")

    generate_index_html(songs)
    generate_gammes_html(gammes)
    generate_private_html(songs, PRIVATE_HASH)
    generate_liens_utiles_html()
    generate_difficulte_html()
    generate_statistiques_html(songs)
    copy_notes_page()
    copy_pdfjs()
    log_summary(songs)


if __name__ == "__main__":
    main()
