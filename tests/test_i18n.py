import re
import string

import generate_index
import i18n
from harmonica_compat import analyze_compatibility

LY = "\\relative c' { \\key c \\major c4 d e f g a b c }\n"
SONG = "melodie = " + LY + "\\diatonicHarmonicaTab \\melodie\n"


def _fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_every_string_is_translated_with_the_same_placeholders():
    for key, texts in i18n.STRINGS.items():
        assert set(texts) == set(i18n.LANGS), key
        assert len({frozenset(_fields(text)) for text in texts.values()}) == 1, key


def test_english_pages_get_a_language_suffix_next_to_the_french_ones():
    assert i18n.page_name("index.html", "fr") == "index.html"
    assert i18n.page_name("index.html", "en") == "index.en.html"
    assert i18n.page_name("tonalites/D/a_diatonique.html", "en") == "tonalites/D/a_diatonique.en.html"
    assert i18n.lang_urls("difficulte.html") == {"fr": "difficulte.html", "en": "difficulte.en.html"}


def test_key_label_uses_letters_in_english():
    assert generate_index.key_label("Ré♭", "en") == "D♭"
    assert generate_index.key_label("Sol", "en") == "G"
    assert generate_index.key_label("Sol", "fr") == "Sol"


def test_rendered_page_links_to_its_other_language_version():
    html = generate_index.render("content_page.html", lang="en", page="difficulte.html",
                                 title="x", extra_style="", content="")
    assert '<html lang="en">' in html
    assert '"fr": "difficulte.html"' in html and '"en": "difficulte.en.html"' in html
    assert 'href="index.en.html"' in html


def test_transposed_variants_are_written_in_both_languages(tmp_path, monkeypatch):
    out = tmp_path / "output"
    (out / generate_index.TRANSPOSED_DIR / "D").mkdir(parents=True)
    (out / generate_index.TRANSPOSED_DIR / "D" / "song_diatonique.pdf").write_bytes(b"%PDF")
    monkeypatch.setattr(generate_index, "OUTPUT_DIR", str(out))
    compat = analyze_compatibility(SONG)

    html = {lang: generate_index.compat_html_for(compat, "song", "Song", lang) for lang in i18n.LANGS}

    folder = out / generate_index.TRANSPOSED_DIR / "D"
    assert (folder / "song_diatonique.html").exists()
    assert (folder / "song_diatonique.en.html").exists()
    assert "score in D" in html["en"] and "partition en D" in html["fr"]
    assert "song_diatonique.en.html" in html["en"]
    assert 'href="../../index.en.html"' in (folder / "song_diatonique.en.html").read_text(encoding="utf-8")
    assert not re.search(r"Jouer sur un autre|partition en", html["en"])
