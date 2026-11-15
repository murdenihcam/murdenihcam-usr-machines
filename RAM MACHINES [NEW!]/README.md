# - *ੈ✩‧₊˚murdenihcam USR machines˖⁺‧₊˚✧ - 
This is a repository containing all of the USR machines that I have released for the [MDX X20 firmware](https://github.com/jmamma/MDX). 
- Discussion thread here: [Custom USR Machines for X.20](https://www.elektronauts.com/t/custom-usr-machines-for-x-20/257233). 
- Here's an MD/MnM community discord that I use to discuss this (see diy-machines) https://discord.gg/HNtQsSmkf
---

**important disclaimers**:
- I have tested these new machines a bunch already and tweaked them but it should of course go without saying, as Justin mentions in the release of X.20B, that you install third-party machines at your own risk. Back up your machine before doing any of this, including upgrading the firmware. That said, all of this appears to be running very smoothly on the UW+ MKII. 
- This is a project that is entirely conducted with LLM support for the coding. Development proceeded with lots of testing and iteration to tune the results.
- Finally, I’m not affiliated with the development of MDX in any way, just a member of the community who is very excited about the possibilities of this firmware! 

**how to install (applies to any USR machine)**:
- _requirements:_ As I understand it, you can use **any** MD updated to [X.20B firmware available here](https://github.com/jmamma/MDX) to install machines from the folder of machines provided by MDX that comes in the firmware ZIP. This is also true of my E12-only sample playback machines, which work on your internal E12 samples, as well as NFX modules.
To install my *ROM and E12* machines or the ROM-only versions, you’ll need a Machinedrum UW on X.20B.

1. Locate a USR machine .syx that you want to install (eg one of the many that come with X.20 and/or my machine(s)--.syx to be found in respective folders here) and drag these into Sysex Librarian (or your sysex app of choice)
2. connect the MD to your midi interface 
3. FUNC+GLOBAL, FILE --> MACHINE MGR. Choose an empty slot, select RECV. It will say WAITING...
4. Using Sysex Librarian, play the .syx file(s) to the MD. You can select multiple .syx and play all at once; the machine bank will populate empty slots automatically. this is usually a very quick transfer as these are small files. The machine will then install. 
5. When you go to KIT-->EDIT, you may now see new machine categor(ies) corresponding to the new machine and you're good to go. Notably several of the ones from MDX will be found in existing categories like NFX and P-I. We’re limited to 16 slots but with a + drive you can have multiple Machine Banks. 

**NOTE** — given their CPU usage, you will invariably not be able to load most of these on *every* track in the new version of MDX. See their certified amounts of allowed tracks at the bottom of each entry. What’s great is that the firmware now makes it (from what I understand) much more difficult to end up in a scenario where you run into the limits of the CPU because it will not let you add the machine that will push it overboard if that makes sense. 
# **machine descriptions:**

1. SMP-SL[ICE] 
2. SMP-ST[RETCH]
3. SMP-GR[ANULATOR]
4. NFX-MO[DULATOR]
5. RAM-GR[ANULAR]
6. RAM-PS [PITCH SHIFT]
7. RAM-ST[RETCH]

## 1. SMP-SL[ICE]

<img width="481" height="306" alt="smp-sl pic" src="https://github.com/user-attachments/assets/d1255490-0b5a-4155-bebd-a3be1a904b9d" />\

<img width="96" height="72" alt="rom_e12_slicer_web" src="https://github.com/user-attachments/assets/108b719b-0604-4c72-b147-b4626d42c534" />
<img width="96" height="72" alt="rom_slicer_web" src="https://github.com/user-attachments/assets/6b9d3167-27cb-4f1e-a894-d57bac25a85c" />
<img width="96" height="72" alt="e12_slicer_web" src="https://github.com/user-attachments/assets/9a3e152f-50c7-4b00-a4ab-5e46c36da409" />

**what it is**
A transient-detecting sample slicer and looper for the Machinedrum, compatible with the [X.20 firmware](https://github.com/jmamma/MDX) . This is most fun with longer samples but you can also get interesting textural results with shorter ones. the magic comes with plocking the SLNO parameter (slice number!) Not sure how useful this is on just E12. I have a version somewhere that does things like equal and random slices, let me know if you want that.
There are 3 versions:
-SMP-SL - all banks (UW only)
-SMP-SM - just rom (UW only)
-SMP-SN - just E12 (compatible with all models)

**parameters**:\
**PTCH** - half a semitone per step (±32 semitones). It changes speed as well. This interacts with TIME in interesting ways.

**SMPL** - Which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. Takes effect at the next trig.

**DEC -** 0: plays the slice once at full level. 1–126: decay from about 0.03 s to 30 s, with the slice looping in the PLAY direction while it’s audible. 127: no decay, loops forever.

**TIME** - 0: normal playback. Above 0, slows the slice down without changing pitch, using a timestretching algorithm. 42: half speed. After 50% turn, grain sizes get smaller127: frozen in place (infinite repeat). DEC at 0 means no amp envelope on the time, decay at higher levels, there is.

 - **NOTE:** Infinite decay continues when changing to a new pattern. This can be stopped when the same track receives a new trig. Note as well that until a new trig comes in the new pattern, the repeating sound from the previous pattern will take on the LEV of the new track (keeping them the same will not cause any level changes when switching patterns).

**PLAY** - Direction of playback. FWD: forwards. REV: backwards. BI: turns round at each end of the slice. When DEC loops, it’s checked at every loop, so you can change it while a slice is held.

**THRS** - Threshold for transient slicing to occur. higher means fewer slices made.

**SLIC** - Number of slices across the whole sample. Takes effect at the next trig.

**SLNO** - Which slice plays. Values above SLIC wrap round (for example SLNO 10 with 8 slices plays slice 2). Takes effect at the next trig

**TRACKS / CPU (v0.6):** certified with the MDS 1.1 certifier (MDX 2.0C). Measured worst case per track: SMP-SL MKII 6,043 cycles, MKI 6,769 (6,057 with the program in SRAM); SMP-SM 6,043 / 6,740 / 6,042; SMP-SN 6,024 / 6,713 / 6,029. All 16 tracks need 3,000 (MKII) / 3,073 (MKI) or less, so with a slicer on every track plan on about **7 tracks on an MKII** and **7 on an MKI** (about 8 with the program in SRAM), for all three versions. Lighter machines on the other tracks leave room for more. These counts are estimates from the certified figures; the firmware does the actual budgeting.

---


## 2. SMP-ST[RETCH] 
<img width="1473" height="230" alt="SMP-ST" src="https://github.com/user-attachments/assets/045f9338-a97d-4bf4-b034-74f0a374cc60" />\

<img width="96" height="72" alt="SMP-ST_logo_web" src="https://github.com/user-attachments/assets/c44f90f9-0f4b-4b98-adf2-392429df009f" />
<img width="96" height="72" alt="SMP-SR_logo_web" src="https://github.com/user-attachments/assets/e0e18002-96cc-42d9-9063-f250473682a6" />
<img width="96" height="72" alt="SMP-S2_logo_web" src="https://github.com/user-attachments/assets/900b2ee1-fe3c-4ba1-8877-fa4ea8fbd853" />

**what it is**
A custom sample timestretching machine for the Elektron Machinedrum, compatible with the [X.20 firmware](https://github.com/jmamma/MDX). I wanted to make an homage to the Ableton texture warp mode: that gritty, Akai S950 kind of timestretch sound. This machine is focused on the textural exploration of slowing down the sample and altering the grain size and flux (jitter of grains). There are **3 versions depending on compatibility and/or your preferred use case:** one that addresses samples in UW ROM and E12 (SMP-ST), one for just the UW ROM (SMP-SR), and one that just looks at *internal* E12 samples (SMP-S2, compatible with all models).

**NOTE:** Infinite decay/timestretch continues when changing to a new pattern. This can be stopped when the same track receives a new trig. Note as well that until a new trig comes in the new pattern, the repeating sound from the previous pattern will take on the LEV of the new track (keeping them the same will not cause any level changes when switching patterns).

**parameters**
Here you get a SMPL knob for selecting the respective sample slot to address (plockable of course) -- another side benefit of this is you don't have to dig thru ROM/E12 to find your sample, a DECay, the TIME knob, which starts at no stretch and increases to infinite freeeeeeeeeeze. GRAN and FLUX are designed to work like ableton's texture warp, and unlike in Ableton, we can actually modulate these params!!! have fun sssttrrreeeetttttccccchhhhiiiiiiiiiiiinnnnnggggggggg

---

## 3. SMP-GR[ANULATOR]
<img width="556" height="225" alt="SMP-GR" src="https://github.com/user-attachments/assets/cd42a033-916b-4d8d-b57e-77ed36815cac" />\

<img width="96" height="72" alt="SMP-GR_allbanks_web" src="https://github.com/user-attachments/assets/cfb39bdc-531a-4029-a639-638a4ca69ab5" />
<img width="96" height="72" alt="SMP-GM_rom_web" src="https://github.com/user-attachments/assets/063237c6-50d2-413e-8432-07ebcc7f4194" />
<img width="96" height="72" alt="SMP-G2_e12_web" src="https://github.com/user-attachments/assets/a3db6dfb-8d49-478f-b1dc-bf4a196dc1f1" />


**what it is**
An experimental granulator machine for the Elektron Machinedrum, compatible with the X.20 firmware

**NOTE:** Infinite decay/timestretch continues when changing to a new pattern. This can be stopped when the same track receives a new trig. Note as well that until a new trig comes in the new pattern, the repeating sound from the previous pattern will take on the LEV of the new track (keeping them the same will not cause any level changes when switching patterns).

**parameters**

**PTCH (pitch):** Playback pitch of the grains, in half-semitone steps. 64 is the original pitch, and the full range is ±32 semitones. Pitch modulation (LFO) also moves in half-semitone steps. Pitch doesn’t change scan speed or grain length.

**SMPL (sample):** Which sample to granulate. It’s read when the track is triggered. NOTE: this means when looping the sample on full DEC, changing SMPL will not change the sound until triggered again.

- SMP-GR: UW ROM slots 1–48, then the E12 samples E1–E21.
- SMP-GM: UW ROM slots 1–48.
- SMP-G2: E12 samples 1–21.

**DEC (decay):** Overall amplitude decay. The time to fade out ranges from about 30 ms to 30 s, and 127 holds the sound forever. The default is 64, about 1 second. Grains continue for as long as the sound lasts and loop back around again. This behavior is great with longer samples and loops.

 - **NOTE:** Infinite decay continues when changing to a new pattern. This can be stopped when the same track receives a new trig. Note as well that until a new trig comes in the new pattern, the repeating sound from the previous pattern will take on the LEV of the new track (keeping them the same will not cause any level changes when switching patterns).

**DENS (density):** Number of grains playing at once, on average, from 0.5 (sparse, with gaps) to 3. Up to about DENS 49, grains play one at a time at full quality (44.1 kHz). Above that, they overlap at half rate (22 kHz), up to 3 at a time at maximum. Volume is adjusted so busier settings don’t get louder.

**SEEK:** Where in the sample grains are taken from, from the start (0) to the end (127). With SCAN at 64, every grain starts here. The further SCAN is from 64, the less SEEK matters, because the position is moving on its own. Assigning an LFO to SCAN while this is happening does do some interesting stuff though.

**SCAN:** Moves the grain position through the sample over time. At 64, the position is locked. Higher values scan forward and lower values scan in reverse, up to about 2× normal speed. Small turns away from 64 give very slow, fine movement. At the end of the sample, the position wraps around to the other end.

**GRAN (grain size):** Length of each grain, from about 3 ms to 740 ms; 64 is about 46 ms. Each grain fades in and out linearly over roughly its first and last quarter.

**SPRY (spray):** Random variation in where each grain starts, around the SEEK/SCAN position. It reaches the whole sample at maximum. Above 64, grains also have a growing chance of playing backwards, up to 50% at 127.

**TRACKS / CPU (v0.6):** certified with the MDS 1.1 certifier (MDX 2.0C). Measured worst case per track, the same for SMP-GR, SMP-GM and SMP-G2: MKII 5,298 cycles, MKI 5,962 (5,255 with the program in SRAM). All 16 tracks need 3,000 (MKII) / 3,073 (MKI) or less, so with a granulator on every track plan on about **9 tracks on an MKII** and **8 on an MKI** (about 9 with the program in SRAM). Lighter machines on the other tracks leave room for more. These counts are estimates from the certified figures; the firmware does the actual budgeting.

---
## 4. NFX-MO[DULATOR]

<img width="431.5" height="196" alt="nfx-mo" src="https://github.com/user-attachments/assets/40ac44f0-23ee-4f05-8573-e42ddc7eb9a7" />\

<img width="96" height="72" alt="nfx-mo_web" src="https://github.com/user-attachments/assets/eb48353e-7ac2-4869-ac7d-fd29e3994dac" />

**what it is**
A multi-mode modulation effect, covering flanger, chorus, pitch and frequency shifting delays. Wild and exciting textural results abound: lots to explore and many spiralling sweet spots on this. 

**NOTE:** switching MODE does a short fade (about 1.5 ms out, 1.5 ms in) instead of jumping, so there’s a brief dip rather than a glitch. No trig is needed. A ringing feedback tail carries over into the new mode, but switching into a short delay (e.g. FLNG with low DLAY) can cut it off.

**parameters**
**MODE** - Toggles between 5 modes:

- **SPIN:** pitch-shifting delay. Feedback introduces spiral to the repeats. I love this one.
- **FLNG:** flanger
- **CHOR:** three-voice chorus (three taps 120° apart, feedback from all three). Low RATE with high FB gives a lovely clangy sound.
- **DBLR:** doubler: two slow, uneven, slightly detuned voices
- **BODE:** Bode shifter, a frequency shifting delay, causing clangy, inharmonic spirals. Another really exciting one.

**RATE** - LFO speed: 0.02–12 Hz in FLNG/DBLR, 0.05–10 Hz in CHOR. In SPIN it’s the shift, ±12 semitones. In BODE it’s the shift, ±1 kHz. 64 = no shift in SPIN and BODE.

**DPTH -** LFO depth in FLNG/CHOR/DBLR (up to 5 ms in CHOR). Window size (1.5–20 ms) in SPIN. In BODE: 0 = ring mod (static clang), 127 = pure shift (full spiral).

**FB -** Feedback. 64 = none, about 124 = unity (long trails), 125–127 = self-oscillation, below 64 = negative. In CHOR it tops out just below unity (0.98), so no self-oscillation there.

**SPRD -** Spread, per mode. FLNG adds a second tap. CHOR pulls the three voices’ delays apart (0 = the pure Monomachine-style sound). DBLR spreads the voice phase and delay. SPIN wobbles the shift (±25 cents). BODE wobbles the delay (±2 ms). This is a more subtle effect but interesting when modulated.

**ENTI -** Envelope time. This machine has a built-in envelope for modulating its delay time. At 64 (centre) it is deactivated. Left of centre = shorter delay times to longer, right = longer to shorter. Further from centre in either direction = longer envelope time. It is activated by trigs.

**DLAY -** Delay time, range dependent on mode (0.5–12 ms in CHOR).

**NBAL -** Input blend. Fully right = only the track just before, fully left = only two tracks before, centre = both. An empty neighbour track is ignored, so it can’t leak noise into the effect.

**TRACKS / CPU (v0.11):** certified with the MDS 1.1 certifier (MDX 2.0C). Measured worst case per track: MKII 4,381 cycles, MKI 5,942 (5,220 with the program in SRAM). All 16 tracks need 3,000 (MKII) / 3,073 (MKI) or less, so with NFX-MO on every track plan on about **10 tracks on an MKII** and **8 on an MKI** (about 9 with the program in SRAM). Lighter machines on the other tracks leave room for more. These counts are estimates from the certified figures; the firmware does the actual budgeting.

---
## 5. RAM-GR[ANULAR]

<img width="96" height="72" alt="RAM-GR_web" src="RAM%20MACHINES/RAM-GR%5BANULATOR%5D/RAM-GR_web.png" />

**what it is**
Granulation of live audio — can be a granular delay or a player of held RAM audio. By default it is a granular delay (LIVE): the grains read just behind the recording, so the cloud follows the music. Turn SCAN up from 0 and a trig freezes the buffer instead, with up to 3 grains playing it.

**parameters**\
**PTCH** - grain pitch, ±32 semitones.

**MODE** - REC records all the time; HOLD stops recording, and a trig then freezes the whole slot.

**DEC** - fade after a trig, 127 = none.

**DENS** - grain overlap, 0.5 to 3 (up to 3 grains). Above about 49 the grains run at 22 kHz, as on SMP-GR.

**SEEK** - where the playhead starts in the frozen buffer; in LIVE, how far behind the recording the grains read.

**SCAN** - 0 = LIVE (default). Above 0: playhead speed through the frozen buffer, -2x to +2x, 64 = still.

**GRAN** - grain length, 3 ms to 0.74 s.

**SPRY** - random grain start, spreading over the whole buffer at 127. Above 64 some grains also play reversed (up to half).

**NOTE:** the slot is used as two halves: a trig freezes one (all of its history, up to about 0.7 s) and recording moves on in the other, so every trig freezes fresh audio; retrig repeats keep the frozen audio. In HOLD a trig freezes the whole slot (about 1.4 s). The grains use SMP-GR's window shape and laws, so the knobs behave as on SMP-GR.

**TRACKS / CPU (v0.5):** MKII 5,258 cycles, MKI 5,918 (4,763 with the program in SRAM): **9 tracks on an MKII**, **8 on an MKI** (10 with SRAM). RAM slots are the real limit, though: only 4 RAM machines can play per pattern on an MKII (R1–R4) and 2 on an MKI (R1–R2), shared with RAM-R and the other RAM machines.

---
## 6. RAM-P[ITCH] S[HIFTER]

<img width="96" height="72" alt="RAM-PS_web" src="RAM%20MACHINES/RAM-P%5BITCH%5D%20S%5BHIFTER%5D/RAM-PS_web.png" />

**what it is**
A two-voice pitch shifter. Its own output is part of the main output it records, so the shifted sound comes back and is shifted again: a spiral whose depth follows the track's level, on top of FB.

**parameters**\
**PTCH** - voice 1, ±24 semitones (default an octave up).

**PTC2** - voice 2 likewise; 64 = off.

**ENTI** - a pitch swoop fired by trigs, up to ±12 semitones, settling in about 0.5 s; 64 = off.

**FB** - the shifted sound back into the buffer (shimmer).

**DLAY** - predelay, up to 200 ms.

**MODE** - REC records all the time; HOLD stops recording, so the last window keeps playing (a pitched freeze).

**WIN** - window, 12 ms (smooth, buzzy) to 370 ms (smeared, grainy).

**SCAT** - each read head lands up to a window further back at random when it jumps: grainy, scattered shifts.

**TRACKS / CPU (v0.2):** MKII 5,232 cycles, MKI 5,507 (4,890 with the program in SRAM): **9 tracks on an MKII**, **8 on an MKI** (10 with SRAM). RAM slots are the real limit, though: only 4 RAM machines can play per pattern on an MKII (R1–R4) and 2 on an MKI (R1–R2), shared with RAM-R and the other RAM machines.

---
## 7. RAM-ST[RETCH]

<img width="96" height="72" alt="RAM-ST_web" src="RAM%20MACHINES/RAM-ST%5BRETCH%5D/RAM-ST_web.png" />

**what it is**
The SMP-ST splice time-stretch on recorded audio: a trig plays the buffer through PTCH/DEC/TIME/STRT/END/GRAN/FLUX as on SMP-ST.

**parameters**\
**PTCH** - ±32 semitones, half a semitone per step.

**MODE** - 3 steps. Left REC (default): records all the time. Centre HOLD: stops recording and keeps the buffer. Right MREC: records with RAM-ST's own output muted (no spillover).

**DEC** - decay, 127 = hold.

**TIME** - playhead speed: 0 normal, 42 half, 127 frozen (pitch unchanged).

**STRT / END** - the window in the take; END before STRT plays it reversed.

**GRAN** - grain length (300-5000 samples).

**FLUX** - random grain position/length jitter.

**NOTE:** HOLD plays the whole buffer; REC plays the newest half, so a slowed take has time before new recording reaches it. Retrig repeats replay the same take; other trigs take a new one.

**TRACKS / CPU (v0.4):** MKII 3,362 cycles, MKI 3,919 (3,158 with the program in SRAM): up to **14 tracks on an MKII**, **12 on an MKI** (15 with SRAM). RAM slots are the real limit, though: only 4 RAM machines can play per pattern on an MKII (R1–R4) and 2 on an MKI (R1–R2), shared with RAM-R and the other RAM machines.
