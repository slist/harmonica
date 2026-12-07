\version "2.24.3"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

\header {
  title = "Santiano"
  category = "Chanson française"
  subtitle = "Chant de marins d'origine anglaise"
  composer = "Hugues Aufray (1929-)"
  %arranger = ""

  %lyricsLang = #'(fr)
  copyrightStatus = "copyrighted"
  %copyrightStatus = "public-domain"

  %composerNationality = "FR"
  %instrument = "Harmonica"
  youtube = "https://www.youtube.com/watch?v=x8zM9q5zb3k"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

\language "français"

melodie = {
  %\key re \major % Tonalité de Ré majeur (fa♯, do♯)
  %\key fa \major % Tonalité de Fa majeur (sib♯)
  %\key sol \major % Tonalité de Sol majeur (fa♯)
  \time 2/2
  %\tempo "Andantino rubato" 4 = 80
  \tempo 4 = 240
  %\clef "treble^8"
  %\dynamicUp % forcer toutes les dynamiques au-dessus
  
  r2 mi2 |
  
  \repeat volta 2 {
  la,2 la4 si | do2 do4 re | mi2 mi |
  \break
  re2 sol4 sol | mi1~ | mi2 la,4 do | re1\fermata | re2 re |
  \break
  re2 si4 do | re2 si2 | sol la4 si | do2 do |
  \break
  si2 sol | la la |
  }
  \alternative {
  %option 1
  { la2 mi' | }
  % option 2
  { la,1 | }
  
  }
  
  \bar "|."
}
\addlyrics {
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
      %\set Staff.instrumentName = "Harmonica en C"
      \diatonicHarmonicaTab \relative do''' {
        \melodie
      }
    }
  >>
  \layout {
    %indent = 2.5\cm
  }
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
    \unfoldRepeats \relative do'' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 240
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
