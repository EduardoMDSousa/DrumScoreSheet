\version "2.18.2"
\paper {
  #(set-paper-size "a4")
  page-count = #2
  ragged-last-bottom = ##f
}
\header {
  title = "Hotel California"
  tagline = #(string-append "Score created using DrumBurp 1.1.2, engraved with Lilypond " (lilypond-version))
  composer = "Eagles"
  arranger = "Ed3DTech"
}
\layout {
  #(layout-set-staff-size 20)
}

#(define (rest-score r)
  (let ((score 0)
    (yoff (ly:grob-property-data r 'Y-offset))
    (sp (ly:grob-property-data r 'staff-position)))
    (if (number? yoff)
    (set! score (+ score 2))
    (if (eq? yoff 'calculation-in-progress)
        (set! score (- score 3))))
    (and (number? sp)
     (<= 0 2 sp)
     (set! score (+ score 2))
     (set! score (- score (abs (- 1 sp)))))
    score))

#(define (merge-rests-on-positioning grob)
  (let* ((can-merge #f)
     (elts (ly:grob-object grob 'elements))
     (num-elts (and (ly:grob-array? elts)
            (ly:grob-array-length elts)))
     (two-voice? (= num-elts 2)))
    (if two-voice?
    (let* ((v1-grob (ly:grob-array-ref elts 0))
           (v2-grob (ly:grob-array-ref elts 1))
           (v1-rest (ly:grob-object v1-grob 'rest))
           (v2-rest (ly:grob-object v2-grob 'rest)))
      (and
       (ly:grob? v1-rest)
       (ly:grob? v2-rest)
       (let* ((v1-duration-log (ly:grob-property v1-rest 'duration-log))
          (v2-duration-log (ly:grob-property v2-rest 'duration-log))
          (v1-dot (ly:grob-object v1-rest 'dot))
          (v2-dot (ly:grob-object v2-rest 'dot))
          (v1-dot-count (and (ly:grob? v1-dot)
                     (ly:grob-property v1-dot 'dot-count -1)))
          (v2-dot-count (and (ly:grob? v2-dot)
                     (ly:grob-property v2-dot 'dot-count -1))))
         (set! can-merge
           (and
            (number? v1-duration-log)
            (number? v2-duration-log)
            (= v1-duration-log v2-duration-log)
            (eq? v1-dot-count v2-dot-count)))
         (if can-merge
         ;; keep the rest that looks best:
         (let* ((keep-v1? (>= (rest-score v1-rest)
                      (rest-score v2-rest)))
            (rest-to-keep (if keep-v1? v1-rest v2-rest))
            (dot-to-kill (if keep-v1? v2-dot v1-dot)))
           ;; uncomment if you're curious of which rest was chosen:
           ;;(ly:grob-set-property! v1-rest 'color green)
           ;;(ly:grob-set-property! v2-rest 'color blue)
           (ly:grob-suicide! (if keep-v1? v2-rest v1-rest))
           (if (ly:grob? dot-to-kill)
               (ly:grob-suicide! dot-to-kill))
           (ly:grob-set-property! rest-to-keep 'direction 0)
           (ly:rest::y-offset-callback rest-to-keep)))))))
    (if can-merge
    #t
    (ly:rest-collision::calc-positioning-done grob))))

    makePercent =
    #(define-music-function (parser location note) (ly:music?)
       "Make a percent repeat the same length as NOTE."
       (make-music 'PercentEvent
                   'length (ly:music-length note)))

    swing_eight = \mark \markup {
      \line \general-align #Y #DOWN { \score {
      \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        b'8[ b8]
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
        \Staff \remove "Clef_engraver"
        \remove "Time_signature_engraver" }
      }} " ="
      \score { \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        \times 2/3 { b'8[ r b8] }
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
          \Staff
          \remove "Clef_engraver"
          \remove "Time_signature_engraver" }
        }}
      \fontsize #-2
      \italic { "  swing" }
      }
    }

    swing_sixteen = \mark \markup {
      \line \general-align #Y #DOWN { \score {
      \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        b'16[ b16]
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
        \Staff \remove "Clef_engraver"
        \remove "Time_signature_engraver" }
      }} " ="
      \score { \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        \times 2/3 { b'16[ r b16] }
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
          \Staff
          \remove "Clef_engraver"
          \remove "Time_signature_engraver" }
        }}
      \fontsize #-2
      \italic { "  swing" }
      }
    }

    swing_thirtytwo = \mark \markup {
      \line \general-align #Y #DOWN { \score {
      \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        b'32[ b32]
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
        \Staff \remove "Clef_engraver"
        \remove "Time_signature_engraver" }
      }} " ="
      \score { \new Staff \with {
        fontSize = #-2
        \override StaffSymbol #'line-count = #0
        \override VerticalAxisGroup #'Y-extent = #'(0 . 0)
      }
      \relative {
        \stemUp
        \override Score.SpacingSpanner
          #'common-shortest-duration = #(ly:make-moment 3 16)
        \override Beam #'positions = #'(2.5 . 2.5)
        \times 2/3 { b'32[ r b32] }
      }
      \layout {
        ragged-right= ##t
        indent = 0
        \context {
          \Staff
          \remove "Clef_engraver"
          \remove "Time_signature_engraver" }
        }}
      \fontsize #-2
      \italic { "  swing" }
      }
    }
drumPitchNames = #'(   (highhatfoot . highhatfoot)
   (highhatfoota . highhatfoota)
   (bassdrum . bassdrum)
   (bassdruma . bassdruma)
   (bassdrumb . bassdrumb)
   (bassdrumc . bassdrumc)
   (snaredrum . snaredrum)
   (snaredruma . snaredruma)
   (snaredrumb . snaredrumb)
   (snaredrumc . snaredrumc)
   (snaredrumd . snaredrumd)
   (snaredrume . snaredrume)
   (snaredrumf . snaredrumf)
   (snaredrumg . snaredrumg)
   (snaredrumh . snaredrumh)
   (floortom . floortom)
   (floortoma . floortoma)
   (floortomb . floortomb)
   (floortomc . floortomc)
   (tom . tom)
   (toma . toma)
   (tomb . tomb)
   (tomc . tomc)
   (tomd . tomd)
   (tome . tome)
   (tomf . tomf)
   (tomg . tomg)
   (hihat . hihat)
   (hihata . hihata)
   (hihatb . hihatb)
   (hihatc . hihatc)
   (ridecymbal . ridecymbal)
   (ridecymbala . ridecymbala)
   (ridecymbalb . ridecymbalb)
   (ridecymbalc . ridecymbalc)
   (crashcymbal . crashcymbal)
   (crashcymbala . crashcymbala)
   (crashcymbalb . crashcymbalb)
   (crashcymbalc . crashcymbalc)
   (crashcymbald . crashcymbald)
   (crashcymbale . crashcymbale)
   (hf . highhatfoot)
   (hfa . highhatfoota)
   (b . bassdrum)
   (ba . bassdruma)
   (bb . bassdrumb)
   (bc . bassdrumc)
   (sd . snaredrum)
   (sda . snaredruma)
   (sdb . snaredrumb)
   (sdc . snaredrumc)
   (sdd . snaredrumd)
   (sde . snaredrume)
   (sdf . snaredrumf)
   (sdg . snaredrumg)
   (sdh . snaredrumh)
   (f . floortom)
   (fa . floortoma)
   (fb . floortomb)
   (fc . floortomc)
   (t . tom)
   (ta . toma)
   (tb . tomb)
   (tc . tomc)
   (td . tomd)
   (te . tome)
   (tf . tomf)
   (tg . tomg)
   (hh . hihat)
   (hha . hihata)
   (hhb . hihatb)
   (hhc . hihatc)
   (rd . ridecymbal)
   (rda . ridecymbala)
   (rdb . ridecymbalb)
   (rdc . ridecymbalc)
   (c . crashcymbal)
   (ca . crashcymbala)
   (cb . crashcymbalb)
   (cc . crashcymbalc)
   (cd . crashcymbald)
   (ce . crashcymbale)
)

#(define dbdrums '(
   (highhatfoot cross #f -5)
   (highhatfoota cross #f -5)
   (bassdrum () #f -4)
   (bassdruma () #f -4)
   (bassdrumb () #f -3)
   (bassdrumc () #f -3)
   (snaredrum () #f 1)
   (snaredruma () #f 1)
   (snaredrumb cross #f 1)
   (snaredrumc cross #f 1)
   (snaredrumd xcircle #f 1)
   (snaredrume () #f 1)
   (snaredrumf () #f 1)
   (snaredrumg () #f 1)
   (snaredrumh () #f 1)
   (floortom () #f -2)
   (floortoma () #f -2)
   (floortomb () #f -1)
   (floortomc () #f -1)
   (tom () #f 2)
   (toma () #f 2)
   (tomb () #f 3)
   (tomc () #f 3)
   (tomd () #f 4)
   (tome () #f 4)
   (tomf () #f 5)
   (tomg () #f 5)
   (hihat cross #f 5)
   (hihata cross #f 5)
   (hihatb cross "open" 5)
   (hihatc cross "open" 5)
   (ridecymbal cross #f 4)
   (ridecymbala cross #f 4)
   (ridecymbalb triangle #f 4)
   (ridecymbalc triangle #f 4)
   (crashcymbal cross #f 7)
   (crashcymbala cross #f 7)
   (crashcymbalb cross #f 6)
   (crashcymbalc cross #f 6)
   (crashcymbald harmonic #f 6)
   (crashcymbale triangle #f 6)
))

\score {
  \new DrumStaff = "main" <<
    \set DrumStaff.drumStyleTable = #(alist->hash-table dbdrums)
    \set Staff.instrumentName = #"Drums"
    \tempo 4 = 80
    \override Score.RehearsalMark #'self-alignment-X = #LEFT
    \override Score.TimeSignature.break-visibility = #end-of-line-invisible
    \drummode {
      \time 4/4
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. b4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 s4 rd4 r4
        }
        \new DrumVoice {
          \voiceTwo
          b4 sd4 s4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 s4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 r4 s4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 s4 r4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          r4 sd4 r4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 r4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 r4
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r2 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 s4 r4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          r4 sd4 r4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 s4 rd4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r4 sd4 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 rd4 r4 s4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 s4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 s4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 r4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 r4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 s4 r4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          s4 sd4 r4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 r4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 rd4 r4 s4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 s4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 r4 s4 s4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 r4 s4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 s4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 s4 r4 cb4
        }
        \new DrumVoice {
          \voiceTwo
          s4 sd4 r4 s4
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          cb4 cb4 r4 rd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 s4 r4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          r4 sd4 r4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 r4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 r4
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r2 rd4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r2 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 r4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r2 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 s4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          cb4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r2 cb4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r2 s4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r2. sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          cb4 r4 s4 rd4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 s4
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r4 rd4 r4 s4
        }
        \new DrumVoice {
          \voiceTwo
          r4 s4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          cb4 r4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          sd4 sd4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          cb4 r2 cb4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r4 cb4 r2
        }
      >>
      <<
        \new DrumVoice {
          r2. sd4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          b4 b4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          sd4 sd4 r4 sd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 cb4
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 cb4 r2
        }
        \new DrumVoice {
          \voiceTwo
          sd4 s4 r2
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r2 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2 rd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r2 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          rd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r4 rd4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. sd4
        }
      >>
      <<
        \new DrumVoice {
          r4 hh4 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          sd4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r2 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          r2 s4 cb4
        }
        \new DrumVoice {
          \voiceTwo
          r2 sd4 s4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          rd4 r4 s4 r4
        }
        \new DrumVoice {
          \voiceTwo
          s4 r4 sd4 r4
        }
      >>
      <<
        \new DrumVoice {
          cb4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r4 sd4 r2
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 rd4 r2
        }
        \new DrumVoice {
          \voiceTwo
          sd4 s4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r4 b4 r2
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          \voiceOne
          s4 r4 rd4 r4
        }
        \new DrumVoice {
          \voiceTwo
          sd4 r4 s4 r4
        }
      >>
      <<
        \new DrumVoice {
          r2 rd4 r4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. cb4
        }
      >>
      <<
        \new DrumVoice {
          r2 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          r2. hh4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          cb4 r2.
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r4 cb4 r2
        }
      >>
      <<
        \new DrumVoice {
          r4 cb4 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          cb4 r2 cb4
        }
      >>
      <<
        \new DrumVoice {
          r2 cb4 r4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2. rd4
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r1
        }
      >>
      <<
        \new DrumVoice {
          r2 cb4 r4
        }
      >>
    }
  >>
  \layout {
    \context {
      \DrumStaff \override RestCollision #'positioning-done = #merge-rests-on-positioning
    }
  }
}
