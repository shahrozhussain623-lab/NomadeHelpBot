#!/usr/bin/env python3
"""Compose an ORIGINAL background bed (no samples, no licence, no credit needed): calm suspense feel.
usage: compose_bed.py out.wav --dur 47 [--seed 1] [--bpm 92] [--key D] [--mood suspense|warm|comedy]
Change seed/key/bpm for every video so each reel gets its own track. Level is even from start to end."""
import argparse, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--dur", type=float, default=47); p.add_argument("--seed", type=int, default=1)
p.add_argument("--bpm", type=float, default=92); p.add_argument("--key", default="D"); p.add_argument("--mood", default="suspense"); a = p.parse_args()
rng = np.random.default_rng(a.seed); N = int((a.dur + 3) * SR); beat = 60 / a.bpm
root = 50 + {"C": -2, "D": 0, "E": 2, "F": 3, "G": 5, "A": -5, "B": -3}[a.key]            # MIDI, around D3
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
PROG = {"suspense": [[(0, 3, 7), (-4, 0, 3), (5, 8, 12), (7, 11, 14)], [(0, 3, 7), (3, 7, 10), (-4, 0, 3), (7, 10, 14)], [(0, 3, 7), (5, 8, 12), (-4, 0, 3), (-2, 2, 5)]],
        "comedy": [[(0, 4, 7), (-3, 0, 4), (2, 5, 9), (-5, -1, 2)], [(0, 4, 7), (0, 4, 7), (5, 9, 12), (-5, -1, 2)]],
        "warm": [[(0, 4, 7), (-3, 0, 4), (5, 9, 12), (7, 11, 14)], [(0, 4, 7), (7, 11, 14), (-3, 0, 4), (5, 9, 12)]]}[a.mood]
prog = PROG[rng.integers(len(PROG))]
PAT = [[0, 1, 2, 1, 3, 2, 1, 2], [0, 2, 1, 2, 3, 1, 2, 1], [0, 1, 2, 3, 2, 1, 2, 1], [2, 1, 0, 1, 3, 1, 2, 1]]; pat = PAT[rng.integers(len(PAT))]
L, R = np.zeros(N), np.zeros(N)
def put(sig, t, pan=0., g=1.):
    i = max(0, int(t * SR)); n = min(len(sig), N - i)
    if n > 0: L[i:i + n] += sig[:n] * g * np.sqrt((1 - pan) / 2); R[i:i + n] += sig[:n] * g * np.sqrt((1 + pan) / 2)
def pluck(m, d=1.1):                                                    # soft marimba / kalimba
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-4.2 * t) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-16 * t) + .12 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-7 * t)
    return y * np.minimum(1, t / .004)
def bass(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m); y = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)
    return y * np.minimum(1, t / .012) * np.exp(-2.4 * t)
def pad(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m); y = sum(((t * f * k + ph) % 1) * 2 - 1 for k, ph in ((1, .1), (1.004, .5), (.996, .8)))
    e = np.minimum(1, t / 1.1) * np.minimum(1, (d - t) / 1.1); y = sosfilt(butter(2, 850, fs=SR, output="sos"), y); return y * np.clip(e, 0, 1)
def tick():
    t = np.arange(int(.05 * SR)) / SR; return sosfilt(butter(2, 5200, "high", fs=SR, output="sos"), rng.standard_normal(len(t))) * np.exp(-85 * t)
bar = 4 * beat; nb = int(np.ceil((a.dur + 1) / bar))
def pizz(m, d=.42):                                                     # plucked strings, short and dry (comedy)
    f = hz(m); n = int(d * SR); k = max(2, int(SR / f)); b = rng.uniform(-1, 1, k); b = np.convolve(b, np.ones(5) / 5, "same"); o = np.zeros(n)
    for i in range(0, n, k): o[i:i + k] = b[:len(o[i:i + k])]; b = .5 * (b + np.roll(b, 1)) * .988
    return o * np.exp(-7.5 * np.arange(n) / SR) * 1.5
def block():
    t = np.arange(int(.07 * SR)) / SR; return np.sin(2 * np.pi * 1150 * t) * np.exp(-70 * t)
if a.mood == "comedy":                                                  # tip-toe oom-pah with a cheeky tune
    TUNE = [[0, None, 1, None, 2, 1, None, None], [2, None, 2, 3, None, 1, None, None], [0, 1, 2, None, 3, None, 2, None], [3, None, 2, None, 1, None, None, None]]; tu = [TUNE[i] for i in rng.permutation(4)]
    for b in range(nb):
        ch = prog[b % 4]; t0 = b * bar; notes = [ch[0], ch[1], ch[2], ch[0] + 12]
        for q in (0, 2): put(pizz(root - 12 + (ch[0] if q == 0 else ch[2] - 12), .5), t0 + q * beat, 0, .62)
        for q in (1, 3):
            for m in ch: put(pizz(root + m, .25), t0 + q * beat, .25, .20)
        for e, i in enumerate(tu[b % 4]):
            if i is not None: put(pizz(root + 12 + notes[i], .35), t0 + e * beat / 2, -.25, .46); put(pluck(root + 24 + notes[i], .3), t0 + e * beat / 2, -.1, .07)
        put(block(), t0 + 1.5 * beat, .4, .10); put(block(), t0 + 3.5 * beat, .4, .10)
    nb = 0
for b in range(nb):
    ch = prog[b % 4]; t0 = b * bar; notes = [ch[0], ch[1], ch[2], ch[0] + 12]
    for m in ch: put(pad(root + m, bar + 1.1), t0, 0, .075)
    for q in range(4): put(bass(root - 12 + (ch[0] if ch[0] < 6 else ch[0] - 12), beat * .95), t0 + q * beat, 0, .13 if q in (0, 2) else .085)
    for e in range(8):
        if b % 4 == 3 and e == 7: continue                              # a small breath every 4 bars
        put(pluck(root + 12 + notes[pat[e]]), t0 + e * beat / 2 + rng.uniform(-.004, .004), .35 if e % 2 else -.35, .30 * (1 if e % 4 == 0 else .78))
    for e in range(8): put(tick(), t0 + (e + .5) * beat / 2, .2, .030)
n = int(1.6 * SR); ir = rng.standard_normal((2, n)) * np.exp(-3.6 * np.arange(n) / SR); ir = sosfilt(butter(2, 3800, fs=SR, output="sos"), ir); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
L, R = (x + .30 * fftconvolve(x, i)[:N] for x, i in ((L, ir[0]), (R, ir[1])))
y = np.stack([L, R], 1)[:int(a.dur * SR)]; y = np.tanh(y / np.abs(y).max() * 1.3) ; y *= 10 ** (-4 / 20) / np.abs(y).max()
with wave.open(a.out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
print("ok", a.out, "prog", prog, "pattern", pat)
