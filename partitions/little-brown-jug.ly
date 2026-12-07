\version "2.24.3"

\header {
  title = "Little brown jug"
  instrument = "Harmonica diatonique en La (A)"
  category = "Jazz / blues"
  composer = "Glenn Miller Orchestra (1940)"
  copyrightStatus = "public-domain"
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=tSyA0c_Rs8U"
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
  \tempo 4 = 100
  \clef "treble^8"
  \key la \major
  \partial 4
  mi4 | dod mi mi mi | re fad fad2 | sold8 sold sold sold fad4 sold |
  \break
  la si dod2 | dod,4 mi mi mi | re fad fad2 | sold4 sold fad sold | si la la2 \bar "||"
  \break
  dod,4 mi mi2 | re4 fad fad2 | sold8 sold sold4 fad sold | la si dod2
  \break
  dod,4 mi mi2 | re4 fad fad2 | sold8 sold sold4 fad sold | si la la
  \bar "|."
}
\addlyrics {
  My wife and I live all a -- lone, in a lit -- tle hut we
  call our own. She loves gin and I love rum, and we have such lots of fun.
  Ha -- ha -- ha, you and me, lit -- tle brown jug, don't I love thee.
  Ha -- ha -- ha, you and me, lit -- tle brown jug, don't I love thee.
}

accords = \chordmode {
  \partial 4
  s4
  
  la1
  re1
  mi1:7

  la1
  la1
  re1
  mi1:7
  la1

  la1
  re1
  mi1:7
  la1

  la1
  re1
  mi1:7
  la1
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new Staff { 
      \diatonicAHarmonicaTab \relative do''' {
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
