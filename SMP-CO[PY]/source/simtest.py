#!/usr/bin/env python3
"""Run rom_e12_copy.mds in the Motorola DSP56300 simulator and check it.

The package is loaded the way the firmware loader does it (nonzero base, relocations
applied, imports patched, services replaced by the stand-ins in sim/stubs.asm56k).

1. Audio: every RENDER's 32 output words must equal copy_model.py, and so must the
   track state after the last block (Y state and the copy records in X).
2. Cycles: the same scenarios with fixed-cost service stand-ins; their cost is taken
   out and the documented worst case of each service added (SAMPLE_INFO 149,
   SAMPLE_READ 202 + 33 per frame). The worst block, and TRIG + the first RENDER, are
   compared with the limit.
3. Footprint of the worst block in the instruction cache.

Usage:  python simtest.py [--quick] [--cycles] [--only NAME]
"""
import math
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MDS_REPO = Path(os.environ.get("MDS_REPO", r"C:\MDS"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MDS_REPO / "tools"))
from lib.mds_format import parse_package          # noqa: E402
import copy_model as model                        # noqa: E402

TOOLS = Path(os.environ.get("DSP56300_TOOLS", r"C:\DSP56300Tools\clas"))
SIM = TOOLS.parent / "sim" / "sim56300.exe"
WORK = HERE / "sim"
BASE = 0x100
R6, R7 = 0x100, 0x200
REAL = {9: 0xE00, 10: 0xE40}
FAST = {9: 0xEC0, 10: 0xED0}
DRIVER, RETURN = 0xEF0, 0xEF2
INFO_AT, SAMPLE_AT, INTERNAL_AT = 0x7F0, 0x4000, 0xC000
SERVICE_MAX = {9: lambda n: 149, 10: lambda n: 202 + 33 * n}
MACHINE = "rom_e12_copy"
BANK = -1
LIMIT, OVERHEAD = 3951, 75
SECTORS_MAX = 5


def assemble_stubs():
    (WORK / "stubs.asm").write_text((WORK / "stubs.asm56k").read_text())
    subprocess.run(f'"{TOOLS / "asm56300.exe"}" -a -b stubs.asm > stubs_asm.txt', cwd=WORK, shell=True,
                   check=True)
    lod = subprocess.run(f'"{TOOLS / "cldlod.exe"}" stubs.cld', cwd=WORK, shell=True, check=True,
                         capture_output=True, text=True).stdout
    return [line for line in lod.splitlines() if not line.startswith(("_START", "_END", "_SYMBOL"))
            and not (line[:1].isalpha() and " I " in line)]


def program_words(package, services):
    p = parse_package(Path(package).read_bytes())
    code = p["program"]
    words = [int.from_bytes(code[i:i + 3], "big") for i in range(0, len(code), 3)]
    for w in p["relocations"]:
        words[w] = (words[w] + BASE) & 0xFFFFFF
    for imp in p["imports"]:
        if imp.kind == 5:
            assert words[imp.patch_word] == 0
            words[imp.patch_word] = services[imp.symbol]
    entries = {"INIT": p["init_word"], "TRIG": p["mutate_word"], "RENDER": p["execute_word"]}
    assert BASE + len(words) <= min(REAL.values()), "program overlaps the service stand-ins"
    return words, entries, p


def lod_block(space, addr, words):
    lines = [f"_DATA {space} {addr:04X}"]
    for i in range(0, len(words), 8):
        lines.append(" ".join(f"{w & 0xFFFFFF:06X}" for w in words[i:i + 8]))
    return lines


class Session:
    def __init__(self):
        self.cmds = ["break pc=$%x" % RETURN]
        self.calls = []

    def call(self, address, track=0, capture=False):
        c = self.cmds
        c += ["change r6 $%x" % R6, "change r7 $%x" % R7, "change m7 $1f", "change r1 $%x" % track]
        c += ["change m%d $ffffff" % i for i in range(6)]
        c += ["change p:$%x $%x" % (DRIVER + 1, address), "change pc $%x" % DRIVER, "change cyc 0", "go"]
        if capture:
            c.append("display y:$%x..$%x" % (R7, R7 + 31))
        self.calls.append(capture)

    def set_y(self, offset, value):
        self.cmds.append("change y:$%x $%x" % (R6 + offset, value & 0xFFFFFF))

    def run(self, lod_lines, tag):
        (WORK / f"{tag}.lod").write_text("\n".join(["_START TEST 0000 0000 0000 DSP56300 6.3.15", ""]
                                                   + lod_lines + ["_END 0000", ""]))
        log = WORK / f"{tag}.log"
        script = ["device dv0 56303", f"log s {log.name} -o", f"load {tag}.lod"] + self.cmds \
            + ["log off s", "quit"]
        (WORK / f"{tag}.cmd").write_text("\n".join(script) + "\n")
        for attempt in range(3):               # sim56300 occasionally exits with -1 on a good scenario
            r = subprocess.run([str(SIM), f"{tag}.cmd"], cwd=WORK, timeout=1800)
            if r.returncode == 0:
                break
        else:
            raise RuntimeError("sim56300 failed")
        cycles, blocks, lines = [], [], log.read_text().splitlines()
        i = 0
        for capture in self.calls:
            while not lines[i].startswith("Break #1"):
                i += 1
            cycles.append(int(lines[i].split("cyc:")[1]))
            i += 1
            if capture:
                while not lines[i].startswith("y:$%06x=" % R7):
                    i += 1
                words = []
                while len(words) < 32:
                    words += [int(t[1:], 16) for t in lines[i].split("=")[-1].split()]
                    i += 1
                blocks.append(words)
        return cycles, blocks


def read_display(lines, space, start, count):
    first = max(i for i, line in enumerate(lines) if line.startswith("display %s:$%x" % (space, start)))
    out = []
    for line in lines[first + 1:]:
        if not line.startswith(space + ":$"):
            break
        out += [int(v[1:], 16) for v in line.split("=")[-1].split()]
    return out[:count]


def test_signal(n, hz=441):
    """A decaying tone with a click every 1000 frames, so positions are visible."""
    out = []
    for i in range(n):
        v = 0.6 * math.sin(2 * math.pi * hz * i / 44100) * math.exp(-i / n)
        if i % 1000 == 0:
            v = 0.9
        out.append(round(v * 0x7FFFFF) & 0xFFFFFF)
    return out


def stub_costs():
    s = Session()
    for symbol in (9, 10):
        s.call(FAST[symbol])
    cycles, _ = s.run(STUB_LOD + lod_block("X", INFO_AT, [1000, 0x10000]), "stubcost")
    return dict(zip((9, 10), cycles))


def setup(s, t, params, entries, track):
    t.set_params(**params)
    for k in range(1, 9):
        s.set_y(k, t.y[k])
    s.call(BASE + entries["INIT"], track)
    s.call(BASE + entries["TRIG"], track)


def scenario(tag, pcm, step, params, changes=(), blocks=150, track=3, fast=False):
    """INIT, TRIG and RENDER blocks in the simulator and in the model.

    Returns (status, per-call cycles, per-call service calls, model track)."""
    words, entries, _ = program_words(HERE / f"{MACHINE}.mds", FAST if fast else REAL)
    s = Session()
    t = model.Track(track, BANK)
    setup(s, t, params, entries, track)
    info, read = model.sample_services(pcm, step, INTERNAL)
    t.trig(info)
    services = [[], [(9, 0)]]
    want = []
    changes = dict(changes)
    for b in range(blocks):
        if b in changes:
            params = {**params, **changes[b]}
            t.set_params(**params)
            for k in range(1, 9):
                s.set_y(k, t.y[k])
        s.call(BASE + entries["RENDER"], track, capture=True)
        calls = []

        def counting_read(bank, slot, positions, n, calls=calls):
            calls.append((10, n))
            return read(bank, slot, positions, n)
        want.append(t.render(counting_read))
        services.append(calls)
    s.cmds.append("display y:$%x..$%x" % (R6, R6 + 63))
    s.cmds.append("display x:$%x..$%x" % (R6, R6 + 63))
    lod = lod_block("P", BASE, words) + STUB_LOD + lod_block("X", INFO_AT, [len(pcm), step]) \
        + ([] if fast else lod_block("X", SAMPLE_AT, pcm) + lod_block("X", INTERNAL_AT, INTERNAL))
    run_tag = tag + ("_fast" if fast else "")
    cycles, got = s.run(lod, run_tag)
    if fast:
        status = "-"
    else:
        bad = [i for i, (g, w) in enumerate(zip(got, want)) if g != w]
        status = "OK" if not bad and len(got) == blocks else f"MISMATCH in blocks {bad[:8]}"
        lines = (WORK / f"{run_tag}.log").read_text().splitlines()
        ys = read_display(lines, "y", R6, 64)
        wrong = [k for k in model.STATE_Y if ys[k] != t.y[k] & 0xFFFFFF]
        xs = read_display(lines, "x", R6, 64)
        wrong_x = [16 * i + w for i in range(3) for w in model.RECORD_WORDS if xs[16 * i + w] != t.x[16 * i + w] & 0xFFFFFF]
        if wrong:
            status += f", Y STATE DIFFERS at Y+{wrong[:8]}"
        if wrong_x:
            status += f", X RECORDS DIFFER at X+{wrong_x[:8]}"
    return status, cycles, services, t


def footprint(spec, track=3):
    tag, step, params, changes, block = spec
    words, entries, _ = program_words(HERE / f"{MACHINE}.mds", FAST)
    s = Session()
    t = model.Track(track, BANK)
    setup(s, t, params, entries, track)
    changes = dict(changes)
    for b in range(block):
        if b in changes:
            params = {**params, **changes[b]}
            t.set_params(**params)
            for k in range(1, 9):
                s.set_y(k, t.y[k])
        s.call(BASE + entries["RENDER"], track)
    s.cmds += ["change r6 $%x" % R6, "change r7 $%x" % R7, "change m7 $1f"]
    s.cmds += ["change m%d $ffffff" % i for i in range(6)]
    s.cmds += ["change p:$%x $%x" % (DRIVER + 1, BASE + entries["RENDER"]), "change pc $%x" % DRIVER,
               "change cyc 0", "trace 8000 h"]
    pcm = test_signal(30000)
    lod = lod_block("P", BASE, words) + STUB_LOD + lod_block("X", INFO_AT, [len(pcm), step])
    s.run(lod, "footprint")
    log = (WORK / "footprint.log").read_text().splitlines()
    log = log[next(i for i, line in enumerate(log) if line.startswith("trace ")):]
    pcs, n = set(), 0
    for line in log:
        m = re.match(r"p:\$([0-9a-f]+) ([0-9a-f]{6})( [0-9a-f]{6})?", line)
        if m:
            a = int(m.group(1), 16)
            if a == RETURN:
                break
            if BASE <= a < BASE + len(words):
                n += 1
                pcs.add(a)
                if m.group(3):
                    pcs.add(a + 1)
    sectors = max(len({(a - BASE + o) >> 7 for a in pcs}) for o in range(128))
    return n, len(pcs), sectors


BASE_P = dict(ptch=64, smpl=5, mode=0, rnge=64, strt=0, end=127, loop=1, rand=0)
RUNS = []
for _mode, _name in enumerate(("dev1", "dev2", "harm", "subh", "expo")):
    for _loop, _lname in enumerate(("off", "fwd", "rev", "bi")):
        RUNS.append((f"{_name}_{_lname}", 0x010000,
                     dict(mode=_mode, loop=_loop, rnge=40 + 9 * _mode, rand=(0, 50, 100, 127)[(_loop + _mode) % 4]), ()))
RUNS += [
    ("rev_window", 0x010000, dict(mode=2, strt=100, end=30, rand=60), ()),
    ("rev_window_bi", 0x00B000, dict(mode=1, strt=90, end=20, loop=3, rand=90), ()),
    ("tiny_window", 0x010000, dict(mode=1, strt=50, end=51, rnge=127, loop=3, rand=127), ()),
    ("short_loops", 0x010000, dict(mode=2, strt=10, end=14, rnge=120, rand=127), ()),
    ("short_bi", 0x010000, dict(mode=2, strt=10, end=14, rnge=120, loop=3, rand=127), ()),
    ("far_wrap", 0x010000, dict(mode=2, strt=10, end=12, rnge=127, ptch=127, rand=100), ()),
    ("far_bi", 0x010000, dict(mode=2, strt=10, end=12, rnge=127, ptch=127, loop=3, rand=100), ()),
    ("far_wrap_rev", 0x010000, dict(mode=3, strt=60, end=62, rnge=0, ptch=127, loop=2, rand=100), ()),
    ("once_dev2", 0x010000, dict(mode=1, loop=0, rnge=110, rand=127), ()),
    ("once_sub", 0x00B000, dict(mode=3, loop=0, rnge=30, strt=20, end=60, rand=80), ()),
    ("pitch", 0x00B000, dict(mode=4, ptch=127, rnge=100, loop=1), ()),
    ("pitch_low", 0x010000, dict(mode=4, ptch=0, rnge=127, loop=3), ()),
    ("internal", 0x010000, dict(smpl=60, mode=0, rand=70), ()),
    ("live_changes", 0x010000, dict(mode=2, loop=3, rand=40),
     ((20, dict(ptch=100)), (60, dict(ptch=20)), (90, dict(ptch=64)))),
]
QUICK = ["dev1_fwd", "dev2_bi", "harm_rev", "subh_off", "expo_bi", "once_dev2", "rev_window"]


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    WORK.mkdir(exist_ok=True)
    STUB_LOD = assemble_stubs()
    STUB = stub_costs()
    print("stand-in cost, JSR to return:", STUB)
    pcm = test_signal(30000)
    INTERNAL = test_signal(30000, hz=660)
    runs = [(tag, step, {**BASE_P, **p}, ch) for tag, step, p, ch in RUNS]
    if quick:
        runs = [r for r in runs if r[0] in QUICK]
    if only:
        runs = [r for r in runs if r[0] == only]
    all_ok = True
    if "--cycles" not in sys.argv:
        print("\n1. audio and state, simulator against the model")
        for tag, step, params, changes in runs:
            status, *_ = scenario(tag, pcm, step, params, changes)
            all_ok &= status == "OK"
            print(f"   {tag:15s} {status}", flush=True)

    print("\n2. cycles, own code + documented service worst case")
    worst_trig, worst = 0, (0, "", None)
    by_copy = {}
    for tag, step, params, changes in runs:
        _, cycles, services, t = scenario(tag, pcm, step, params, changes, fast=True)
        trig = cycles[0] + cycles[1] + 149 - STUB[9]
        for i in range(2, len(cycles)):
            reads = sum(SERVICE_MAX[sym](n) for sym, n in services[i])
            own = cycles[i] - sum(STUB[sym] for sym, _ in services[i])
            total = own + reads
            if i == 2:
                worst_trig = max(worst_trig, trig + total)
                by_copy[tag] = trig + total
            if total > worst[0]:
                worst = (total, f"{tag} block {i - 2}", (tag, step, params, changes, i - 2))
    print(f"   TRIG + first RENDER, at most {max(by_copy.values()) + OVERHEAD}")
    for tag, v in ():
        pass
    print(f"   worst block {worst[0]} ({worst[1]}); INIT + TRIG + first RENDER {worst_trig}")
    budget = max(worst[0], worst_trig)
    print(f"   + {OVERHEAD} firmware overhead = {budget + OVERHEAD}  (limit {LIMIT})")
    all_ok &= budget + OVERHEAD <= LIMIT

    print("\n3. code footprint of the worst block (instruction cache)")
    if worst[2]:
        n, words, sectors = footprint(worst[2])
        ok = sectors <= SECTORS_MAX
        all_ok &= ok
        print(f"   {worst[1]}: {n} instructions, {words} distinct program words, {sectors} cache sectors"
              f"{'' if ok else '  OVER ' + str(SECTORS_MAX)}")
    sys.exit(0 if all_ok else 1)
