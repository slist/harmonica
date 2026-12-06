from harmonica_compat import analyze_compatibility


def test_compatibility_accepts_richter_with_prefer_blow_3():
    content = r"""
\language "français"
#(define prefer-blow-3 #t)
melodie = { do4 sol4 }
\diatonicCHarmonicaTab \relative do'' { \melodie }
"""

    result = analyze_compatibility(content)

    assert result is not None
    assert result["notes"] == 2


def test_compatibility_excludes_suzuki_five_layout():
    content = r"""
\language "français"
melodie = { do4 sol4 }
\diatonicSuzukiFiveHarmonicaTab \relative do'' { \melodie }
"""

    assert analyze_compatibility(content) is None
