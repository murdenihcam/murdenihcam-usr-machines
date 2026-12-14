#!/usr/bin/env python3
"""Assemble a release folder: python make_release.py release_v0.1"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL, BUILD = "SMP-CM_allbanks", "rom_e12_copy"
SOURCE = ["copy_engine.inc", "tables.inc", "gen_tables.py", "make_json.py", "make_release.py", "png_sprite.py",
          "copy_model.py", "simtest.py", "behaviour_test.py", "demo.py", "build.cmd", "rom_e12_copy.asm56k"]

out = HERE / sys.argv[1]
if out.exists():
    shutil.rmtree(out)
d = out / REL
d.mkdir(parents=True)
for ext in ("syx", "mds", "json", "asm56k"):
    shutil.copy2(HERE / f"{BUILD}.{ext}", d / f"{REL}.{ext}")
if (HERE / f"{BUILD}.pbm").exists():
    shutil.copy2(HERE / f"{BUILD}.pbm", d / f"{REL}.pbm")
src = out / "source"
src.mkdir()
for name in SOURCE:
    shutil.copy2(HERE / name, src / name)
if (HERE / "certification_report.json").exists():
    shutil.copy2(HERE / "certification_report.json", out / "certification_report.json")
if (HERE / "demo").exists():
    shutil.copytree(HERE / "demo", out / "demo")
(out / "README.txt").write_text(
    "SMP-CM COPY MACHINE, " + out.name.replace("release_", "") + "\n\n"
    "SMP-CM_allbanks  ROM+E12 COPY MCH  UW ROM 1..48 then E1..E21   (build name: rom_e12_copy, USR slot 8)\n\n"
    "v0.3 = v0.2 with two MDS 1.1 fixes (no read past the sample buffer, no CCR write); the sound is bit-identical.\n\n"
    "TRACKS / CPU (MDS 1.1 certified, MDX 2.0C): MKII 4550, MKI 4859, MKI SRAM 4576 cycles per track.\n"
    "Tracks of this machine in one kit: about 10 on MKII, 10 on MKI (DRAM), 10 on MKI SRAM\n"
    "(kit budget 16 x 3000 MKII / 16 x 3073 MKI; fewer when other heavy machines share the kit).\n\n"
    "PTCH SMPL MODE RNGE / STRT END LOOP RAND\n"
    "Three copies of the STRT..END window play at once; MODE DEV1 DEV2 HARM SUBH EXPO sets their speeds, RNGE its range.\n"
    "LOOP OFF (play once) FWD REV BI. RAND (read at each trig): random start/end points, small speed differences\n"
    "and the chance of one reversed copy for copies 1 and 2.\n"
    "demo/: WAVs rendered with the bit-exact model (demo.py) from the SMP-SL test loop (a trig every 1.25 s).\n"
    "source/: engine, tables, model, simulator test. Build in a folder with the original file names.\n")
print("wrote", out)
