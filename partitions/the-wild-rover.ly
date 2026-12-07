\version "2.24.3"

\header {
  title = "The wild rover"
  instrument = "Harmonica diatonique en Fa (F)"
  category = "Musique irlandaise"
  composer = "The Dubliners"
  date = "1964"
  lyricsLang = #'(en)
  copyrightStatus = "copyrighted"
  composerNationality = "ie"
  youtube = "https://www.youtube.com/watch?v=9iRRvjjHDkw"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

melodie = {
  \time 3/4
  \key f \major
  \clef "treble^8"

  \partial 4
  f4 | f g f | d c a' | a g a | bes2. | r2 c8 c |
  c4 a c | bes g e | c a' g | f2 r8 f8 | f4 g f |
  d c a' | a g a | bes2. | r2 c8 c | c4 a c | bes g e | c a' g | f e f |
  g2. | g2. e4 c2~ | c2. |
  r4 a'4 a | a g a | bes2. | r4 a bes | c2. |
  r4 a4 f | e d2 | r2 d4 | c a'2~ | a g4 f2.~ | f2 
  
  \bar "|."
}
\addlyrics {
  I've been a wild ro -- ver for ma -- ny's the year, and I
  spent all my mon -- ey on whis -- key and beer. And now I'm re --
  turn -- ing with gold in great store, and I ne -- ver will play the wild ro -- ver no more.
  And it's no, nay, ne -- ver!
  No, nay, ne -- ver, no more, will I play the wild ro -- ver. No ne -- ver no more!
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new Staff { 
      \diatonicFHarmonicaTab \relative c''' {
        \melodie
      }
    }
  >>
  \layout { }
}

accords = \chordmode {
}

% ============================
% SCORE CHROMATIQUE
% ============================

chromatiqueScore = 
\score {
  <<
    \new Staff { 
      \chromaticHarmonicaTab \relative c' {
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
      \relative c' {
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
    \relative c' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 120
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
