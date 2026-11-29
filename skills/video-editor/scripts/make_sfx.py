#!/usr/bin/env python3
"""Synthesize a soft SFX kit (no samples, no licences needed). 48 kHz mono WAV, peak -6 dBFS.

Sounds: whoosh, pop, tick, grains, unlock, ding, zap, type, coin, thud, subdrop, riser, glitch,
shutter, buzz, swipe, sparkle.

Usage: python3 make_sfx.py --out edit/sfx [--seed 3]
"""
import argparse
import wave
from pathlib import Path

import numpy as np

SR = 48000


def save(out, name, x):
    x = np.asarray(x, dtype=np.float64)
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (-6 / 20)
    f = min(int(0.004 * SR), len(x) // 4)
    if f > 0:
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def t(d):
    return np.arange(int(d * SR)) / SR


def onepole_sweep(x, f0, f1):
    """One pole low pass whose cutoff glides from f0 to f1 (vectorised in blocks)."""
    y = np.zeros_like(x)
    s = 0.0
    n = len(x)
    block = 64
    for i in range(0, n, block):
        fc = f0 * (f1 / f0) ** (i / max(n - 1, 1))
        a = 1 - np.exp(-2 * np.pi * fc / SR)
        for j in range(i, min(i + block, n)):
            s += a * (x[j] - s)
            y[j] = s
    return y


def chirp(f, d):
    tt = t(d)
    freq = f(tt) if callable(f) else np.full_like(tt, f)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR), tt


def build(out, rng):
    # whoosh: noise through a rising then falling low pass, peak about 45% in
    d = 0.42; n = rng.standard_normal(int(d * SR)); h = len(n) // 2
    y = np.concatenate([onepole_sweep(n[:h], 300, 3500), onepole_sweep(n[h:], 3500, 400)])
    save(out, "whoosh", y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 2)

    # pop: short rising blip
    s, tt = chirp(lambda x: 520 + 600 * x / x[-1], 0.09)
    save(out, "pop", s * np.exp(-tt * 45))

    # tick: tiny click
    s, tt = chirp(2200, 0.03); save(out, "tick", s * np.exp(-tt * 220))

    # grains: accelerating ticks, a row of things appearing
    y = np.zeros(int(0.5 * SR)); k = 0.0
    for i in range(14):
        k += 0.05 * (0.86 ** i); idx = int(k * SR)
        c, ct = chirp(1800 + 60 * i, 0.02); c *= np.exp(-ct * 250)
        y[idx: idx + len(c)] += c[: max(0, len(y) - idx)]
    save(out, "grains", y)

    # unlock: two step rising chime
    a, at = chirp(880, 0.12); b, bt = chirp(1318.5, 0.5); b2, _ = chirp(2637, 0.5)
    save(out, "unlock", np.concatenate([a * np.exp(-at * 18), (b + 0.4 * b2) * np.exp(-bt * 7)]))

    # ding: soft two tone chime
    a, tt = chirp(1318.5, 0.9); b, _ = chirp(1975.5, 0.9)
    save(out, "ding", (a + 0.6 * b) * np.exp(-tt * 5.5))

    # zap: fast rising chirp
    s, tt = chirp(lambda x: 300 * 8 ** (x / x[-1]), 0.22)
    save(out, "zap", s * np.exp(-tt * 9) * (1 - np.exp(-tt * 200)))

    # type: burst of soft key clicks
    y = np.zeros(int(0.7 * SR))
    for k in range(9):
        idx = int((0.03 + k * 0.075 + rng.uniform(-0.01, 0.01)) * SR)
        c = rng.standard_normal(int(0.012 * SR)) * np.exp(-t(0.012) * 400)
        y[idx: idx + len(c)] += c * rng.uniform(0.6, 1.0)
    save(out, "type", y)

    # coin: bright metallic ching
    tt = t(0.7)
    ring = sum(amp * np.sin(2 * np.pi * f * tt) for f, amp in [(2093, 1), (2637, .7), (3136, .5), (4186, .3)])
    lead, lt = chirp(1568, 0.06)
    save(out, "coin", np.concatenate([lead * np.exp(-lt * 40), ring * np.exp(-tt * 6)]))

    # thud: low muted hit
    s, tt = chirp(lambda x: 110 * np.exp(-x * 4), 0.35); save(out, "thud", s * np.exp(-tt * 12))

    # subdrop: deep falling sine for the hook's first hit
    s, tt = chirp(lambda x: 90 * np.exp(-x * 2.2) + 28, 1.2)
    save(out, "subdrop", s * np.exp(-tt * 2.6) * (1 - np.exp(-tt * 80)))

    # riser: noise and tone swelling up over 1.6 s, ends at its peak (place its end on the reveal)
    d = 1.6; tt = t(d); n = rng.standard_normal(len(tt))
    tone, _ = chirp(lambda x: 200 * 6 ** (x / x[-1]), d)
    env = (tt / d) ** 2.2
    save(out, "riser", (onepole_sweep(n, 400, 6000) * 0.8 + tone * 0.35) * env)

    # glitch: chopped digital stutter
    y = np.zeros(int(0.35 * SR)); pos = 0
    while pos < len(y) - 200:
        L = int(rng.uniform(0.008, 0.03) * SR)
        f = rng.choice([400, 800, 1600, 3200])
        seg = np.sign(np.sin(2 * np.pi * f * t(L / SR))) * rng.uniform(0.3, 1.0)
        y[pos: pos + L] = seg[: len(y) - pos]
        pos += L + int(rng.uniform(0, 0.01) * SR)
    save(out, "glitch", y * np.exp(-t(0.35) * 3))

    # shutter: camera click pair
    y = np.zeros(int(0.18 * SR))
    for off in (0.0, 0.07):
        c = rng.standard_normal(int(0.02 * SR)) * np.exp(-t(0.02) * 300)
        i0 = int(off * SR); y[i0: i0 + len(c)] += c
    save(out, "shutter", y)

    # buzz: wrong answer
    s, tt = chirp(140, 0.45)
    save(out, "buzz", np.sign(s) * 0.6 * np.exp(-tt * 2) * (1 - np.exp(-tt * 60)))

    # swipe: short airy swish for small UI moves
    d = 0.18; n = rng.standard_normal(int(d * SR))
    save(out, "swipe", onepole_sweep(n, 1200, 5000) * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 3)

    # sparkle: tiny high bells for a highlight
    y = np.zeros(int(0.6 * SR))
    for k, f in enumerate([2637, 3136, 3951, 4699]):
        c, ct = chirp(f, 0.35); i0 = int(k * 0.06 * SR)
        y[i0: i0 + len(c)] += c * np.exp(-ct * 12) * (0.9 ** k)
    save(out, "sparkle", y)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="edit/sfx")
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    build(out, np.random.default_rng(a.seed))
    print("sfx written to", out, ":", " ".join(sorted(p.stem for p in out.glob("*.wav"))))


if __name__ == "__main__":
    main()
