#!/usr/bin/env python3
"""Synthesize an original dramatic news-style background score (no samples, no copyrighted music).
Usage: python3 make_bgm.py scenes.json OUT.wav
Reads scene 'seconds' and optional 'energy' (0..1) per scene, builds a ~96 BPM A-minor cinematic bed:
pads, sub bass, kick/snare/hats, taiko hits, arpeggio, risers and impacts at section starts, final hit.
"""
import json, sys, numpy as np
from scipy.signal import fftconvolve
sc = json.load(open(sys.argv[1], encoding="utf-8"))["scenes"]
sr = 44100; rng = np.random.default_rng(7)
dur = [float(s.get("seconds", 8)) for s in sc]; T = sum(dur) + 3.0   # 3s tail
n = int(T * sr); t = np.arange(n) / sr
# energy timeline
b = np.cumsum([0] + dur); mid = (b[:-1] + b[1:]) / 2
en = [float(s.get("energy", 0.6)) for s in sc]
energy = np.interp(t, np.r_[0, mid, T], np.r_[en[0], en, en[-1]])
energy = np.convolve(energy, np.ones(sr) / sr, mode="same")
bpm = 96; beat = 60 / bpm; bar = 4 * beat
def hz(m): return 440 * 2 ** ((m - 69) / 12)
prog = [(33, [57, 60, 64]), (29, [53, 57, 60]), (36, [60, 64, 67]), (31, [55, 59, 62])]  # Am F C G (root, triad)
L = np.zeros(n); R = np.zeros(n)
def add(sig, start, pan=0.0, g=1.0):
    i = int(start * sr)
    if i >= n: return
    j = min(n, i + len(sig)); seg = sig[: j - i] * g
    L[i:j] += seg * (1 - max(0, pan)); R[i:j] += seg * (1 + min(0, pan))
def saw(f, d, harm=10):
    tt = np.arange(int(d * sr)) / sr; y = np.zeros_like(tt)
    for k in range(1, harm + 1): y += np.sin(2 * np.pi * f * k * tt) / k
    return y
nb = int(T / bar) + 1
for bi in range(nb):
    st = bi * bar; root, tri = prog[bi % 4]; e = energy[min(n - 1, int(st * sr))]
    d = bar + 0.8
    pad = np.zeros(int(d * sr))
    for m in tri:
        for det in (-0.07, 0.07):
            pad += saw(hz(m - 12) * 2 ** (det / 12), d, 8)
    pad /= 14
    ee = np.minimum(1, np.arange(len(pad)) / (0.5 * sr)) * np.minimum(1, (len(pad) - np.arange(len(pad))) / (0.8 * sr))
    add(pad * ee, st, 0, 0.20 + 0.15 * e)
    # sub bass eighths
    for k in range(8):
        tt = np.arange(int(0.34 * sr)) / sr
        add(np.sin(2 * np.pi * hz(root) * tt) * np.exp(-5 * tt), st + k * beat / 2, 0, (0.30 + 0.30 * e) * (1.0 if k % 2 == 0 else 0.55))
    # drums
    for k in range(4):
        tk = st + k * beat; ee_ = energy[min(n - 1, int(tk * sr))]
        if k in (0, 2) or ee_ > 0.75:
            tt = np.arange(int(0.35 * sr)) / sr; f = 45 + 90 * np.exp(-30 * tt)
            add(np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-9 * tt), tk, 0, 0.9 if k == 0 else 0.65)
        if k in (1, 3) and ee_ > 0.5:
            tt = np.arange(int(0.22 * sr)) / sr; nz = rng.standard_normal(len(tt)); nz = np.diff(nz, prepend=0)
            add((nz * np.exp(-16 * tt) + 0.5 * np.sin(2 * np.pi * 190 * tt) * np.exp(-25 * tt)), tk, 0, 0.35 * ee_)
        if ee_ > 0.55:
            for h in range(2):
                tt = np.arange(int(0.06 * sr)) / sr; nz = np.diff(rng.standard_normal(len(tt)), n=2, prepend=[0, 0])
                add(nz * np.exp(-60 * tt), tk + h * beat / 2, 0.3 if h else -0.3, 0.16 * ee_)
        if k == 0 and bi % 2 == 0 and ee_ > 0.4:   # taiko-like low hit
            tt = np.arange(int(0.9 * sr)) / sr; f = 70 + 40 * np.exp(-12 * tt)
            add(np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-4 * tt), tk, 0, 0.55)
    # arpeggio when energetic
    if e > 0.62:
        notes = [tri[0], tri[1], tri[2], tri[1] + 12, tri[2], tri[1], tri[0] + 12, tri[1]]
        for k, m in enumerate(notes):
            tt = np.arange(int(0.45 * sr)) / sr
            y = (np.sin(2 * np.pi * hz(m) * tt) + 0.4 * np.sin(2 * np.pi * hz(m) * 2 * tt)) * np.exp(-7 * tt)
            add(y, st + k * beat / 2, (-1) ** k * 0.5, 0.17 * e)
def impact(at, g=1.0):
    tt = np.arange(int(2.6 * sr)) / sr
    boom = np.sin(2 * np.pi * (38 + 30 * np.exp(-3 * tt)) * tt) * np.exp(-1.6 * tt)
    nz = np.diff(rng.standard_normal(len(tt)), prepend=0) * np.exp(-3.2 * tt) * 0.5
    add(boom * 1.1 + nz, at, 0, 0.9 * g)
def riser(end, length=2.4):
    tt = np.arange(int(length * sr)) / sr; nz = rng.standard_normal(len(tt))
    k = np.exp(-np.arange(1, 40) / 6.0); nz = np.convolve(nz, np.r_[1, -k[:2] * 0.9], mode="same")
    sweep = np.sin(2 * np.pi * (200 + 1800 * (tt / length) ** 2) * tt)
    add((nz * 0.5 + sweep * 0.35) * (tt / length) ** 2.2, end - length, 0, 0.5)
impact(0.0, 0.9)
sections = sorted(set([b[i] for i in (1, 2, 3) if i < len(b) - 1] + [b[-2]]))
for sct in sections:
    riser(sct); impact(sct, 0.8)
impact(b[-1] - 2.0, 1.0)
for i_, s_ in enumerate(sc):
    for h_ in s_.get("hits", []): impact(b[i_] + float(h_) * float(s_.get("stretch", 1)), 0.7)
# reverb
ir = np.exp(-np.arange(int(1.8 * sr)) / (0.45 * sr)) * rng.standard_normal(int(1.8 * sr)); ir[:50] = 0
wl = fftconvolve(L, ir)[:n]; wr = fftconvolve(R, ir[::-1] * 1.0)[:n]
L2 = L + 0.10 * wl / (np.abs(wl).max() + 1e-9) * np.abs(L).max()
R2 = R + 0.10 * wr / (np.abs(wr).max() + 1e-9) * np.abs(R).max()
out = np.stack([L2, R2], 1); out /= np.abs(out).max() / 0.89
fade = np.minimum(1, (T - t) / 2.0) ** 1.5; out *= fade[:, None]
import wave
pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print("bgm", sys.argv[2], round(T, 1), "s")
