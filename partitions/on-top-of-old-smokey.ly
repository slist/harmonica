\version "2.24.3"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

\header {
  title = "On top of Old Smokey"
  category = "Folk / traditionnel"
  composer = "Traditional"
  
    instrument = \markup { 
    \override #'(font-encoding . latin1) 
    #(if compile-diatonique "Harmonica en D" "")
  }
  
  lyricsLang = #'(en)
  copyrightStatus = "public-domain" % Mélodie traditionnelle
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=P51eCjKN2Kw"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

\language "français"

\layout {
  \context {
    \Lyrics
    \override LyricText.font-size = #-1
    \override LyricHyphen.minimum-distance = #0.5
    \override LyricSpace.minimum-distance = #0.6
  }
}

\paper {
  markup-system-spacing.basic-distance = #20 % Espace entre titre et première portée
  system-system-spacing.basic-distance = #20 % Espace entre les portées
}

melodie = {
  \key re \major % Tonalité de Ré majeur (fa♯, do♯)
  \time 3/4
  \clef "treble^8"
  \partial 4
  re4 | re fad la | re2. | si | r4 r4 sol | sol la si
  \break
  la2.~ | la | r4 r re, | re fad la | la2.
  \break
  mi | r4 r fad | sol fad mi | re2.~ | re2
  \bar "|."
}
\addlyrics {
  On top of old Smo -- key, all cov -- ered with
  snow; I lost my true lov -- er a -- court -- ing too slow.
}


accords = \chordmode {
  s4 re2. sol s s s
  re s s s la:7
  s s s re
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new Staff { 
      \diatonicDHarmonicaTab \relative do'' {
      %\diatonicHarmonicaTab \relative do'' {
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
    \tempo 4 = 108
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
