RAM-PS "RAM PITCH" v0.3 - two-voice pitch shifter on live audio, recording all the time into the first free RAM slot (R1-R4)

CPU (v0.3, MDS 1.1 certification, MDX 2.0C): worst case per track, as a share of
the whole DSP (16 x 3,000 cycles on MKII, 16 x 3,073 on MKI):
          MKII             MKI              MKI SRAM
  RAM-PS  10.4% (4,986)    10.8% (5,311)    9.4% (4,622)
The firmware adds up every track in the kit and won't load a machine that takes it over 100%.
Only 4 RAM machines can play per pattern on an MKII (R1-R4) and 2 on an MKI (R1-R2),
shared with RAM-R and the other RAM machines.

Knobs
  PTCH  voice 1 interval, -24..+24 semitones (default 96 = an octave up)
  PTC2  voice 2 interval, -24..+24 semitones; 64 = OFF (both voices at -3 dB when on)
  INPT  what it records, nine steps spread across the knob:
          ALL (default: main output + inputs A and B), MAIN (main output),
          INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left),
          NFX2 / NFX3 / NFX4 (the two / three / four tracks to the left)
  FB    the shifted sound back into the buffer (shimmer spiral)
  DLAY  predelay up to 200 ms
  ENTI  pitch swoop fired by a trig: up to +-12 semitones, settling in about 0.5 s; 64 = off
  WIN   window 12 .. 370 ms: short = smooth and buzzy, long = smeared and grainy
  SCAT  each head lands up to one window further back at random when it jumps: grainy, scattered

There's no decay knob: the track's amp envelope shapes the level.
With INPT on ALL or MAIN the machine's own output is part of what it records, so its shifted
sound comes back in and is shifted again: a spiral whose depth follows the track's level, on
top of FB. Turn the track down, or record an input or NFX source, for a cleaner shift.
A new slot is cleared first: a short silence after assignment or a sample-bank load.
