RAM-GR "RAM GRANULAR" v0.5 - SMP-GR's grains on the main output, mono, as RAM-R records it (first free RAM slot R1-R4)
Certified: MKII 5,258 / MKI 5,918 / MKI SRAM 4,763 cycles per track.
Tracks it can run on alone (kit budget 16 x 3,000 MKII, 16 x 3,073 MKI): MKII 9, MKI 8, MKI with SRAM 10. But only 4 RAM machines can play per pattern on an MKII (R1-R4) and 2 on an MKI (R1-R2), shared with RAM-R and the other RAM machines. Mixed kits: the sum of all tracks' cycles must stay within the budget.

Knob  Name  Range                         Default  What it does
 1    PTCH  -32..+32 semitones (1/2 steps)  64     Grain pitch
 2    MODE  REC / HOLD                      REC    REC records all the time; HOLD stops recording, and a trig freezes the whole slot
 3    DEC   0..127                          127    Fade after the trig (127 = none)
 4    DENS  0..127                          64     Grain overlap 0.5..3, exponential (up to 3 grains); above overlap 1
                                                   (about 49) the grains run at 22 kHz, as on SMP-GR
 5    SEEK  0..127                          0      Playhead start in the window (LIVE: distance behind the recorder)
 6    SCAN  bipolar                         LIVE   Playhead speed through the window, -2..+2 squared (64 = still); 0 = LIVE (the default):
                                                   no freeze, grains read behind the recorder (granular delay)
 7    GRAN  0..127                          64     Grain length 3 ms .. 0.74 s, exponential (at most what the frozen window holds;
                                                   in LIVE half the reach)
 8    SPRY  0..127                          0      Random grain start, (SPRY/127)^3 of the whole window round the playhead;
                                                   above 64 grains also play reversed, up to half of them at 127

The grains have SMP-GR's window: a fade in over about the first quarter, a hold, and a fade out
over the last quarter; their level follows 1/sqrt(overlap). The slot is split in two halves: a
trig freezes the recording half (all of its history, up to about 0.7 s on a 64K slot) and recording
moves on in the other half, so every trig freezes fresh audio; a retrig repeat keeps the frozen
audio. In HOLD a trig freezes the whole slot (both halves, about 1.4 s on a 64K slot), and later
trigs keep that audio until new audio is recorded. Grains read the nearest frame (as SMP-GR).
