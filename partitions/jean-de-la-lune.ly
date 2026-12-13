\version "2.24.4"

\header {
  title = "Jean de la lune"
  category = "Comptine"
  composer = "Traditionnel"
  instrument = "Harmonica diatonique en do (C)"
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
  \time 6/8
  %\clef "treble^8"
  \key do \major
  \tempo 4 = 80
  
  do8 do do do sol do | mi4 do8 sol4. |mi'8 mi mi mi do mi |
  \break
  sol4 mi8 do4. | do8 do do do sol do | mi4 do8 sol4. | sol4 sol'8 sol,4 sol'8 |
  \break
  do,4. sol8 do mi | sol2. | mi4. sol,8 do mi | sol2. | do,2. 
  
  \bar "|."
}
\addlyrics {
  Par u -- ne tiè -- de nuit de prin -- temps, il y a bien de ce -- la
  cent ans, que sous un brin de per -- sil, sans bruit tout me -- nu na --
  "quit :" Jean de la lu -- ne, Jean de la lu -- ne.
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
      \diatonicHarmonicaTab \relative do'' {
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
