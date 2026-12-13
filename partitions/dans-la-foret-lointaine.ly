\version "2.24.4"

\header {
  title = "Dans la forêt lointaine"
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
  do8 | fa8. fa16 fa8 la | fa4 fa8 la | sol8. fa16 sol8 la | fa4 r8
  \break
  do8 | fa8. fa16 fa8 la | fa4 fa8 la | sol8. fa16 sol8 la | fa4 r8
  \break
  \repeat volta 2 {
    do'8 | la4 r8 do8 | la4 r8 do8 | sib8. la16 sib8 do8 | la4 r8 
  }
  \bar ":|."
}
\addlyrics {
  Dans la fo -- rêt loin -- tai -- ne, on en -- tend le cou -- cou.
  Du haut de son grand chê -- ne, il ré -- pond au hi -- bou.
  Cou -- cou, cou -- cou, on en -- tend le cou -- cou.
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

\markup { \bold "Harmonica diatonique" }
\diatoniqueScore
\markup { \bold "Harmonica chromatique" }
\chromatiqueScore
\markup { \bold "Partition (sans tablature)" }
\partitionScore
\midiScore
