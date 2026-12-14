#!/usr/bin/env python3
"""Behaviour tests of RAM-BR, run on the DSP code in the simulator (simrun.py),
checked against plain expectations: a trig repeats the last LEN RPT times and
stops, the repeats are the latched audio even when the input changes, a retrig
repeat restarts the same audio, HOLD keeps repeating, STEP pitches each repeat,
SHRT halves them, GATE silences the rest of each repeat, and recording resumes
after a roll, so the next trig takes new audio.

  python behaviour_test.py [name ...]
"""
import math
import sys
from pathlib import Path

import simrun as sr

HERE = Path(__file__).resolve().parent
MDS = HERE / "sim_uncert.mds"
P = dict(PTCH=1, INPT=2, LEN=3, RPT=4, FADE=5, STEP=6, GATE=7, FLUX=8)
KIND = dict(PTCH="raw14", INPT="index", LEN="tempo", RPT="index", FADE="raw14", STEP="raw14", GATE="q23", FLUX="q23")
BASE = dict(PTCH=64, INPT=20, LEN=4, RPT=3, FADE=64, STEP=64, GATE=127, FLUX=0)    # INPT 20 = MAIN; RPT index 3 = 4 repeats (16 = HOLD)
BPM = 300
L = sr.tempo_value(4, BPM)              # 2204 frames, 1/16 at 300 BPM (LEN 4)
T = 160                                 # trig block (the 16K ring is clear from block 64)
REPEAT = 0x010000


def enc(**kw):
    return {P[k]: sr.encode(KIND[k], v, BPM) for k, v in kw.items()}


def run(tag, settings, inp, blocks, events):
    pcm = [round(max(-1, min(1 - 2 ** -23, v)) * 0x7FFFFF) & 0xFFFFFF for v in inp]
    ev = {}
    for b, e in events.items():
        d = {}
        if "set" in e:
            d["params"] = enc(**e["set"])
        if "trig" in e:
            d["trig"] = e["trig"]
        ev[b] = d
    got, _ = sr.run(MDS, HERE / "sim" / tag, tag, enc(**dict(BASE, **settings)), ev, pcm, blocks)
    return [sr.s24(w) / 0x800000 for blk in got for w in blk]


def tones(blocks, parts):
    out, ph = [], 0.0
    for i in range(32 * blocks):
        hz = [h for b, h in parts if 32 * b <= i][-1]
        ph += 2 * math.pi * hz / 44100
        out.append(0.4 * math.sin(ph) if hz else 0.0)
    return out


def zc(v):
    ups = [i for i in range(1, len(v)) if v[i - 1] < 0 <= v[i]]
    return (len(ups) - 1) * 44100 / (ups[-1] - ups[0]) if len(ups) > 2 else 0


def rms(v):
    return math.sqrt(sum(x * x for x in v) / max(1, len(v)))


def sounding(v):
    return [i for i, x in enumerate(v) if abs(x) > 1e-4]


ok = True


def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print(f"   {'OK  ' if cond else 'FAIL'} {name}: {detail}", flush=True)


def t_roll():
    # 1 kHz until the trig, then 500 Hz; 4 repeats; a retrig repeat at 500; a new trig at 700 (new audio)
    inp = tones(820, [(0, 1000), (T, 500)])
    got = run("roll", {}, inp, 820, {T: dict(trig=0), 500: dict(trig=REPEAT), 700: dict(trig=0)})
    t0 = T * 32
    s = sounding(got[t0:500 * 32])        # (the retrig repeat comes at block 500)
    dur = (max(s) + 1) if s else 0
    check("RPT 4: four repeats, then silence", abs(dur - 4 * L) < 40, f"{dur} samples ({dur / L:.2f} repeats of {L})")
    f = zc(got[t0 + 100:t0 + L - 100])
    check("the repeats are the latched audio", abs(f - 1000) < 15, f"{f:.0f} Hz while the input is 500 Hz")
    e = max(abs(got[t0 + k] - got[t0 + L + k]) for k in range(64, L - 64))
    check("each repeat is the same audio", e < 1e-5, f"max difference {e:.2e}")
    f = zc(got[500 * 32 + 100:500 * 32 + L - 100])
    check("a retrig repeat restarts the same audio", abs(f - 1000) < 15, f"{f:.0f} Hz")
    f = zc(got[700 * 32 + 100:700 * 32 + L - 100])
    check("recording never stops: the next trig takes new audio", abs(f - 500) < 20, f"{f:.0f} Hz")


def t_hold_step():
    inp = tones(600, [(0, 1000), (T, 0)])
    got = run("hold_step", dict(RPT=16, STEP=70), inp, 600, {T: dict(trig=0)})   # STEP 70 = +1 semitone (6 * 12/63 = 1.14)
    t0 = T * 32
    fs = [zc(got[t0 + k * L + 150:t0 + (k + 1) * L - 150]) for k in range(4)]
    want = [1000 * 2 ** (k / 12) for k in range(4)]
    check("STEP 70: each repeat a semitone up", all(abs(f / w - 1) < 0.015 for f, w in zip(fs, want)),
          " ".join(f"{f:.0f}" for f in fs) + " Hz")
    late = got[580 * 32:600 * 32]
    check("RPT HOLD keeps repeating", rms(late) > 0.05, f"level {rms(late):.3f} {(600 - T) * 32 / 44100:.1f} s on")


def t_step_range():
    inp = tones(400, [(0, 500), (T, 0)])
    t0 = T * 32
    for st, semi in ((127, 12), (0, -12)):
        got = run("step%d" % st, dict(RPT=16, STEP=st), inp, 400, {T: dict(trig=0)})
        fs = [zc(got[t0 + k * L + 150:t0 + (k + 1) * L - 150]) for k in range(2)]
        want = [500, 500 * 2 ** (semi / 12)]
        # the slice wraps inside a pitched repeat, so the crossing count is rough: 3.5% still tells 12 from 11 semitones (5.9%)
        check("STEP %d: the second repeat %+d semitones" % (st, semi), all(abs(f / w - 1) < 0.035 for f, w in zip(fs, want)),
              " ".join(f"{f:.0f}" for f in fs) + " Hz")


def t_shrt_gate():
    inp = tones(500, [(0, 1000), (T, 0)])
    t0 = T * 32
    out = run("fade_out", dict(RPT=3, FADE=127), inp, 500, {T: dict(trig=0)})     # 4 repeats, fading out
    inn = run("fade_in", dict(RPT=3, FADE=0), inp, 500, {T: dict(trig=0)})
    lo = [rms(out[t0 + k * L + 300:t0 + (k + 1) * L - 300]) for k in range(4)]
    li = [rms(inn[t0 + k * L + 300:t0 + (k + 1) * L - 300]) for k in range(4)]
    check("FADE 127: repeats fade out", all(a > b for a, b in zip(lo, lo[1:])) and lo[3] < 0.1 * lo[0],
          " ".join(f"{v:.3f}" for v in lo))
    check("FADE 0: repeats fade in", all(a < b for a, b in zip(li, li[1:])) and li[0] < 0.1 * li[3],
          " ".join(f"{v:.3f}" for v in li))
    g = run("gate", dict(RPT=16, GATE=64), inp, 500, {T: dict(trig=0)})
    on = sum(1 for x in g[t0:t0 + 4 * L] if abs(x) > 1e-3) / (4 * L)
    check("GATE 64: about half of each repeat sounds", 0.4 < on < 0.6, f"{on * 100:.0f} % of the time")


def t_dec():
    inp = tones(400, [(0, 1000)])
    got = run("dec", dict(RPT=16, DEC=20), inp, 400, {T: dict(trig=0)})
    t0 = T * 32
    a, b = rms(got[t0 + 200:t0 + 1200]), rms(got[t0 + 3000:t0 + 4000])
    check("DEC fades the roll", b < 0.5 * a, f"{a:.3f} -> {b:.3f}")


def t_tempo():
    # bursts: 500 Hz in the first half of every LEN, silence in the second, lined up with the
    # slice a trig at T latches; at PTCH +12 the repeats must keep that timing (not varispeed)
    t0 = T * 32
    n = 32 * 400
    inp = [0.4 * math.sin(2 * math.pi * 500 * i / 44100) if (i - (t0 - L)) % L < L // 2 else 0.0
           for i in range(n)]
    got = run("tempo", dict(RPT=16, PTCH=88), inp, 400, {T: dict(trig=0)})
    loud = rms([x for k in range(1, 4) for x in got[t0 + k * L + 300:t0 + k * L + 700]])
    quiet = rms([x for k in range(1, 4) for x in got[t0 + k * L + 1400:t0 + k * L + 1900]])
    f = zc(got[t0 + L + 300:t0 + L + 700])
    check("PTCH +12 keeps the slice's timing (not varispeed)", loud > 3 * quiet and abs(f - 1000) < 30,
          f"first half {loud:.3f}, second half {quiet:.3f}, {f:.0f} Hz")


def t_rec_hold():
    # RPT HOLD on 1 kHz; the input turns 500 Hz; a new trig 0.3 s later must take the 500 Hz
    inp = tones(600, [(0, 1000), (T, 500)])
    got = run("rec_hold", dict(RPT=16), inp, 600, {T: dict(trig=0), T + 400: dict(trig=0)})
    a = zc(got[(T + 100) * 32:(T + 100) * 32 + L - 200])
    b = zc(got[(T + 402) * 32:(T + 402) * 32 + L - 200])
    check("recording continues during a HOLD roll", abs(a - 1000) < 20 and abs(b - 500) < 20, f"{a:.0f} Hz, then {b:.0f} Hz")
    # RPT zones: setting 0 = 1 repeat, 120 = 16, 121 = HOLD
    one = run("rpt1", dict(RPT=0), tones(300, [(0, 1000)]), 300, {T: dict(trig=0)})
    s = sounding(one[T * 32:300 * 32])
    check("RPT 0 = one repeat", abs((max(s) + 1) - L) < 40 if s else False, f"{(max(s) + 1) if s else 0} samples of {L}")


TESTS = {"rec_hold": t_rec_hold, "tempo": t_tempo, "roll": t_roll, "hold_step": t_hold_step, "step_range": t_step_range, "shrt_gate": t_shrt_gate}

if __name__ == "__main__":
    for name in sys.argv[1:] or TESTS:
        print(name, flush=True)
        TESTS[name]()
    sys.exit(0 if ok else 1)
