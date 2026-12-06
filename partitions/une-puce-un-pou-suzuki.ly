\version "2.24.3"

\header {
  title = "Une puce, un pou (Suzuki)"
  category = "Comptine"
  composer = "Traditionnel"
  arranger = "Pour suzuki 5 trous"
  lyricsLang = #'(fr)
  copyrightStatus = "public-domain"
  composerNationality = "fr"
  youtube = "https://www.youtube.com/watch?v=7Tf3t2mezBY"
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
  \time 4/4
  %\clef "treble^8"
  %\key sol \major % Tonalité de Sol majeur (fa♯)
  
  %\partial 8 % anacrouse
    
  sol4 re si' sol | la8 la re, re si' si sol4 sol re si' sol |
  \break
  la8 la re, re sol4 r4 | sol8 sol sol si re,4 re | sol8 sol sol si re re re4 |
  \break
  sol,8 sol sol si re,4 re | si'8 si la la sol4 r4 | sol8 sol sol si re,4 re |
  \break
  sol8 sol sol si re re re4 | sol,8 sol sol si re,4 re | si'8 si la la sol4 r4 |
  \bar "|."
}
\addlyrics {
Une puce, un pou, as -- sis sur un ta -- bou -- ret, Jou -- aient aux cartes,
La pu -- ce per -- dait, La puce en co -- lè -- re, At -- tra -- pa le pou, pou, pou,
Le je -- ta par ter -- re, Lui tor -- dit le cou. Ma -- da -- me la pu -- ce,
Qu'a -- vez -- vous fait là, là, là? J'ai com -- mis un cri -- me, Un as -- sas -- si -- nat.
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
      \diatonicSuzukiFiveHarmonicaTab \relative do'' {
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
    \relative do'' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 100
  }
}

\markup {
  \vspace #2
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
