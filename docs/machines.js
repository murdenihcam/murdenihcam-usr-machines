// Machine data for the murdenihcam USR machines page. Edit with tools/site-editor.html.
// params rows: [label, default, valueTexts or null, min, max, "what it does"]
// tracks: worst-case DSP use per track from the MDS 1.1 certification, % of the whole DSP
// (16 x 3,000 cycles on MKII, 16 x 3,073 on MKI).
// (label, default, valueTexts, min and max set how the knob is drawn on the screen).
window.MACHINES = [
  {
    "id": "SMP-SL",
    "name": "SMP-SL[ICE]",
    "version": "0.7",
    "category": "SMP",
    "lcdName": "ROM+E12 SLICER",
    "desc": "A transient-detecting sample slicer and looper. This is great with longer samples and breaks, and the magic is in p-locking SLNO (slice number).",
    "demo": {
      "file": "audio/SMP-SL-demo.wav",
      "label": "SMP-SL demo",
      "volume": 0.75
    },
    "params": [
      ["PTCH", 64, null, 0, 127, "Half a semitone per step (±32 semitones). Changes speed as well, and interacts with TIME."],
      ["SMPL", 1, null, 1, 69, "Which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. Takes effect at the next trig."],
      ["RAND", 0, ["OFF", "ON"], 0, 1, "OFF plays the slice set by SLNO; ON plays a random slice of the SLIC slices at every trig."],
      ["TIME", 0, null, 0, 127, "0 is normal playback; above 0 the slice slows down at the same pitch (42 = half speed). Past halfway the grains get smaller; 127 freezes."],
      ["PLAY", 0, ["ONCE", "FWD", "REV", "BI"], 0, 127, "Four steps across the knob: ONCE (default) plays the slice once and fades out at its end; FWD, REV and BI loop it forwards, backwards or turning round at each end."],
      ["THRS", 27, null, 0, 127, "Threshold for a transient to start a slice: higher means fewer slices."],
      ["SLIC", 32, null, 1, 32, "Number of slices across the whole sample (up to 32). Takes effect at the next trig."],
      ["SLNO", 1, null, 1, 32, "Which slice plays (with RAND OFF). Values above SLIC wrap round (SLNO 10 with 8 slices plays slice 2). Takes effect at the next trig."]
    ],
    "aware": [
      "A looping slice (FWD, REV, BI) keeps sounding after a pattern change until that track gets a new trig, and until then it takes on the new pattern's LEV for that track (keep them the same to avoid a jump).",
      "A newly selected sample is analysed in the background (well under a second while the track is quiet); until then SLIC gives equal slices.",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "12.4",
      "mk1": "13.5",
      "sram": "12.1"
    },
    "variants": [
      {
        "id": "SMP-SL",
        "scope": "All banks: UW ROM + E12",
        "compat": "UW only",
        "file": "downloads/SMP-SL/SMP-SL.syx",
        "logo": "assets/logos/SMP-SL.png"
      },
      {
        "id": "SMP-SM",
        "scope": "UW ROM bank only",
        "compat": "UW only",
        "file": "downloads/SMP-SL/SMP-SM.syx",
        "logo": "assets/logos/SMP-SM.png"
      },
      {
        "id": "SMP-SN",
        "scope": "E12 bank only",
        "compat": "all models",
        "file": "downloads/SMP-SL/SMP-SN.syx",
        "logo": "assets/logos/SMP-SN.png"
      }
    ]
  },
  {
    "id": "SMP-ST",
    "name": "SMP-ST[RETCH]",
    "version": "0.8",
    "category": "SMP",
    "lcdName": "ROM+E12 STRETCH",
    "desc": "A sample timestretcher in homage to Ableton's texture warp for that that gritty, S950 kind of sttttrrrreeetttttccchhhhhhhhhhhhhh",
    "demo": {
      "file": "audio/SMP-ST-demo.wav",
      "label": "SMP-ST demo"
    },
    "params": [
      ["PTCH", 64, null, 0, 127, "Pitch, ±32 semitones."],
      ["SMPL", 1, null, 1, 69, "Which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. P-lockable, so no digging through ROM/E12."],
      ["LOOP", 0, ["OFF", "FWD", "BI"], 0, 127, "Three steps across the knob: OFF fades out at END, FWD jumps back to STRT, BI turns round at END and STRT."],
      ["TIME", 0, null, 0, 127, "Slows the playback at unchanged pitch: 0 normal, 42 half speed, 127 frozen."],
      ["STRT", 0, null, 0, 127, "Start point in the sample."],
      ["END", 127, null, 0, 127, "End point; END before STRT plays the sample in reverse."],
      ["GRAN", 64, null, 0, 127, "Grain length, like the grain size of Ableton's texture warp."],
      ["FLUX", 0, null, 0, 127, "Random jitter of the grains, like texture warp's flux."]
    ],
    "aware": [
      "A looping or frozen sound keeps sounding after a pattern change until that track gets a new trig, and until then it takes on the new pattern's LEV for that track (keep them the same to avoid a jump).",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "9.8",
      "mk1": "10.4",
      "sram": "9.5"
    },
    "variants": [
      {
        "id": "SMP-ST",
        "scope": "All banks: UW ROM + E12",
        "compat": "UW only",
        "file": "downloads/SMP-ST/SMP-ST_allbanks.syx",
        "logo": "assets/logos/SMP-ST.png"
      },
      {
        "id": "SMP-SR",
        "scope": "UW ROM bank only",
        "compat": "UW only",
        "file": "downloads/SMP-ST/SMP-SR_rom.syx",
        "logo": "assets/logos/SMP-SR.png"
      },
      {
        "id": "SMP-S2",
        "scope": "E12 bank only",
        "compat": "all models",
        "file": "downloads/SMP-ST/SMP-S2_e12.syx",
        "logo": "assets/logos/SMP-S2.png"
      }
    ]
  },
  {
    "id": "SMP-GR",
    "name": "SMP-GR[ANULATOR]",
    "version": "0.7",
    "category": "SMP",
    "lcdName": "ROM+E12 GRANULAR",
    "desc": "An experimental lofi granulator for manipulating ROM and E12 samples. Who needs more than 3 grains?!?! Opens up a lot of textural possibilities. ",
    "demo": {
      "file": "audio/SMP-GR-demo.wav",
      "label": "SMP-GR demo"
    },
    "params": [
      ["PTCH", 64, null, 0, 127, "Grain pitch in half-semitone steps (±32); 64 is the original pitch. Doesn't change scan speed or grain length."],
      ["SMPL", 1, null, 1, 69, "Which sample to granulate: SMP-GR ROM 1–48 then E1–E21, SMP-GM ROM only, SMP-G2 E12 only. Read when the track is triggered."],
      ["SHPE", 0, null, 0, 127, "Grain fade shape: 0 linear, 64 smooth (S-curve), higher = shorter, harder fades up to 127."],
      ["DENS", 64, null, 0, 127, "Grains at once, 0.5 (sparse) to 3. Up to about 49 one grain at full rate; above that they overlap at half rate."],
      ["SEEK", 0, null, 0, 127, "Where in the sample grains come from, start (0) to end (127). Matters less the further SCAN is from 64."],
      ["SCAN", 64, null, 0, 127, "Moves the grain position over time: 64 locked, higher forward, lower reverse, up to about 2×. Wraps at the ends."],
      ["GRAN", 64, null, 0, 127, "Grain length, about 3 ms to 740 ms (64 ≈ 46 ms)."],
      ["SPRY", 0, null, 0, 127, "Random variation in where grains start; above 64 grains may also play backwards (up to 50%)."]
    ],
    "aware": [
      "The grains loop round the sample for as long as the track sounds. SMPL is only read on a trig, so a new SMPL won't sound until the track is triggered again.",
      "The sound keeps going after a pattern change until that track gets a new trig, and until then it takes on the new pattern's LEV for that track (keep them the same to avoid a jump).",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "11.3",
      "mk1": "12.4",
      "sram": "10.9"
    },
    "variants": [
      {
        "id": "SMP-GR",
        "scope": "All banks: UW ROM + E12",
        "compat": "UW only",
        "file": "downloads/SMP-GR/SMP-GR_allbanks.syx",
        "logo": "assets/logos/SMP-GR.png"
      },
      {
        "id": "SMP-GM",
        "scope": "UW ROM bank only",
        "compat": "UW only",
        "file": "downloads/SMP-GR/SMP-GM_rom.syx",
        "logo": "assets/logos/SMP-GM.png"
      },
      {
        "id": "SMP-G2",
        "scope": "E12 bank only",
        "compat": "all models",
        "file": "downloads/SMP-GR/SMP-G2_e12.syx",
        "logo": "assets/logos/SMP-G2.png"
      }
    ]
  },
  {
    "id": "SMP-CO",
    "name": "SMP-CO[PY]",
    "version": "0.4",
    "category": "SMP",
    "lcdName": "ROM+E12 COPY MCH",
    "desc": "This creates multiple ‘copies’ of the ROM sample that you play, at different random pitches (which you can set the range of), allowing for some interesting variation across trigs. I love it on claps and hi hats. Inspired by the Copy Machine Max for Live instrument (ricola.gumroad.com/l/oiAby). I would highly recommend picking up the .amxd if you do any percussion work in Ableton, it is a classic imo.",
    "params": [
      ["PTCH", 64, null, 0, 127, "Pitch of the original, ±32 semitones."],
      ["SMPL", 1, null, 1, 69, "Which sample: 1–48 are the UW ROM slots, E1–E21 the internal samples. Read at the trig."],
      ["MODE", 0, ["DEV1", "DEV2", "HARM", "SUBH", "EXPO"], 0, 127, "Five steps across the knob: DEV1/DEV2 random speed deviations (DEV2 wider), HARM harmonic series, SUBH subharmonic series (backwards), EXPO exponential pitches."],
      ["RNGE", 64, null, 0, 127, "Range of the mode."],
      ["STRT", 0, null, 0, 127, "Start of the window."],
      ["END", 127, null, 0, 127, "End of the window; END before STRT plays everything backwards."],
      ["LOOP", 0, ["OFF", "FWD", "REV", "BI"], 0, 127, "Four steps across the knob: OFF plays each copy once; FWD, REV and BI loop."],
      ["RAND", 0, null, 0, 127, "At each trig: random start/end points, small speed differences and the chance of a reversed copy, for copies 1 and 2."]
    ],
    "aware": [
      "The copies play at 22 kHz, interpolated up."
    ],
    "tracks": {
      "mk2": "9.5",
      "mk1": "9.9",
      "sram": "9.3"
    },
    "variants": [
      {
        "id": "SMP-CO",
        "scope": "All banks: UW ROM + E12",
        "compat": "UW only",
        "file": "downloads/SMP-CO/SMP-CO.syx",
        "logo": "assets/logos/SMP-CO.png"
      }
    ]
  },
  {
    "id": "NFX-MO",
    "name": "NFX-MO[DULATOR]",
    "version": "0.12",
    "category": "NFX",
    "lcdName": "SPACE MOD",
    "desc": "A multi-mode modulation effect on the tracks before it, including a flanger, chorus, doubler, plus pitch- and frequency-shifting delays. Lots of spiralling sweet spots.",
    "demo": {
      "file": "audio/NFX-MO-demo-bode.wav",
      "label": "NFX-MO demo (BODE setting)"
    },
    "params": [
      ["MODE", 0, ["SPIN", "FLNG", "CHOR", "DBLR", "BODE"], 0, 127, "Five steps across the knob: SPIN pitch-shifting delay, FLNG flanger, CHOR three-voice chorus, DBLR doubler, BODE frequency-shifting delay."],
      ["RATE", 64, null, 0, 127, "LFO speed in FLNG/CHOR/DBLR. In SPIN the shift (±12 semitones), in BODE the shift (±1 kHz); 64 = no shift."],
      ["DPTH", 64, null, 0, 127, "LFO depth. Window size (1.5–20 ms) in SPIN. In BODE 0 = ring mod, 127 = pure shift."],
      ["FB", 64, null, 0, 127, "Feedback: 64 none, about 124 unity, 125–127 self-oscillation, below 64 negative. CHOR stops just below unity."],
      ["SPRD", 64, null, 0, 127, "Spread, per mode: a second tap, voice spread, or a wobble of the shift or delay. Subtle, nice when modulated."],
      ["ENTI", 64, null, 0, 127, "Envelope on the delay time, fired by trigs. 64 off; left shorter → longer, right longer → shorter; further = slower."],
      ["DLAY", 40, null, 0, 127, "Delay time; the range depends on the mode (0.5–12 ms in CHOR)."],
      ["NBAL", 127, null, 0, 127, "Input blend: right = the track just before, left = two tracks before, centre = both."]
    ],
    "aware": [
      "This processes the two tracks before it (wet only); an empty neighbour track is ignored.",
      "Switching MODE does a short fade (about 1.5 ms out and in), no trig needed. A feedback tail carries over, but switching into a short delay (e.g. FLNG with low DLAY) can cut it off."
    ],
    "tracks": {
      "mk2": "9.1",
      "mk1": "12.1",
      "sram": "10.7"
    },
    "variants": [
      {
        "id": "NFX-MO",
        "scope": "Effect",
        "compat": "all models",
        "file": "downloads/NFX-MO/mo.syx",
        "logo": "assets/logos/NFX-MO.png"
      }
    ]
  },
  {
    "id": "RAM-GR",
    "name": "RAM-GR[ANULAR]",
    "version": "0.6",
    "category": "RAM",
    "lcdName": "RAM GRANULAR",
    "desc": "Granulation of live audio. By default it acts like a granular delay -- very insane sounds here.",
    "params": [
      ["PTCH", 64, null, 0, 127, "Grain pitch, ±32 semitones."],
      ["INPT", 0, ["ALL", "MAIN", "INAB", "IN-A", "IN-B", "NFX1", "NFX2", "NFX3", "NFX4"], 0, 127, "What it records, nine steps across the knob: ALL (main output + inputs A and B, default), MAIN, INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left), NFX2–NFX4 (the two, three or four tracks to the left)."],
      ["MODE", 0, ["REC", "HOLD"], 0, 1, "REC records all the time; HOLD stops recording, and a trig then freezes the whole slot."],
      ["DENS", 64, null, 0, 127, "Grain overlap, 0.5 to 3 (up to 3 grains). Above about 49 the grains run at 22 kHz, as on SMP-GR."],
      ["SEEK", 0, null, 0, 127, "Where the playhead starts in the frozen buffer; in LIVE, how far behind the recording the grains read."],
      ["SCAN", 0, ["LIVE"], 0, 127, "0 = LIVE (default). Above 0: playhead speed through the frozen buffer, −2× to +2×, 64 = still."],
      ["GRAN", 64, null, 0, 127, "Grain length, 3 ms to 0.74 s."],
      ["SPRY", 0, null, 0, 127, "Random grain start, spreading over the whole buffer at 127. Above 64 some grains also play reversed (up to half)."]
    ],
    "aware": [
      "LIVE mode (SCAN 0) is the default: nothing freezes, the grains read just behind the recording, so it acts as a granular delay. Turn SCAN up from 0 and a trig freezes the buffer instead.",
      "The slot is used as two halves: a trig freezes one and recording moves to the other, so every trig freezes fresh audio; retrig repeats keep the frozen audio. In HOLD a trig freezes the whole slot (about 1.4 s).",
      "Records the INPT source into the first free RAM slot (R1–R4). The frozen window is about 0.7 s on a 64K slot.",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "10.5",
      "mk1": "11.8",
      "sram": "9.7"
    },
    "variants": [
      {
        "id": "RAM-GR",
        "scope": "Records live audio to RAM",
        "compat": "UW only",
        "file": "downloads/RAM-GR/RAM-GR_U11.syx",
        "logo": "assets/logos/RAM-GR.png"
      }
    ]
  },
  {
    "id": "RAM-PS",
    "name": "RAM-P[ITCH] S[HIFTER]",
    "version": "0.3",
    "category": "RAM",
    "lcdName": "RAM PITCH",
    "desc": "A two-voice pitch shifter on live audio. With INPT on ALL or MAIN it records its own output, so the shifted sound comes back and shifts again. Also functions like a pitch shifting delay.",
    "params": [
      ["PTCH", 96, null, 0, 127, "Voice 1 interval, ±24 semitones (default 96 = an octave up)."],
      ["PTC2", 64, ["OFF"], 0, 127, "Voice 2 interval, ±24 semitones; 64 = off. Both voices sit at −3 dB when it's on."],
      ["INPT", 0, ["ALL", "MAIN", "INAB", "IN-A", "IN-B", "NFX1", "NFX2", "NFX3", "NFX4"], 0, 127, "What it records, nine steps across the knob: ALL (main output + inputs A and B, default), MAIN, INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left), NFX2–NFX4 (the two, three or four tracks to the left)."],
      ["FB", 0, null, 0, 127, "The shifted sound back into the buffer (shimmer)."],
      ["DLAY", 0, null, 0, 127, "Predelay, up to 200 ms."],
      ["ENTI", 64, null, 0, 127, "A pitch swoop fired by trigs, up to ±12 semitones, settling in about 0.5 s; 64 = off."],
      ["WIN", 40, null, 0, 127, "Window, 12 ms (smooth, buzzy) to 370 ms (smeared, grainy)."],
      ["SCAT", 0, null, 0, 127, "Each read head lands up to a window further back at random when it jumps: grainy, scattered shifts."]
    ],
    "aware": [
      "With INPT on ALL or MAIN its own output is part of what it records, so the shifted sound is shifted again: a spiral whose depth follows the track's level, on top of FB. Turn the track down, or pick an input or NFX source, for a cleaner shift.",
      "Records the INPT source into the first free RAM slot (R1–R4), all the time.",
      "There is no decay control: shape the level with the track's amp envelope."
    ],
    "tracks": {
      "mk2": "10.4",
      "mk1": "10.8",
      "sram": "9.4"
    },
    "variants": [
      {
        "id": "RAM-PS",
        "scope": "Records live audio to RAM",
        "compat": "UW only",
        "file": "downloads/RAM-PS/RAM-PS_U04.syx",
        "logo": "assets/logos/RAM-PS.png"
      }
    ]
  },
  {
    "id": "RAM-ST",
    "name": "RAM-ST[RETCH]",
    "version": "0.5",
    "category": "RAM",
    "lcdName": "RAM STRETCH",
    "desc": "The SMP-ST splice time-stretch on recorded audio -- glitchy fun!",
    "params": [
      ["PTCH", 64, null, 0, 127, "±32 semitones, half a semitone per step."],
      ["INPT", 0, ["ALL", "MAIN", "INAB", "IN-A", "IN-B", "NFX1", "NFX2", "NFX3", "NFX4"], 0, 127, "What it records, nine steps across the knob: ALL (main output + inputs A and B, default), MAIN, INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left), NFX2–NFX4 (the two, three or four tracks to the left)."],
      ["MODE", 0, ["REC", "HOLD", "MREC"], 0, 2, "Three positions, left to right: REC (default) records all the time; HOLD, in the middle between the two record modes, stops recording and keeps the buffer; MREC, after HOLD, records with RAM-ST's own output muted."],
      ["TIME", 0, null, 0, 127, "Playhead speed at unchanged pitch: 0 normal, 42 half, 127 frozen."],
      ["STRT", 0, null, 0, 127, "Start of the window in the take."],
      ["END", 127, null, 0, 127, "End of the window; END before STRT plays it reversed."],
      ["GRAN", 64, null, 0, 127, "Grain length, 300–5000 samples."],
      ["FLUX", 0, null, 0, 127, "Random grain position/length jitter."]
    ],
    "aware": [
      "By default, a trig latches the effect on. For more momentary responses (recommended to try this), shorten the decay on the X.20 envelope (FUNC+LFO → ROUTING).",
      "With MODE on HOLD it plays the whole buffer (about 1.44 s on a 64K slot); on REC it plays the newest half (about 0.74 s), so a slowed take has time before new recording reaches it. Past that, new audio smears in.",
      "With INPT on ALL or MAIN and MODE on REC it hears itself (its output is in the main mix it records); MREC avoids that by muting its own output while recording. Retrig repeats replay the same take; other trigs take a new one.",
      "Only 4 copies can sound at once on an MKII (R1–R4) and 2 on an MKI, shared with RAM-R and other RAM machines. A new slot is cleared first: about 0.2–0.7 s of silence after assignment or a sample-bank load.",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "6.8",
      "mk1": "7.9",
      "sram": "5.9"
    },
    "variants": [
      {
        "id": "RAM-ST",
        "scope": "Records live audio to RAM",
        "compat": "UW only",
        "file": "downloads/RAM-ST/RAM-ST_U10.syx",
        "logo": "assets/logos/RAM-ST.png"
      }
    ]
  },
  {
    "id": "RAM-BR",
    "name": "RAM-B[EAT] R[EPEAT]",
    "version": "0.5",
    "category": "RAM",
    "lcdName": "RAM REPEAT",
    "desc": "A beat repeat on live audio: a trig grabs the last LEN of what it records and rolls it, with pitch steps, fades, gating and random reversed repeats.",
    "params": [
      ["PTCH", 64, null, 0, 127, "Pitch of the repeats, ±32 semitones; the slice keeps its rhythm."],
      ["INPT", 0, ["ALL", "MAIN", "INAB", "IN-A", "IN-B", "NFX1", "NFX2", "NFX3", "NFX4"], 0, 127, "What it records, nine steps across the knob: ALL (main output + inputs A and B, default), MAIN, INAB (inputs A and B), IN-A, IN-B, NFX1 (the track to the left), NFX2–NFX4 (the two, three or four tracks to the left)."],
      ["LEN", 8, null, 2, 32, "The slice a trig grabs, by tempo: 1/32, 1/16, 16D, 1/8, 1/8D, 1/4, 1/4D, 1/2."],
      ["RPT", 4, ["HOLD"], 1, 17, "Repeats per trig, 1 to 16; HOLD (the top) repeats until the next trig."],
      ["FADE", 64, null, 0, 127, "64 none; right: the repeats fade out over the roll; left: they fade in."],
      ["STEP", 64, null, 0, 127, "Each repeat steps by whole semitones, −12..+12."],
      ["GATE", 127, null, 0, 127, "How much of each repeat sounds (127 = all)."],
      ["FLUX", 0, null, 0, 127, "Chance per repeat of a reversed repeat and of ±1 semitone."]
    ],
    "aware": [
      "Retrigs restart the roll on the same slice. A long HOLD roll pauses recording so it never overwrites the slice it plays.",
      "Records the INPT source into the first free RAM slot (R1–R4). A new slot is cleared first: a short silence after assignment or a sample-bank load.",
      "There is no decay control: shape the level with the track's amp envelope (full decay by default)."
    ],
    "tracks": {
      "mk2": "10.7",
      "mk1": "11.6",
      "sram": "9.9"
    },
    "variants": [
      {
        "id": "RAM-BR",
        "scope": "Records live audio to RAM",
        "compat": "UW only",
        "file": "downloads/RAM-BR/RAM-BR_U03.syx",
        "logo": "assets/logos/RAM-BR.png"
      }
    ]
  }
];
