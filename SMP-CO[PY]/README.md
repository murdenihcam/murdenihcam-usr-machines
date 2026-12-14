# SMP-CO[py]

**what it is**
This creates multiple ‘copies’ of the ROM sample that you play, at different random pitches (which you can set the range of), allowing for some interesting variation across trigs. I love it on claps and hi hats. Works on UW ROM samples 1–48 and the internal E1–E21 (UW only). Inspired by the [Copy Machine](https://ricola.gumroad.com/l/oiAby) Max for Live instrument. I would highly recommend picking up the .amxd if you do any percussion work in Ableton, it is a classic imo.

**parameters**\
**PTCH** - pitch of the original, ±32 semitones.

**SMPL** - which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. Read at the trig.

**MODE** - how the copies' speeds are set, five steps spread across the knob: DEV1 and DEV2 (random speed deviations, DEV2 wider), HARM (harmonic series), SUBH (subharmonic series, backwards), EXPO (exponential pitches).

**RNGE** - range of the mode.

**STRT / END** - the window; END before STRT plays everything backwards.

**LOOP** - four steps spread across the knob: OFF (each copy plays once), FWD, REV, BI.

**RAND** - at each trig: random start/end points, small speed differences and the chance of a reversed copy, for copies 1 and 2.

The copies play at 22 kHz, interpolated up.

**CPU (v0.4):** worst case per track from the MDS 1.1 certification (MDX 2.0C), as a share of the whole DSP: **MKII 9.5%**, **MKI 9.9%**, **MKI with the program in SRAM 9.3%**. The firmware adds up every track in the kit and won't load a machine that takes it over 100%.
