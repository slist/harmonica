\version "2.24.3"

\header {
  title = "Le Lion est mort ce soir"
  category = "Pop / rock"
  subtitle = ""
  subsubtitle = ""
  date = ""
  composer = "Solomon Linda (1909–1962)"
  poet = "Henri Salvador (1917–2008)"
  lyricsLang = #'(fr)
  instrument = "Harmonica diatonique en Do (C)"
  enteredby = "Stéphane List"
  source = "https://musescore.com/user/34337783/scores/6680148"
  copyrightStatus = "copyrighted"
  composerNationality = "za"
  youtube = ""
}

% Crédits historiques complets
% Solomon Linda	1909–1962	Compositeur de Mbube (1939)
% Hugo Peretti	1916–1986	Adaptation musicale
% Luigi Creatore	1921–2015	Adaptation musicale
% George David Weiss	1921–2010	Paroles et musique de la version américaine
% Henri Salvador	1917–2008	Adaptation française (1962)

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
  \tempo "Moderately" 4 = 120
  %\clef "treble^8"
 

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

  do4 ré8 mi~ mi ré~ ré mi | fa4 mi8 ré~ ré do~ do ré | mi4 ré8 do~ do4 mi8 ré~ | ré1 |
  %\break
  sol4 mi8 ré~ ré mi~ mi sol | fa4 mi8 ré~ ré do~ do ré | mi4 ré8 do~ do4 mi8 ré~ | ré1 |
  %\break
  \repeat volta 2 {
    sol1~ | sol4 fa8 sol fa4 mi8 mi~ | mi sol,4 sol sol8 sol4 | r4 r4 r2 |
  }
  %\break
  do4 ré8 mi~ mi ré~ ré mi | fa4 mi8 ré~ ré do~ do ré | mi4 ré8 do~ do4 mi8 ré~ | ré1 | sol4 mi8 ré~ ré mi~ mi sol |
  %\break
  fa4 mi8 ré~ ré do~ do ré | mi4 ré8 do~ do4 mi8 ré~ | ré1
  \bar "|."
}
\addlyrics {
  Dans la jeu -- gle pai -- si -- ble jeu -- gle le lion est mort ce soir
  Et les hom -- mes  tran -- quilles "s'en" -- dor -- ment le lion est mort ce soir
  Wee ee -- ee "" "" -- ee -- o weem ba weh
  "L'in" -- domp -- ta -- ble, le re -- dou -- ta -- ble le lion est mort ce soir Viens ma bel -- le Viens
  ma ga -- zel -- le le lion est mort ce soir
}

accords = \chordmode {
  do1 fa do sol
  do fa do sol
  \repeat volta 2 {
    do fa do sol
  }
  do fa do sol do
  fa do sol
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
