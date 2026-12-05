\version "2.24.3"

\header {
  title = "Adieu, ville de Saint-Fleury"
  category = "Chanson traditionnelle"
  %subtitle = "Pyrénées"
  %subsubtitle = ""
  date = ""
  composer = "Traditionnel"
  %poet = "Traditionnel"
  lyricsLang = #'(fr)
  instrument = "Harmonica diatonique en Fa (F)"
  enteredby = "Stéphane List"
  source = "https://www.chants-populaires-francais.com/Regroups/conscrits/princip.html"
  copyrightStatus = "public domain"
  composerNationality = "fr"
  youtube = ""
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
  %\tempo 4 = 70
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
  %\key do  \major  % 0 - aucune altération
  \key fa  \major  % 1b - sib
  %\key sib \major  % 2b - sib, mib
  %\key mib \major  % 3b - sib, mib, lab
  %\key lab \major  % 4b - sib, mib, lab, reb
  %\key reb \major  % 5b - sib, mib, lab, reb, solb
  %\key solb \major % 6b - sib, mib, lab, reb, solb, dob
  %\key dob \major  % 7b - sib, mib, lab, reb, solb, dob, fab

  r2 r8 do8 fa4~ | fa4. sol8 la4 sol8 fa~ | fa la do2 r8 do | ré4. mi8 mi ré do4 | do8 la~ la fa sol4. la8 |
  \break
  r8 do,8 fa2~ fa8 sol8 | la4 sol8 fa~ fa la do4~ | do4. do8 ré4. mi8~ mi ré do4 do8 la~ la fa | sol4. la4 r8 la4~ |
  \break
  la8 sib~ sib do ré4 do8 sib~ | sib la sol2 r8 do8~ | do4. ré8~ ré do la4 | fa8 sib~ sib la sol4. fa8~ | fa2 r8 la8~ la4 |
  \break
  sib do8 ré~ ré do sib4 | la8 sol~ sol2 do8 do~ | do4 ré ré8 la~ la fa | sib4 la8 sol~ sol4 fa |
  \bar "|."
}
\addlyrics {
  A -- dieu vil -- le de Saint -- Fleu -- ry
  A -- dieu "l'es" "-" "-" poir de ma jeu -- nes -- se.
  A -- dieu vil -- le de Saint -- Fleu -- ry
  A -- dieu "l'es" "-" poir de ma jeu -- nes -- se.
  Puis -- que de -- main il faut par -- tir, disons a -- "-" dieu à nos maï -- tres -- ses.
  Puis -- que de -- main il faut par -- tir, di -- sons a -- "-" dieu à nos maï -- tres -- ses.
}

accords = \chordmode {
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
      \diatonicFHarmonicaTab \relative do'' {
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
      \unfoldRepeats \relative do''' {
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
    \tempo 4 = 70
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
    %\tempo 4 = 100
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
%\accompagnementMidiScore
