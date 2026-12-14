RAM-ST "RAM STRETCH" v0.5 (murdenihcam) - slot U10, MDS 1.1, needs MDX 2.0C on a UW unit

Records the INPT source into a RAM slot; a trig plays the buffer through the SMP-ST splice
time-stretch. MODE switches between recording (REC), keeping what is there (HOLD) and
recording with RAM-ST muted (MREC).

CPU (v0.5, MDS 1.1 certification, MDX 2.0C): worst case per track, as a share of
the whole DSP (16 x 3,000 cycles on MKII, 16 x 3,073 on MKI):
          MKII             MKI              MKI SRAM
  RAM-ST  6.8% (3,244)     7.9% (3,871)     5.9% (2,908)
The firmware adds up every track in the kit and won't load a machine that takes it over 100%.
Only 4 RAM machines can play per pattern on an MKII (R1-R4) and 2 on an MKI (R1-R2),
shared with RAM-R and the other RAM machines.

Knobs
  PTCH  +-32 semitones, half a semitone per step
  INPT  what it records, nine steps spread across the knob:
          ALL (default: main output + inputs A and B), MAIN (main output),
          INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left),
          NFX2 / NFX3 / NFX4 (the two / three / four tracks to the left)
  MODE  3 steps: left REC (default): records all the time
                centre HOLD: stops recording, keeps the buffer
                right MREC: records with RAM-ST's own output muted (no spillover)
  TIME  playhead speed: 0 normal, 42 half, 127 frozen (pitch unchanged)
  STRT  start of the window in the take
  END   end of the window; END before STRT plays it reversed
  GRAN  grain length (300..5000 samples)
  FLUX  random grain position/length jitter

There's no decay knob: the track's amp envelope shapes the level (full decay by default).

Notes
  - By default, a trig latches the effect on. For more momentary responses
    (recommended to try this), shorten the decay on the X.20 envelope
    (FUNC+LFO -> ROUTING).
  - Take length, always 44.1 kHz: HOLD plays the whole buffer, about 1.44 s with a
    64K-word slot (up to 5.9 s in bigger slots, when fewer UW samples are loaded).
    REC plays the newest half (about 0.74 s / up to 3 s), so a slowed take has time
    before new recording reaches it; past that, new audio smears into it.
  - Use STRT/END to pick the part of the buffer to play.
  - With INPT on ALL or MAIN and MODE on REC, RAM-ST hears itself: its own output is in
    the main mix it records. MREC avoids that by muting it (a playing take stops);
    switch to HOLD to play what was recorded.
  - Slot: found automatically; slots holding a recording or used by another track
    are skipped. A new slot is cleared first: about 0.2-0.7 s of silence after
    assignment or a sample-bank load.
  - Retrig repeats replay the same take; other trigs take a new one.
  - C6/64 rejects MDS 1.1 files; send with SysEx Librarian.
