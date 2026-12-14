RAM-GR "RAM GRANULAR" v0.6 - SMP-GR's grains on live audio, recorded into the first free RAM slot (R1-R4)

CPU (v0.6, MDS 1.1 certification, MDX 2.0C): worst case per track, as a share of
the whole DSP (16 x 3,000 cycles on MKII, 16 x 3,073 on MKI):
          MKII             MKI              MKI SRAM
  RAM-GR  10.5% (5,057)    11.8% (5,787)    9.7% (4,752)
The firmware adds up every track in the kit and won't load a machine that takes it over 100%.
Only 4 RAM machines can play per pattern on an MKII (R1-R4) and 2 on an MKI (R1-R2),
shared with RAM-R and the other RAM machines.

Knobs
  PTCH  grain pitch, -32..+32 semitones in half steps (64 = original)
  INPT  what it records, nine steps spread across the knob:
          ALL (default: main output + inputs A and B), MAIN (main output),
          INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left),
          NFX2 / NFX3 / NFX4 (the two / three / four tracks to the left)
  MODE  REC records all the time; HOLD stops recording, and a trig freezes the whole slot
  DENS  grain overlap 0.5..3 (up to 3 grains); above about 49 the grains run at 22 kHz, as on SMP-GR
  SEEK  playhead start in the frozen window (LIVE: distance behind the recorder)
  SCAN  playhead speed through the window, -2..+2 (64 = still); 0 = LIVE (default):
        no freeze, the grains read just behind the recorder (granular delay)
  GRAN  grain length 3 ms .. 0.74 s
  SPRY  random grain start round the playhead, the whole window at 127; above 64 grains
        also play reversed, up to half of them at 127

There's no decay knob: the track's amp envelope shapes the level (full decay by default).
The grains use SMP-GR's window (fade in over about the first quarter, hold, fade out over
the last quarter); their level follows 1/sqrt(overlap). The slot is split in two halves: a
trig freezes the recording half (all of its history, up to about 0.7 s on a 64K slot) and
recording moves on in the other half, so every trig freezes fresh audio; a retrig repeat
keeps the frozen audio. In HOLD a trig freezes the whole slot (about 1.4 s on a 64K slot).
A new slot is cleared first: a short silence after assignment or a sample-bank load.
