\version "2.24.3"

\header {
  title = "Jimmy"
  instrument = "Harmonica diatonique en Ré bémol (Db)"
  category = "Pop / rock"
  %subtitle = ""
  %subsubtitle = ""
  date = "2007"  
  composer = "Moriarty"
  poet = "Adam Roberts, Arthur B. Gillette"
  enteredby = "Stéphane List"
  source = "https://musescore.com/user/21724291/scores/8819037"
  % ou moins bien: https://musescore.com/user/27899818/scores/25045141"
  lyricsLang = #'(en)
  copyrightStatus = "copyrighted"
  composerNationality = "us"
  youtube = "https://www.youtube.com/watch?v=lnbl94GZ6TM"
}

\include "../include/harmonica.ly"
\include "../include/style.ly"

\paper {
  bookTitleMarkup = \markup \column {
    \fill-line { \fontsize #4 \bold \fromproperty #'header:title }
    \fill-line { \fontsize #1 \fromproperty #'header:subtitle }
    \fill-line { \fromproperty #'header:subsubtitle }
    \fill-line { \fontsize #1 \bold \fromproperty #'header:instrument }
    \fill-line { \fromproperty #'header:poet }
    \fill-line { \fromproperty #'header:composer }
    \fill-line { \fromproperty #'header:arranger }
    \vspace #0.5
  }
}

\language "français"

% Options de compilation personnalisées
#(define compile-diatonique (ly:get-option 'compile-diatonique))
#(define compile-chromatique (ly:get-option 'compile-chromatique))
#(define compile-midi (ly:get-option 'compile-midi))
#(define compile-partition (ly:get-option 'compile-partition))

melodie = {
  \time 4/4
  \tempo 4 = 120
  \clef "treble^8"
  %\clef "treble_8"

  %\key sol \major % Sol majeur (un dièse : fa♯)
  % \key re \major % Ré majeur (fa♯, do♯)
  %\key sib \major  % Si♭ (Si♭, Mi♭)

  % BÉMOLS
  %\key do  \major  % 0 - aucune altération
  %\key fa  \major  % 1b - sib
  %\key sib \major  % 2b - sib, mib
  %\key mib \major  % 3b - sib, mib, lab
  %\key lab \major  % 4b - sib, mib, lab, reb
  \key reb \major  % 5b - sib, mib, lab, reb, solb
  %\key solb \major % 6b - sib, mib, lab, reb, solb, dob
  %\key dob \major  % 7b - sib, mib, lab, reb, solb, dob, fab

  sib2 lab8 sib4 fa8~ | fa1 | mib16 réb mib2~ mib8. mib16 réb mib | réb1 | lab' | réb | fa |

  \break

  mib,8 fa ( fa reb reb4 )  fa8. reb16 

  \bar "|."
}
\addlyrics {
  \repeat unfold 14 { \skip 1 }
  Jim -- my, won't you 
  please come home?
  Where the grass is green and the buffaloes roam
  Come see Jimmy, your uncle Jim
  And your auntie Jim and your cousin Jim
  Come home Jimmy 'cause you need a bath
  And your grandpa Jimmy is still gone daft
  Now there's Buffalo Jim and Buffalo Jim
  There's Jim Buffalo now da-didn't you know?
  Jim, Jimmy, Jimmy it's your last cigarette
  And there's buffalo piss, it's all kind of wet
  Jambo Jimmy you'd better hold your nose
  All roads lead to roam with the buffaloes
  And the buffaloes used to say, "Be proud of your name"
  The buffaloes used to say, "Be what you are"
  The buffaloes used to say, "Roam where you roam"
  The buffaloes used to say, "Do what you do"
  Hey, you've gotta have a wash but you can't clean your name
  You're now called Jimmy, you'll be Jimmy just the same
  The keys are in the bag in the chest by the door
  One of Jimmy's friends has taken the floor
  Jimmy, won't you please come home?
  Where the grass is green and the buffaloes roam
  Dear old Jimmy, you've forgotten you're young
  But you can't ignore the buffalo song
  And the buffaloes used to say, "Be proud of your name"
  The buffaloes used to say, "Be what you are"
  The buffaloes used to say, "Roam where you roam"
  The buffaloes used to say, "Do what you do"
  If you remember you're unknown
  The buffalo land will be your home
  If you remember you're unknown
  Buffalo land will be your home
  If you remember you're unknown
  Buffalo land will be your home
  If you remember you're unknown
  Buffalo land will be your home
}

accords = \chordmode {
  sib1:m réb lab solb s s s sib:m
  % r2. Ca écrit "N.C.". s = skip, r = rest, q : continue
  %s2. re sol re s
  %re sol mi:m la:7
  %mi:m sol re s
  %sol mi:m la s
  %re mi:m7 re:5/fad sol
  %re si:m mi:m la:7
  %sol la si:m re:7
  %sol la:7 re re
}

% ============================
% SCORE DIATONIQUE
% ============================

diatoniqueScore = 
\score {
  <<
    \new ChordNames {
      \accords
    }
    \new Staff { 
      \diatonicDbHarmonicaTab \relative do''' {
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
  <<
    % Noms des accords sur la partition
    \new ChordNames {
      \accords
    }

    % Mélodie
    \new Staff {
      \set Staff.midiInstrument = #"harmonica"
      \relative do''' {
        \melodie
      }
    }

    % Accords joués au piano
    \new Staff {
      \set Staff.midiInstrument = #"acoustic grand"
      \set Staff.midiMinimumVolume = #0.2
      \set Staff.midiMaximumVolume = #0.35
      \accords
    }
  >>

  \midi {
    \tempo 4 = 80
  }
}

accompagnementMidiScore =
\score {
  <<
    % Noms des accords sur la partition
    \new ChordNames {
      \accords
    }

    % Mélodie
    \new Staff {
      \set Staff.midiInstrument = #"harmonica"
      \set Staff.midiMinimumVolume = #0.5
      \set Staff.midiMaximumVolume = #0.5
      \relative do''' {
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

%\accompagnementMidiScore

\markup { \bold "Harmonica diatonique" }
\diatoniqueScore
\markup { \bold "Harmonica chromatique" }
\chromatiqueScore
\markup { \bold "Partition (sans tablature)" }
\partitionScore
\midiScore
