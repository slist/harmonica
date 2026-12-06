\version "2.24.3"

\header {
  title = "I'm on my way"
  instrument = "Harmonica diatonique en Fa (F)"
  category = "Folk / traditionnel"
  composer = "Traditional"
  lyricsLang = #'(en)
  copyrightStatus = "public-domain"
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=P_5JT6rVGyY"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

\language "français"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

%\layout {
%  \context {
%    \Lyrics
%    \override LyricText.font-size = #-1
%    \override LyricHyphen.minimum-distance = #0.5
%    \override LyricSpace.minimum-distance = #0.6
%  }
%}

\paper {
  markup-system-spacing.basic-distance = #20 % Espace entre titre et première portée
  system-system-spacing.basic-distance = #20 % Espace entre les portées
}

melodie = {
  \time 4/4
  \clef "treble^8"
  \key fa \major
  \partial 4*3
  do4 re mi | fa1 | r4 sol8 sol sol4 fa | mi1 | r4 do4 mi sol | sol1 |
  r4 do8 do do4 sib | la4 ( fa2.) | r4 fa4 la do | do1 | r4 re8 re re4 do |
  sib1 | r4 do4 do sib | la2. la4 | sol4 do, mi sol | fa1~ | fa4
  \bar "|."
}
\addlyrics {
  I'm on my way and I won't turn back.
  I'm on my way and I won't turn back.
  I'm on my way and I won't turn back.
  I'm on my way great God I'm on my way.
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
      \diatonicFHarmonicaTab \relative do''' {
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
      \relative do''' {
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
    \tempo 4 = 140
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
