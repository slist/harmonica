\version "2.24.3"

\header {
  title = "Amazing Grace (Suzuki)"
  category = "Noël / chant religieux"
%  meter = "Hymn"
  arranger = "Pour Suzuki 5 trous"
  composer = "John Newton (1725-1807)"
  lyricsLang = #'(en)
  copyrightStatus = "public-domain"
  composerNationality = "gb"
  youtube = "https://www.youtube.com/watch?v=Oav8CkGpcwA"
}

%Source: http://harmonicacomte.blogspot.com/2012/10/amazing-grace.html

\include "../include/harmonica.ly"
\include "../include/style.ly"

\language "français"

% Options de compilation personnalisées

#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

melodie = {
  \time 3/4
  \key sol \major % fa♯

  \partial 4 % anacrouse
  re8 sol | sol2 \tuplet 3/2 { si8 la sol } | si2 la4 sol2 mi4 | re2 re8 sol8
  \break
  sol2 \tuplet 3/2 { si8 la sol } | si2 la8 si | re2.~ | re2 si4
  \break
  re2 \tuplet 3/2 { si8 la sol } | si2 la4 | sol2 mi4 | re2 re8 sol |
  \break
  sol2 \tuplet 3/2 { si8 la sol } | si2 la4 | sol2.~ | sol4 r2 |

 % r2
 % d4 | g2 b4 | b2 a4 | g2 e4 | d2 d4 |
 % \break
 % g2 b4 | b2 a4-. | d2. | r2 b4 | d2 b4 | b2 a4 |
 % % Un point en dessous (ou au-dessus) d'une note dans une partition indique une staccato.
  % Le staccato est une indication d'articulation qui signifie que la note doit être jouée de manière courte et détachée. Cela contraste avec les notes jouées de manière légato, qui sont liées entre elles.
  % En général :
  % Sur un instrument à vent (comme l'harmonica chromatique), cela signifie souffler ou aspirer la note de manière brève et nette.
  % Si tu travailles une partition pour l'harmonica, tu peux expérimenter en soufflant ou en aspirant plus court pour obtenir cet effet !
  
%  \break
%  g2 e4 | d2 d4 | g2 b4 | b2 a4 | g2 
%  \bar "|."
%  \break
  
  % Version améloirée par mon professeur
  % Utilisation de triolets: 3 croches qui tiennent dans un temps !
  
%  \bar "|."
%  %r2
%  d8 g8 | g2 \tuplet 3/2 { b8 a g } | b2 b8 a | g2 e4 | d2 d8 g |
%  \break
%  g2 \tuplet 3/2 { b8 a g } | b2 a8 d | d2. | r2 b8 d | d2 \tuplet 3/2 { b8 a g } | b2 b8 a |
%  \break
%  g2 e4 | d2 d8 g | g2 \tuplet 3/2 { b8 a g } | b2 a4 | g2 
  \bar "|."
}
\addlyrics {
%  A -- maz -- ing grace how sweet the sounds, that
%  saved a wretch like me. I once was lost, but
%  now am found; was blind but now I see.
}



% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new Staff {
      \diatonicSuzukiFiveHarmonicaTab \relative do' {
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
      \chromaticHarmonicaTab \relative do' {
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
      \relative do' {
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
    \chromaticHarmonicaTab \relative do' {
      \melodie
    }
  }
  \midi {
    \tempo 4 = 90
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
