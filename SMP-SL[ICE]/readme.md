

# SMP-SL[ice]
**what it is**
A transient-detecting sample slicer and looper for the Machinedrum, compatible with the [X.20 firmware](https://github.com/jmamma/MDX) . Fun with longer samples but can also get interesting textural results with shorter ones. the magic comes with plocking the SLNO parameter (slice number!)

**parameters**
**PTCH** - half a semitone per step (±32 semitones). It changes speed as well. This interacts with TIME in interesting ways.

**SMPL** - Which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. Takes effect at the next trig.

**RAND** - OFF: SLNO picks the slice. ON: every trig plays a random one of the slices.

**TIME** - 0: normal playback. Above 0, slows the slice down without changing pitch, using a timestretching algorithm. 42: half speed. After 50% turn, grain sizes get smaller. 127: frozen in place (infinite repeat).

**PLAY** - four steps spread across the knob. ONCE (default): plays the slice once and fades out at its end. FWD: loops forwards. REV: loops backwards. BI: turns round at each end of the slice. It's checked at every loop, so you can change it while a slice is held.

**THRS** - Threshold for transient slicing to occur. higher means fewer slices made.

**SLIC** - Number of slices across the whole sample. Takes effect at the next trig.

**SLNO** - Which slice plays when RAND is OFF. Values above SLIC wrap round (for example SLNO 10 with 8 slices plays slice 2). Takes effect at the next trig.

There's no decay knob: the track's amp envelope shapes the level (full decay by default, so you can shape it down).

**CPU (v0.7):** worst case per track from the MDS 1.1 certification (MDX 2.0C), as a share of the whole DSP: **MKII 12.4%**, **MKI 13.5%**, **MKI with the program in SRAM 12.1%** (SMP-SL; SMP-SM 12.4% / 13.4% / 12.1%; SMP-SN 12.4% / 13.4% / 12.1%). The firmware adds up every track in the kit and won't load a machine that takes it over 100%.
