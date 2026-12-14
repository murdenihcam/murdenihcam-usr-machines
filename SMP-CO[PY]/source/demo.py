#!/usr/bin/env python3
"""Render demo WAVs of SMP-CM from the bit-exact model.

  python demo.py in.wav outdir [seconds]

Each file plays a trig every 1.25 s (a fresh random draw for DEV1 / DEV2)."""
import os
import sys
import wave

import copy_model as model


def read_wav(path):
    with wave.open(path, "rb") as w:
        ch, width, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    assert width == 2, "16-bit WAV only"
    vals = [int.from_bytes(raw[i:i + 2], "little", signed=True) for i in range(0, len(raw), 2)]
    mono = [sum(vals[i:i + ch]) // ch for i in range(0, len(vals), ch)]
    return [(v << 8) & 0xFFFFFF for v in mono], rate


def write_wav(path, words):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(b"".join((model.s24(v) >> 8).to_bytes(2, "little", signed=True) for v in words))


def render(words, rate, params, seconds, trig_every=1.0, changes=()):
    info, read = model.sample_services(words, round(rate / 44100 * 65536))
    t = model.Track(3, 1)
    t.set_params(**params)
    out = []
    nb = int(seconds * 44100) // 32
    every = int(trig_every * 44100) // 32
    most = 0
    for b in range(nb):
        if b % every == 0:
            t.trig(info)
        for at, ch in changes:
            if b == at:
                params = {**params, **ch}
                t.set_params(**params)
        out += t.render(read)
    return out


DEMOS = [
    ("01_dev1_narrow_off", dict(mode=0, rnge=10, loop=0)),
    ("02_dev1_medium_off", dict(mode=0, rnge=50, loop=0)),
    ("03_dev1_wide_off", dict(mode=0, rnge=110, loop=0)),
    ("04_dev2_off", dict(mode=1, rnge=60, loop=0)),
    ("05_dev2_wide_off", dict(mode=1, rnge=120, loop=0)),
    ("06_harm_natural_off", dict(mode=2, rnge=64, loop=0)),
    ("07_harm_stretched_off", dict(mode=2, rnge=100, loop=0)),
    ("08_subh_default_off", dict(mode=3, rnge=64, loop=0)),
    ("09_expo_off", dict(mode=4, rnge=80, loop=0)),
    ("10_harm_loop_fwd_window", dict(mode=2, rnge=64, loop=1, strt=20, end=32)),
    ("11_harm_loop_rev_window", dict(mode=2, rnge=64, loop=2, strt=20, end=32)),
    ("12_harm_loop_bi_window", dict(mode=2, rnge=64, loop=3, strt=20, end=32)),
    ("13_dev1_rand_0", dict(mode=0, rnge=30, loop=0, rand=0)),
    ("14_dev1_rand_50", dict(mode=0, rnge=30, loop=0, rand=50)),
    ("15_dev1_rand_127", dict(mode=0, rnge=30, loop=0, rand=127)),
    ("16_dev1_bi_rand_90", dict(mode=0, rnge=40, loop=3, rand=90, strt=10, end=40)),
]


if __name__ == "__main__":
    words, rate = read_wav(sys.argv[1])
    outdir = sys.argv[2]
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    os.makedirs(outdir, exist_ok=True)
    for name, p in DEMOS:
        params = dict(ptch=64, smpl=1, mode=0, rnge=64, strt=0, end=25, loop=0, rand=0)   # the first ~0.8 s of the loop
        params.update(p)
        out = render(words, rate, params, seconds, trig_every=1.25)
        write_wav(os.path.join(outdir, name + ".wav"), out)
        print(name)
