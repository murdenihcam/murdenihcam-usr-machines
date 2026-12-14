#!/usr/bin/env python3
"""Behaviour of the bit-exact model against a float reference (SMP-CM v0.2).

A 441 Hz sine is played as three copies: the output spectrum is measured at the
frequencies the modes should produce; RAND is measured over many trigs (share of
changed copies, size of the changes, reversed copies); loops are checked for clicks.

python behaviour_test.py
"""
import math

import copy_model as model
import gen_tables as T

SR = 44100
F0 = 441.0
AMP = 0.5
N = 44100 * 2
SAMPLE = [round(AMP * math.sin(2 * math.pi * F0 * i / SR) * 0x7FFFFF) & 0xFFFFFF for i in range(N)]
INFO, READ = model.sample_services(SAMPLE, 0x10000)
R16 = model.R16


def new_track(params, track=3):
    t = model.Track(track, 1)
    t.set_params(**params)
    return t


def render(params, seconds=1.0, track=3):
    t = new_track(params, track)
    t.trig(INFO)
    out = []
    for _ in range(int(seconds * SR) // 32):
        out += t.render(READ)
    return [model.s24(v) / 0x800000 for v in out], t


def goertzel(x, f):
    w = 2 * math.pi * f / SR
    c = 2 * math.cos(w)
    s1 = s2 = 0.0
    for i, v in enumerate(x):
        h = 0.5 - 0.5 * math.cos(2 * math.pi * i / (len(x) - 1))
        s0 = v * h + c * s1 - s2
        s2, s1 = s1, s0
    re = s1 - s2 * math.cos(w)
    im = s2 * math.sin(w)
    return 2 * math.hypot(re, im) / (len(x) * 0.5)


def db(v):
    return 20 * math.log10(max(v, 1e-9))


def speeds_of(t):
    return [model.s24(t.x[R16 * i + 2]) / 2 ** 19 for i in range(3)]


def check_partials(name, params, tol_db=2.5):
    out, t = render(params, 0.6)
    sp = speeds_of(t)
    x = out[int(0.1 * SR):int(0.6 * SR)]
    want = AMP * T.NORM[3] / 0x7FFFFF
    print(f"{name}: speeds {[round(s, 3) for s in sp]}, peak {max(abs(v) for v in x):.2f}")
    ok = True
    for s in sp:
        f = F0 * abs(s)
        if f > 20000:
            continue
        got = goertzel(x, f)
        err = db(got) - db(want)
        flag = "" if abs(err) <= tol_db else "   <-- OFF"
        ok &= not flag
        print(f"    speed {s:7.3f} -> {f:8.1f} Hz: {db(got):6.1f} dB, expected {db(want):6.1f} dB ({err:+.1f}){flag}")
    return ok


def click_check(name, params, seconds=1.5):
    """Largest sample-to-sample step relative to what the loudest copy's pitch allows."""
    out, t = render(params, seconds)
    sp = speeds_of(t)
    fmax = max(abs(s) for s in sp) * F0
    allowed = 3 * AMP * T.NORM[3] / 0x7FFFFF * 2 * math.pi * fmax / SR * 1.3 + 0.01
    steps = [abs(out[i + 1] - out[i]) for i in range(64, len(out) - 1)]
    worst = max(steps)
    ok = worst <= allowed
    print(f"{name}: speeds {[round(s, 2) for s in sp]}, largest step {worst:.4f} (allowed {allowed:.4f})"
          f"{'' if ok else '   <-- CLICK'}")
    return ok


if __name__ == "__main__":
    allok = True
    base = dict(ptch=64, smpl=1, mode=2, rnge=64, strt=0, end=127, loop=1, rand=0)
    for mode, rn in ((2, 64), (3, 64), (3, 127), (0, 60), (1, 100), (4, 80)):
        allok &= check_partials(f"mode {mode} rnge {rn}", {**base, "mode": mode, "rnge": rn})

    print("\nRAND statistics over 300 trigs (copies 1 and 2; copy 0 never changes):")
    for rand in (0, 32, 64, 127):
        t = new_track({**base, "mode": 2, "rnge": 64, "strt": 20, "end": 60, "rand": rand})
        changed = rev = 0
        sp_dev, lo_dev, hi_dev = [], [], []
        copy0_ok = True
        for _ in range(300):
            t.trig(INFO)
            lo0, hi0 = t.y[model.S_LO], t.y[model.S_HI]
            win = hi0 - lo0
            for i in (1, 2):
                b = R16 * i
                spd = model.s24(t.x[b + 2]) / 2 ** 19
                nominal = i + 1.0
                lo_i, hi_i = model.s24(t.x[b + 5]), model.s24(t.x[b + 7])
                if spd < 0:
                    rev += 1
                if abs(abs(spd) - nominal) > 1e-4 or lo_i != lo0 or hi_i != hi0:
                    changed += 1
                sp_dev.append(abs(abs(spd) / nominal - 1))
                lo_dev.append(abs(lo_i - lo0) / win)
                hi_dev.append(abs(hi_i - hi0) / win)
            c0 = model.s24(t.x[2]) / 2 ** 19
            copy0_ok &= abs(c0 - 1.0) < 1e-4 and model.s24(t.x[5]) == lo0 and model.s24(t.x[7]) == hi0
        print(f"  RAND {rand:3d}: p={rand / 127:.2f}  copies changed {changed / 600:.2f}, trigs with a reversed copy"
              f" {rev / 300:.2f}, max speed change {max(sp_dev) * 100:.1f} %, max start move {max(lo_dev) * 100:.1f} %,"
              f" max end move {max(hi_dev) * 100:.1f} %, copy 0 untouched: {copy0_ok}")
        allok &= copy0_ok
        if rand == 0:
            allok &= changed == 0 and rev == 0
    print("\nLoop clicks (window 10..14 of 127, harmonic copies):")
    for loop in (1, 2, 3):
        for rn in (64, 90):
            allok &= click_check(f"  LOOP {loop} rnge {rn}", {**base, "loop": loop, "rnge": rn, "strt": 40, "end": 52})
    for loop in (1, 3):
        allok &= click_check(f"  LOOP {loop} rand 127 dev1", {**base, "mode": 0, "rnge": 40, "loop": loop, "strt": 40,
                                                                "end": 52, "rand": 127})
    print("\nALL OK" if allok else "\nSOME CHECKS OFF")
