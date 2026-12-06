\version "2.24.3"

\header {
  title = "Go, tell it on the mountain"
  instrument = "Harmonica diatonique en Sol (G)"
  category = "Noël / chant religieux"
  composer = ""
  date = ""
  copyrightStatus = "public-domain"
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=Lq5aEwtvdRI"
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
  \clef "treble^8"

  \tempo 4 = 120
  %\tempo "Moderately" % 4=100
  %\tempo "Moderately" 4=100
  
  % EN
  %\key g \major % Sol majeur (un dièse : fa♯)
  %\key es \major % Mi♭ majeur contient 3 bémols : Si♭ (B♭), Mi♭ (E♭), et La♭ (A♭).
  
  % FR
  \key sol \major % fa♯
  %\key re \major % fa♯, do♯
  %\key la \major % fa♯, do♯, sol♯
  %\key mi \major % fa♯, do♯, sol♯, ré♯
  
  %\key fa \major  % Si♭
  %\key sib \major % Si♭, Mi♭
  
  si2 si8. la16 sol8. mi16 | re2 sol | la8 la4 sol8 la4 sol8 (la) | si4 sol mi8 (re4.) |
  \break
  si'2 si8. la16 sol8. mi16 | re2 sol4 do | si8 si4. la4 la | sol2. 
  \break
  re4 | la'2 sol4 la4 | si8 sol4. r4 re4 |la'4. la8 sol4 la4 | si (re) r4 
  \break
  re,4 | la'4. la8 sol4 la4 | si8 sol4. r4 do4 | si4. sol8 la4. fad8 | sol1

  \bar "|."
}
%%{
\addlyrics {
  Go, tell it on the moun -- tain o -- ver the hills and..... ev' -- ry -- where.....
  Go, tell it on the moun -- tain that Je -- sus Christ is born.
  When I was a see -- ker I sought both night and day......
  I asked the Lord to help me and He showed me the way.
}


% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new Staff { 
      \diatonicGHarmonicaTab \relative do'''' {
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
      \chromaticHarmonicaTab \relative do''' {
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
    \relative do''' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 120
  }
}

% ============================
% COMPILATION SÉPARÉE
% ============================

% Pour générer la version diatonique :
% lilypond -dcompile-diatonique <fichier.ly>

% Pour générer la version chromatique :
% lilypond -dcompile-chromatique <fichier.ly>

% Pour générer le fichier midi :
% lilypond --formats=midi -dcompile-midi <fichier.ly>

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
