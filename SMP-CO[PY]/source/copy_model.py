#!/usr/bin/env python3
"""Bit-exact model of copy_engine.inc (SMP-CM), for checking the DSP code and for
listening.  Mirrors the machine's integer arithmetic step by step; accumulators
are Python integers holding the 56-bit value (A1 = bits 47..24, A0 = bits 23..0)."""
import gen_tables as T

M24 = 0xFFFFFF
ONE = 0x7FFFFF
UNITY = 0x080000
MIN_SPEED = 0x004000
(P_PTCH, P_SMPL, P_MODE, P_RNGE, P_STRT, P_END, P_LOOP, P_RAND, S_BANK, S_SLOT, S_ACT, S_STEP, S_LO, S_HI,
 S_WIN, S_N, S_LOOP, S_SEED, S_HP, S_REV, S_SH, S_G, S_FSH, S_HALF, S_TS, S_P, T_REVI, T_RAT, S_LIVE) = range(1, 30)
T_RI, T_RF, T_NEG, T_RR, T_ACC, S_F, T_MODE, T_G0, T_ZERO, S_TL, S_WARM, T_W5, S_LEN = \
    30, 31, 32, 38, 39, 56, 57, 58, 59, 60, 61, 62, 63
NCOPY = 3
K06 = 0x07AE14
W20 = 0x19999A
R16 = 16                       # words per copy record
UW_SLOTS = 48
MIN_WIN = 64
SEED0 = 0x2A5B3D
NMAX = T.NMAX
STATE_Y = list(range(S_BANK, S_LIVE + 1)) + [S_F, S_TL, S_WARM, T_G0, S_LEN]
RECORD_WORDS = [0, 1, 2, 3, 4, 5, 6, 7, 8]


def s24(v):
    v &= M24
    return v - (1 << 24) if v & 0x800000 else v


def acc(word):                 # move word,a: into A1, sign-extended, A0 cleared
    return s24(word) << 24


def hi(a):                     # A1
    return (a >> 24) & M24


def lo(a):                     # A0
    return a & M24


def mpy(x, y):                 # fractional multiply: A = 2 * x * y
    return 2 * s24(x) * s24(y)


def lim(a):                    # move a,dest: saturate, take A1
    a = max(-(1 << 47), min((1 << 47) - 1, a))
    return hi(a)


class Track:
    def __init__(self, track=0, bank=-1):
        self.y = [0] * 64
        self.x = [0] * 64
        self.bank_id = bank
        self.init(track)

    def set_params(self, ptch=64, smpl=1, mode=0, rnge=64, strt=0, end=127, loop=0, rand=0, smpl_min=1):
        y = self.y
        y[P_PTCH] = round(ptch * 128)
        y[P_SMPL] = smpl - smpl_min
        y[P_MODE] = (0, 26, 52, 77, 103)[round(mode)]   # OPT2: fifths of the knob
        y[P_RNGE] = round(rnge * 128)
        y[P_STRT] = round(strt * 65536)
        y[P_END] = round(end * 65536)
        y[P_LOOP] = (0, 32, 64, 96)[round(loop)]        # OPT2: quarters of the knob
        y[P_RAND] = round(rand * 128)

    def init(self, track):
        self.y[S_ACT] = 0
        self.y[S_SEED] = (track + SEED0) & M24

    def rand(self):
        y = self.y
        a = mpy(y[S_SEED], 0x19660D) >> 1
        y[S_SEED] = hi(acc(lo(a)) + acc(0x6EF35F))
        return y[S_SEED]

    # ---- TRIG ----
    @staticmethod
    def exp2(a):
        """A = x in 1/256 semitones (A1) -> A = ratio Q19."""
        x = s24(hi(a))
        x = max(x, -72 * 256)
        x = min(x, 48 * 256 - 1)
        f = (x & 0xFF) << 15
        s = x >> 8
        e0, e1 = T.EXP2[s + 72], T.EXP2[s + 73]
        return acc(hi((e0 << 24) + mpy(f, e1 - e0)))

    def mode_ratio(self, mode):
        y = self.y
        rr = s24(y[T_RR])
        if mode <= 1:
            u = self.rand()
            a = mpy(u, rr) >> 1
            a += UNITY << 24
            b = abs(a)
            if b >= MIN_SPEED << 24:
                return a
            return acc(MIN_SPEED) if a >= 0 else -acc(MIN_SPEED)
        if mode == 4:
            y[T_ACC] = hi(acc(y[T_ACC]) + acc(rr))
            return self.exp2(acc(y[T_ACC]))
        k = rr >> 1
        total = min(s24(y[T_ACC]) + k, ONE)
        y[T_ACC] = total & M24
        if mode == 2:
            return acc(total)
        den = max(total, 0x8001)
        q = (0x8000 << 23) // den                     # DIVQ
        return -acc(q)

    def jitter(self, i, b):
        """RAND's chance p for copy i (record b): speed, start and end point."""
        y, x = self.y, self.x
        p = s24(y[S_P])
        if abs(s24(self.rand())) >= p:
            return
        f = hi(mpy(self.rand(), p))
        f = hi(mpy(f, K06))
        d = hi(mpy(f, y[T_RAT]))
        y[T_RAT] = (s24(y[T_RAT]) + s24(d)) & M24
        f = hi(mpy(self.rand(), p))
        lo_ = s24(y[S_LO]) + s24(hi(mpy(f, y[T_W5])))
        x[b + 5] = max(lo_, 0) & M24
        f = hi(mpy(self.rand(), p))
        hi_ = s24(y[S_HI]) + s24(hi(mpy(f, y[T_W5])))
        x[b + 7] = min(hi_, s24(y[S_LEN])) & M24
        if s24(x[b + 7]) - s24(x[b + 5]) < MIN_WIN:
            x[b + 5], x[b + 7] = y[S_LO], y[S_HI]

    def trig(self, info):
        y, x = self.y, self.x
        if self.bank_id >= 0:
            y[S_BANK], y[S_SLOT] = self.bank_id, y[P_SMPL]
        elif y[P_SMPL] < UW_SLOTS:
            y[S_BANK], y[S_SLOT] = 1, y[P_SMPL]
        else:
            y[S_BANK], y[S_SLOT] = 0, y[P_SMPL] - UW_SLOTS
        length, step = info(y[S_BANK], y[S_SLOT])
        if length == 0 or step == 0:
            y[S_ACT] = 0
            return
        y[S_STEP] = step
        y[S_LEN] = length

        def frame_at(frac):
            if frac >= 0x7F0000:
                return length
            return hi(mpy(length, frac))
        lo_, hi_ = frame_at(y[P_STRT]), frame_at(y[P_END])
        rev = 0
        if hi_ < lo_:
            lo_, hi_ = hi_, lo_
            rev = 1
        y[S_LO], y[S_HI], y[S_REV] = lo_, hi_, rev
        win = hi_ - lo_
        y[S_WIN] = win
        if win < MIN_WIN:
            y[S_ACT] = 0
            return
        ts = 19
        for thr, v in ((128, 18), (256, 17), (512, 16), (1024, 15)):
            if win >= thr:
                ts = v
        y[S_TS] = ts
        y[S_TL] = 1 << (23 - ts)
        n = NCOPY
        y[S_N] = y[S_LIVE] = n
        sh = T.TIER[n]
        y[S_SH] = sh
        y[S_G] = 1 << sh
        y[S_FSH] = 5 - sh
        y[S_F] = 1 << (5 - sh)
        y[S_HALF] = y[S_F] >> 1
        y[T_G0] = T.NORM[n]
        loop = s24(y[P_LOOP]) >> 5
        y[S_LOOP] = loop
        y[T_NEG] = rev ^ (1 if loop == 2 else 0)
        k = min(s24(y[P_RAND]) >> 7, 127)
        y[S_P] = (mpy(k, 66051) & M24) >> 1
        y[T_W5] = hi(mpy(win, W20))
        cand = abs(s24(self.rand())) < s24(y[S_P])
        bit = self.rand() & 1
        y[T_REVI] = 1 + bit if cand else 9
        mode = (5 * s24(y[P_MODE])) >> 7
        y[T_MODE] = mode
        y[T_RR] = T.PARAM[mode * 128 + (s24(y[P_RNGE]) >> 7)]
        y[T_ACC] = 0
        y[T_ZERO] = 1 if mode in (2, 3) else 0
        for i in range(n):
            b = R16 * i
            if i == 0 and not y[T_ZERO]:
                a = acc(UNITY)
            else:
                a = self.mode_ratio(mode)
            y[T_RAT] = hi(a)
            x[b + 5], x[b + 7] = y[S_LO], y[S_HI]
            if i:
                self.jitter(i, b)
            a = acc(y[T_RAT])
            if y[T_NEG]:
                a = -a
            if i == y[T_REVI]:
                a = -a
            x[b + 2] = hi(a)
            x[b] = (s24(x[b + 5]) if a >= 0 else s24(x[b + 7]) - 1) & M24
            x[b + 1] = 0
            x[b + 6] = 0
            x[b + 8] = (s24(x[b + 7]) - s24(x[b + 5])) & M24
            x[b + 4] = 1
            x[b + 3] = y[T_G0]
        y[S_HP] = 0
        y[S_ACT] = 1
        y[S_WARM] = 1

    # ---- RENDER ----
    def render(self, read):
        y, x = self.y, self.x
        if y[S_ACT] == 0:
            return [0] * 32
        if y[S_WARM]:
            y[S_WARM] = 0
            return [0] * 32
        r = (mpy(y[S_STEP], T.PITCH[y[P_PTCH] >> 7]) >> 13) << y[S_SH]
        ri, rf = hi(r), lo(r) >> 1
        out = [0] * 32
        hacc = [0] * 16
        sh, n = y[S_SH], y[S_N]
        g_, f_ = y[S_G], y[S_F]
        total = out if sh == 0 else hacc
        ci = 0
        while ci < n:
            cn = min(g_, n - ci)
            temp = [0] * 32
            for k in range(cn):
                self.copypos(R16 * (ci + k), k * f_, temp, ri, rf)
            pcm = read(y[S_BANK], y[S_SLOT], temp, cn * f_)
            if pcm is None:
                y[S_ACT] = 0
                return [0] * 32
            for k in range(cn):
                self.copymix(R16 * (ci + k), k * f_, pcm, total)
            ci += g_
        if sh == 1:
            prev = y[S_HP]
            for i in range(16):
                h = hacc[i]
                out[2 * i] = lim(mpy(prev, 0x400000) + mpy(h, 0x400000))
                out[2 * i + 1] = h
                prev = h
            y[S_HP] = prev
        elif sh == 2:
            prev = y[S_HP]
            for i in range(8):
                h = hacc[i]
                step = hi((acc(h) - acc(prev)) >> 2)
                b = acc(prev)
                for j in range(3):
                    b += acc(step)
                    out[4 * i + j] = lim(b)
                out[4 * i + 3] = h
                prev = h
            y[S_HP] = prev
        if y[S_LIVE] == 0:
            y[S_ACT] = 0
        return out

    def copypos(self, b, dest, temp, ri, rf):
        y, x = self.y, self.x
        ratio = x[b + 2]
        v = (mpy(ri, ratio) << 4) + (mpy(rf, ratio) >> 19)    # the step between this tier's positions
        pa = (s24(x[b]) << 24) + x[b + 1]
        pb = pa + v
        for j in range(y[S_HALF]):
            temp[dest + 2 * j] = hi(pa)
            temp[dest + 2 * j + 1] = hi(pb)
            pa += 2 * v
            pb += 2 * v
        x[b], x[b + 1] = hi(pa), lo(pa)
        rev = v < 0
        lo_, hi_, win = s24(x[b + 5]), s24(x[b + 7]), s24(x[b + 8])
        d = pa - (lo_ << 24) if rev else (hi_ << 24) - pa
        loop = y[S_LOOP]
        if d > 0:
            g = ONE if d >= y[S_TL] << 24 else lim(d << y[S_TS])
        else:
            g = 0
            if loop == 0:
                if x[b + 4]:
                    x[b + 4] = 0
                    y[S_LIVE] -= 1
            elif loop == 3:
                if d + (win << 24) < 0:
                    d = 0
                p = (lo_ << 24) - d if rev else (hi_ << 24) + d
                x[b], x[b + 1] = hi(p), lo(p)
                x[b + 2] = (-s24(x[b + 2])) & M24
            else:
                d += win << 24
                if d <= 0:
                    d = win << 24                      # far outside: restart at the far end
                p = (lo_ << 24) + d if rev else (hi_ << 24) - d
                x[b], x[b + 1] = hi(p), lo(p)
        x[b + 6] = hi(mpy(y[T_G0], g))

    def copymix(self, b, src, pcm, dest):
        y, x = self.y, self.x
        g0, g1 = x[b + 3], x[b + 6]
        x[b + 3] = g1
        step = hi((acc(g1) - acc(g0)) >> y[S_FSH])
        gg = acc(g0)
        for k in range(y[S_F]):
            gain = lim(gg)
            gg += acc(step)
            dest[k] = lim(acc(dest[k]) + mpy(pcm[src + k], gain))


def sample_services(pcm_words, step, internal_words=None):
    banks = {1: pcm_words, 0: pcm_words if internal_words is None else internal_words}

    def info(bank, slot):
        return len(pcm_words), step

    def read(bank, slot, positions, n):
        words = banks[bank]
        return [words[p] if k < n and 0 <= p < len(words) else 0
                for k, p in enumerate(s24(q) for q in positions)]
    return info, read
