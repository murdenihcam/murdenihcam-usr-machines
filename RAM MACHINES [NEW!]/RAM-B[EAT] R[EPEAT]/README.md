# RAM-B[eat] R[epeat]

**what it is**
A beat repeat on live audio. It records the INPT source all the time into the first free RAM slot; a trig grabs the last LEN of audio and repeats it RPT times.

**parameters**\
**PTCH** - pitch of the repeats, ±32 semitones (half-semitone steps); the slice keeps its rhythm.

**INPT** - what it records, nine steps spread across the knob: ALL (default: the main output plus inputs A and B), MAIN (the main output), INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left), NFX2 (the two tracks to the left), NFX3 (three), NFX4 (all four tracks to the left).

**LEN** - the slice a trig grabs, by tempo: 1/32, 1/16, 16D, 1/8, 1/8D, 1/4, 1/4D, 1/2 ('-' between them = in-between lengths).

**RPT** - repeats per trig, 1 to 16; HOLD (the top) repeats until the next trig.

**FADE** - 64 none; right: the repeats fade out over the roll; left: they fade in.

**STEP** - each repeat steps by whole semitones, −12..+12.

**GATE** - how much of each repeat sounds (127 = all).

**FLUX** - chance per repeat of a reversed repeat and of ±1 semitone.

There's no decay knob: the track's amp envelope shapes the level (full decay by default, so you can shape it down).

**NOTE:** retrigs restart the roll on the same slice. A long HOLD roll pauses recording so it never overwrites the slice it plays. A new slot is cleared first: a short silence after assignment or a sample-bank load.

**CPU (v0.5):** worst case per track from the MDS 1.1 certification (MDX 2.0C), as a share of the whole DSP: **MKII 10.7%**, **MKI 11.6%**, **MKI with the program in SRAM 9.9%**. The firmware adds up every track in the kit and won't load a machine that takes it over 100%. RAM slots set the other limit: only 4 RAM machines can play per pattern on an MKII (R1–R4) and 2 on an MKI (R1–R2), shared with RAM-R and the other RAM machines.
