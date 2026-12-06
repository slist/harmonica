\version "2.24.3"

\header {
  title = "Auld Lang Syne - Ce n'est qu'un \"Au Revoir\""
  category = "Folk / traditionnel"
  composer = "Traditional (mélodie écossaise)"
  poet = "Robert Burns (1759-1796)"
  copyrightStatus = "public-domain"
  composerNationality = "gb"
  youtube = "https://www.youtube.com/watch?v=nIR2GR254S8"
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
  \tempo 4 = 50
  
  do8 fa8. fa16 fa8 la8 sol8. fa16 sol8
  \break
  la16 sol fa8. fa16 la8 do re4.
  \break
  re8 do8. la16 la8 fa8 sol8. fa16 sol8
  \break
  la16 sol fa8. re16 re8 do8 fa4.
  \break
  re'8 do8. la16 la8 fa8 sol8. fa16 sol8
  \break
  re'8 do8. la16 la8 do8 re4.
  \break
  re8 do8. la16 la8 fa8 sol8. fa16 sol8
  \break
  la16 sol fa8. re16 re8 do8 fa4.
  \bar "|."
}
\addlyrics {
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
    \tempo 4 = 50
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
