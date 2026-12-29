"""Our own cheerful background tune for a kids short: ukulele, bells, soft bass, shaker. No outside material.

    python audio_tools/kids_tune.py <clip_dir> <seconds> [calm=32.1-34.2,...] [seed=1] [tune=roll]

Writes <clip_dir>/audio/music.wav (audio_tools/mix.py picks it up). `calm` spans drop to bells and a soft chord, for a
quiet moment of the story; the tune comes back after them. The last bar rings out. `tune` picks another melody of ours
(TUNES: own chords, own key, own speed); without it the first one, as in films 1 and 2.
"""
import os
import sys

import numpy as np
import soundfile as sf

SR, BPM = 48000, 112
BEAT = 60 / BPM
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(n):
    return 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


def pluck(f, d, rs, bright=0.5):
    """A plucked nylon string (Karplus-Strong), fractional delay by resampling."""
    n, p = int(d * SR), int(SR / f)
    buf = np.convolve(rs.uniform(-1, 1, p), np.ones(5) / 5, "same") * bright + np.sin(np.arange(p) * 2 * np.pi / p) * (1 - bright)
    m = int(n * (p * f / SR)) + 2 if p * f / SR > 1 else n + 2
    out, prev = np.zeros(m + p), 0.0
    out[:p] = buf
    for i in range(p, m + p, p):                       # one period at a time: a two-point mean with a little loss
        a = out[i - p:i]
        k = min(p, m + p - i)
        out[i:i + p][:k] = (0.996 * 0.5 * (a + np.roll(a, 1)))[:k]
    x = np.interp(np.arange(n) * (p * f / SR), np.arange(len(out)), out)
    t = np.arange(n) / SR
    return x * np.exp(-2.2 * t) * np.minimum(1, (n / SR - t) / 0.03)


def bell(f, d=1.1):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-4 * t) + 0.25 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-9 * t)
            + 0.08 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-16 * t)) * np.minimum(1, t / 0.002)


def bass(f, d):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-3 * t) * np.minimum(1, (d - t) / 0.04)


CH = {"C": ["C4", "E4", "G4", "C5"], "Am": ["A3", "E4", "A4", "C5"], "F": ["F3", "C4", "F4", "A4"],
      "G": ["G3", "D4", "G4", "B4"], "Em": ["E3", "B3", "E4", "G4"], "Dm": ["D3", "A3", "D4", "F4"]}
ROOT = {"C": ("C3", "G2"), "Am": ("A2", "E3"), "F": ("F2", "C3"), "G": ("G2", "D3"), "Em": ("E2", "B2"), "Dm": ("D3", "A2")}
A = [("C", "E5 . G5 . . E5 D5 ."), ("Em", "G5 . . . B4 . D5 ."), ("F", "C5 . A4 . . C5 F5 ."), ("G", "D5 . . . . . . ."),
     ("C", "E5 . G5 . . C6 G5 ."), ("Am", "E5 . . . A5 . E5 ."), ("Dm", "F5 . D5 . G5 . F5 ."), ("C", "E5 . . . . . . .")]
B = [("F", "A5 . . F5 . C5 . ."), ("G", "B5 . . G5 . D5 . ."), ("Em", "G5 . E5 . . B4 . ."), ("Am", "C5 . E5 . . . . ."),
     ("F", "A4 . C5 . F5 . A5 ."), ("G", "G5 . . . . D5 G5 ."), ("C", "E5 . C5 . . . . ."), ("G", "D5 . . . . . . .")]

# "roll" (film 3, the rolling cookie): F major, a little faster; short steps that tumble down, then climb back up in leaps
CH.update({"Bb": ["Bb2", "F3", "Bb3", "D4"], "C7": ["C3", "Bb3", "E4", "G4"]})
ROOT.update({"Bb": ("Bb2", "F2"), "C7": ("C3", "G2")})
NOTE["Bb"] = 10
RA = [("F", "C6 . A5 G5 F5 . . C5"), ("Bb", "D5 . F5 . Bb5 . . ."), ("C7", "G5 . E5 D5 C5 . . G4"), ("F", "A4 . C5 . F5 . . ."),
      ("F", "C6 . A5 G5 F5 . A5 ."), ("Dm", "D5 . F5 A5 . . D6 ."), ("C7", "C6 . Bb5 . G5 . E5 ."), ("F", "F5 . . . . . . .")]
RB = [("Dm", "D5 D5 . F5 . . A5 ."), ("Am", "E5 E5 . A5 . . C6 ."), ("Bb", "Bb5 . A5 . F5 . D5 ."), ("C7", "E5 . G5 . . . . ."),
      ("Dm", "F5 F5 . A5 . . D6 ."), ("Bb", "D6 . Bb5 . F5 . . ."), ("C7", "E5 . G5 . Bb5 . G5 ."), ("F", "A5 . F5 . . . . .")]
TUNES = {"": (A + B + A + B + A, 112, "C", "C6"), "roll": (RA + RB + RA + RB + RA, 126, "F", "F5")}


def main():
    global BEAT
    clip, secs = sys.argv[1], float(sys.argv[2])
    opts = dict(a.split("=") for a in sys.argv[3:])
    calm = [tuple(map(float, s.split("-"))) for s in opts.get("calm", "").split(",") if s]
    rs = np.random.RandomState(int(opts.get("seed", 1)))
    form, bpm, home, high = TUNES[opts.get("tune", "")]
    BEAT = 60 / bpm
    out = np.zeros(int((secs + 3) * SR))

    def put(x, t, g):
        t += rs.uniform(-0.006, 0.006)
        i = max(0, int(t * SR))
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n] * g
    bars = int(np.ceil(secs / (4 * BEAT)))
    for b in range(bars):
        t0 = b * 4 * BEAT
        ch, mel = form[b % len(form)]
        last = b == bars - 1 or t0 + 4 * BEAT > secs - 0.2
        if last:
            ch, mel = home, high + " . . . . . . ."
        quiet = any(a <= t0 + 2 * BEAT <= z for a, z in calm)
        for k, m in enumerate(mel.split()):
            if m != ".":
                put(bell(hz(m)), t0 + k * BEAT / 2 + (0.02 if k % 2 else 0), 0.16)
        if quiet or last:                                       # one soft rolled chord
            for j, n in enumerate(CH[ch]):
                put(pluck(hz(n), 2.0, rs, 0.25), t0 + j * 0.035, 0.22)
            put(bass(hz(ROOT[ch][0]), 1.6), t0, 0.3)
            if last:
                break
            continue
        full = b >= 1                                           # the first bar starts light
        for k, (up, g) in enumerate([(0, .30), (0, .0), (0, .20), (1, .14), (0, .26), (1, .12), (0, .20), (1, .15)]):   # ukulele strum
            if g:
                for j, n in enumerate(CH[ch][::-1] if up else CH[ch]):
                    put(pluck(hz(n), 0.5, rs, 0.45), t0 + k * BEAT / 2 + (0.03 if k % 2 else 0) + j * 0.011, g * 0.6)
        if full:
            put(bass(hz(ROOT[ch][0]), 0.6), t0, 0.42)
            put(bass(hz(ROOT[ch][1]), 0.6), t0 + 2 * BEAT, 0.36)
            for k in range(8):
                x = np.diff(rs.randn(int(0.05 * SR) + 1)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 70)
                put(x, t0 + k * BEAT / 2 + (0.03 if k % 2 else 0), 0.018 if k % 2 else 0.03)
    out = out[:int(secs * SR)]
    out[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
    out /= abs(out).max() / 0.7
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    sf.write(os.path.join(clip, "audio", "music.wav"), out.astype(np.float32), SR)
    print("%d bars, %.1f s -> %s/audio/music.wav" % (bars, secs, clip))


if __name__ == "__main__":
    main()
