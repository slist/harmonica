\version "2.24.3"

\header {
  title = "Take Me Home, Country Roads"
  category = "Pop / rock"
  subtitle = ""
  subsubtitle = ""
  date = ""
  composer = \markup \column { "John Denver (1943–1997)" "Bill Danoff (1946–)" "Taffy Nivert (1944–)" }
  lyricsLang = #'(en)
  instrument = "Harmonica diatonique en Do (C)"
  enteredby = "Stéphane List"
  source = "https://musescore.com/user/39593079/scores/15840322"
  copyrightStatus = "copyrighted"
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=1vrEljMfXYo"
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
  \tempo "Nostalgically" 4 = 120
  \clef "treble^8"

  % DIESE
  %\key sol \major % Sol majeur (un dièse : fa♯)
  %\key re \major % Ré majeur (fa♯, do♯)
  %\key la \major % La majeur (trois dièses : fa♯, do♯, sol♯)
  %\key mi \major % Mi majeur (quatre dièses : fa♯, do♯, sol♯, ré♯)
  %\key si \major % Si majeur (cinq dièses : fa♯, do♯, sol♯, ré♯, la♯)
  %\key fad \major % Fa♯ majeur (six dièses : fa♯, do♯, sol♯, ré♯, la♯, mi♯)
  %\key dod \major % Do♯ majeur (sept dièses : fa♯, do♯, sol♯, ré♯, la♯, mi♯, si♯)

  % BÉMOLS
  \key do  \major  % 0 - aucune altération
  %\key fa  \major  % 1b - sib
  %\key sib \major  % 2b - sib, mib
  %\key mib \major  % 3b - sib, mib, lab
  %\key lab \major  % 4b - sib, mib, lab, reb
  %\key reb \major  % 5b - sib, mib, lab, reb, solb
  %\key solb \major % 6b - sib, mib, lab, reb, solb, dob
  %\key dob \major  % 7b - sib, mib, lab, reb, solb, dob, fab


%\transpose sol do'' {

  r2 sol4 sol | la4. sol8~ sol2 | r2 la4 sol8 la~ | la do4.~ do2 |
  \break
  r2 ré8 ré4. | mi4. ré8~ ré2 | la4 la la sol | la8 ( do4 ) do8~ do2~ |
  \break
  do1 | r2 sol4 sol | la4. sol8~ sol2 | la4 do do mi | mi1 |
  \break
  ré4 ré ré ré | mi4. ré8~ ré2 | la4 do do ré8 do~ | do2 do4 ré |
  \break
  % après ça part en cacahuète....
  mi2. mi8 do16 ré16~ ré2. mi8 ré16 do16~ do2.  mi8 sol16 la~ la2.
  \break
  la8 la16 sol16~ sol mi8.~ mi2  r4  mi8 ré16 do~ do do ( ré2 )
  \break
  r8 mi8 ré16 do~ do2. do8 ré16 do16~ do2
  \break
  %do8 do do si do ré mi r4 mi r4 mi r4 mi r4   mi r4 do
  \break
  %do fa fa fa fa fa mi ré do ré mi mi ré
  \break
  %ré mi mi r4 mi mi ré ré ré ré do r4 do 
  \break
  %do do r4 do r4 do do do
  \break
  %ré mi ré ré mi fa
  
  


%}

  \bar "|."
}
\addlyrics {
  Al -- most heav -- en, West Vir -- gin -- ia,
  Blue Ridge Moun -- tains, Shen -- an -- do -- ah Riv -- er.
  Life is old there, old -- er than the trees,
  young -- er than the moun -- tains, blow -- in' like a breeze Coun -- try
  Roads Take me home, to the place, I be -- long West Vir --
  gin -- ia Moun -- tain ma -- ma take me home, Coun -- try roads
  
  All my me -- mo -- ries ga -- ther 'round her Mi -- "ner's" la -- dy,
  stran -- ger to blue wa -- ter Dark and du -- sty, pain -- ted on the sky
  Mi -- sty taste of moo -- shine, tear -- drop in my eye Coun -- try
  roads, take me home To the place, I be -- long
  West Vir -- gin -- ia, Moun -- tain ma -- ma take me home,
  Coun -- try roads I hear her voice in the mor --
  nin' hour she calls me ra -- di -- o re -- minds me of my home far a -- way And
  dri -- vin' down the road, I get a fee -- lin' that I should -- 've been home
  ye -- ster -- day, ye -- ster -- dayCoun -- try roads, take me home To the place, 
  I be -- long West Vir -- gin -- ia, moun -- tain ma -- ma
  Take me home, coun -- try roads
  Take me home, coun -- try roads 
  Take me home, coun -- try roads
}

accords = \chordmode {
  do1 q la:m q
  sol q fa do
  q q q la:m q
  sol q fa do
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new ChordNames \with {
      chordChanges = ##t
    } {
      \accords
    }
    \new Staff { 
      \diatonicHarmonicaTab \relative do''' {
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
    \new ChordNames \with {
      chordChanges = ##t
    } {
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
    \new ChordNames \with {
      chordChanges = ##t
    } {
      \accords
    }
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
  <<
    % Noms des accords sur la partition
    \new ChordNames \with { \remove "Staff_performer" } {
      \accords
    }

    % Mélodie
    \new Staff {
      \set Staff.midiInstrument = #"harmonica"
      \unfoldRepeats \relative do'' {
        \melodie
      }
    }

    % Accords joués au piano
    \new Staff {
      \set Staff.midiInstrument = #"acoustic grand"
      \set Staff.midiMinimumVolume = #0.2
      \set Staff.midiMaximumVolume = #0.35
      \unfoldRepeats \accords
    }
  >>

  \midi {
    \tempo 4 = 120
  }
}

accompagnementMidiScore =
\score {
  <<
    % Noms des accords sur la partition
    \new ChordNames \with { \remove "Staff_performer" } {
      \accords
    }

    % Mélodie
    \new Staff {
      \set Staff.midiInstrument = #"harmonica"
      \set Staff.midiMinimumVolume = #0.5
      \set Staff.midiMaximumVolume = #0.5
      \relative do'' {
        \melodie
      }
    }

    % Accords joués au piano
    \new Staff {
      \set Staff.midiInstrument = #"acoustic grand"
      \accords
    }
  >>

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

%\accompagnementMidiScore

\markup { \bold "Harmonica diatonique" }
\diatoniqueScore
\markup { \bold "Harmonica chromatique" }
\chromatiqueScore
\markup { \bold "Partition (sans tablature)" }
\partitionScore
\midiScore
