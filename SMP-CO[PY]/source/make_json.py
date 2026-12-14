#!/usr/bin/env python3
"""Write rom_e12_copy.json (SMP-CM) from the SMP-SL json's SMPL list."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sl = json.loads(Path(r"C:\work\slicer_tr\rom_e12_slicer.json").read_text())
smpl = next(p for p in sl["params"] if p["name"] == "SMPL")
NMAX = 6
doc = {
    "id": "org.example.rom-e12-copy",
    "display_name": "ROM+E12 COPY MCH",
    "category": "SMP",
    "short_label": "CM",
    "machine_version": "0.3",
    "params": [
        {"name": "PTCH", "default": 64, "transform": "raw14", "control": "bipolar"},
        smpl,
        {"name": "MODE", "default": 0, "min": 0, "max": 4, "transform": "index",
         "value_text": [{"value": v, "text": t} for v, t in enumerate(("DEV1", "DEV2", "HARM", "SUBH", "EXPO"))]},
        {"name": "RNGE", "default": 64, "transform": "raw14", "control": "continuous"},
        {"name": "STRT", "default": 0, "transform": "unipolar_q23"},
        {"name": "END", "default": 127, "transform": "unipolar_q23"},
        {"name": "LOOP", "default": 0, "min": 0, "max": 3, "transform": "index",
         "value_text": [{"value": v, "text": t} for v, t in enumerate(("OFF", "FWD", "REV", "BI"))]},
        {"name": "RAND", "default": 0, "transform": "raw14", "control": "continuous"},
    ],
    "program": {
        "x_workset_words": 64,
        "y_workset_words": 64,
        "relocations": ["TABLE_BASE"],
        "imports": [{"symbol": s, "abi_symbol": n} for s, n in
                    (("POS_ADDR", 8), ("READ_SAMPLES", 10), ("PCM_ADDR", 7), ("TRIG_INFO", 9))],
    },
    "max_track_cycles": 4550,
    "description": "Copy Machine style sampler for UW ROM (SMPL 1..48) and internal E12 (E1..E21) samples: "
                   "three copies of the STRT..END window play at once, each at its own speed (negative = backwards). "
                   "MODE DEV1 random speeds, DEV2 wider random speeds, HARM harmonic series, SUBH backwards subharmonic "
                   "series, EXPO exponential pitches; RNGE sets the range. LOOP OFF plays each copy once, FWD / REV / BI "
                   "loop (BI turns round at the window edges). RAND (at each trig) gives copies 1 and 2 random start and "
                   "end points, slightly different speeds, and a chance that one plays backwards. PTCH +-32 semitones. "
                   "A trig starts the sound one block (0.7 ms) late.",
}
(HERE / "rom_e12_copy.json").write_text(json.dumps(doc, indent=2) + "\n")
print("wrote rom_e12_copy.json")


