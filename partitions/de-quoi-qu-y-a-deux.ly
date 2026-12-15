\version "2.24.4"

\header {
  title = "De quoi qu'y a deux"
  category = "Comptine"
  composer = "Traditionnel"
  instrument = "Harmonica diatonique en Fa (F)"
  lyricsLang = #'(fr)
  copyrightStatus = "public-domain"
  composerNationality = "fr"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

\language "français"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

melodie = {
  \time 2/4
  \clef "treble^8"
  \key fa \major
  \tempo 4 = 80

  \partial 8
  do8 | fa4 sol8 la | fa4. do8 | fa4 sol8 la | fa4.
  \break
  do'8 | do8. sib16 la8 sib8 | do8. sib16 la8 sib8 | do8. sib16 la8 sib8 | do4.
  \break
  do,8 | fa4 sol | la8. do16 do8 sib | la4 sol | fa2 
  \bar "|."
}
\addlyrics {
  De quoi "qu'y" a "deux ?" "Y'a" deux tes -- ta -- ments,
  "l'an" -- cien et le nou -- veau au -- au -- au -- au -- au -- au -- au -- au.
  Mais y a "qu'un" "ch'veu" sur la "têt'" à Mathieu. 
}
accords = \chordmode {
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore =
\score {
  <<
    \new Staff {
      \diatonicFHarmonicaTab \relative do'' {
        \melodie
      }
    }
  >>
  \layout { }
}

% ============================
% SCORE CHROMATIQUE
% ============================

chromatiqueScore =
\score {
  <<
    \new ChordNames {
      \accords
    }
    \new Staff {
      \chromaticHarmonicaTab \relative do'' {
        \clef "treble"
        \melodie
      }
    }
  >>
  \layout { }
}

% ============================
% SCORE PARTITION (sans tablature harmonica)
% ============================

partitionScore =
\score {
  <<
    \new ChordNames {
      \accords
    }
    \new Staff {
      \relative do'' {
        \melodie
      }
    }
  >>
  \layout { }
}

% ============================
% SCORE MIDI
% ============================

midiScore =
\score {
  \new Staff {
    \set Staff.midiInstrument = #"harmonica"
    \unfoldRepeats \relative do'' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 80
  }
}

% Inclusion conditionnelle des scores
#(if compile-diatonique
     (ly:parser-include-string "\\diatoniqueScore"))
#(if compile-chromatique
     (ly:parser-include-string "\\chromatiqueScore"))
#(if compile-partition
     (ly:parser-include-string "\\partitionScore"))
#(if compile-midi
     (ly:parser-include-string "\\midiScore"))

% CI-IGNORE-BELOW : lignes de test manuel local, toujours ignorées par la compilation GitHub Actions
\markup { \vspace #2 }
\markup { \bold "Harmonica diatonique" }
\diatoniqueScore
\markup { \vspace #2 }
\markup { \bold "Harmonica chromatique" }
\chromatiqueScore
\markup { \vspace #2 }
\markup { \bold "Partition (sans tablature)" }
\partitionScore
\midiScore
