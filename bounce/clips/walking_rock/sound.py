"""Sound of film 4: makes our own effects, our own tune, and the effect list the normal render reads.

    python bounce/clips/walking_rock/sound.py

Writes assets/sfx/f4_*.wav (made here from numbers, no outside material; the friends' laughs and gasps are cut from takes/snd),
sfx_extra.json (steps, hops and landings come from foley.py by themselves) and audio/music.flac (mix.py picks it up).
Every time below is the time of the picture's contact, worked out from plan.json's acts (rock_duru.py) and grey5. A sound with
gain 0 is switched OFF on purpose (none at the moment).
"""
import glob
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

CLIP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(CLIP)))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import kids_tune as K  # noqa: E402

SR, LIB = 48000, os.path.join(ROOT, "assets", "sfx")
rs = np.random.RandomState(4)
N = lambda d: int(round(d * SR))                                                  # noqa: E731
T = lambda d: np.arange(N(d)) / SR                                                # noqa: E731


def band(x, lo, hi, order=2):
    if lo and hi:
        return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
    return sosfilt(butter(order, hi or lo, "low" if hi else "high", fs=SR, output="sos"), x)


def add(out, x, t, g=1.0):
    i = N(t)
    n = min(len(x), len(out) - i)
    if n > 0:
        out[i:i + n] += g * x[:n]


def modes(fs, decays, gains, d, drop=0.0):
    t = T(d)
    out = np.zeros(len(t))
    for f, q, g in zip(fs, decays, gains):
        out += g * np.sin(2 * np.pi * f * (t + drop * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / q)
    return out * np.minimum(1, t / 0.0015)


def room(x, d=0.35, wet=0.18, lo=250, hi=2600):
    """a little air behind it, so that it does not sound glued on"""
    r = band(rs.randn(N(d)), lo, hi) * np.exp(-T(d) / (d / 5))
    r /= np.sqrt((r ** 2).sum())
    n = len(x) + len(r)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)
    return np.pad(x, (0, len(r))) + wet * y


def save(name, x, peak=0.9, fade=0.02, fade_in=0.0):
    x = np.array(x, float)
    x = sosfiltfilt(butter(2, 45, "high", fs=SR, output="sos"), x)
    f = min(len(x) // 2, N(fade))
    x[-f:] *= np.linspace(1, 0, f)
    if fade_in:
        x[:N(fade_in)] *= np.linspace(0, 1, N(fade_in))
    sf.write(os.path.join(LIB, "f4_%s.wav" % name), (x / abs(x).max() * peak).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ stone, earth, drum, breath: all from numbers
def scrape(env, dark=1.0):
    """stone turning on earth: thousands of grains, each rings a very short stone tone; they come in small jerks"""
    n = len(env)
    e = np.clip(env, 0, None)
    jerk = 0.35 + 0.65 * np.clip(np.interp(np.arange(n), np.arange(0, n + 700, 700), rs.rand(len(np.arange(0, n + 700, 700)))) * 1.6 - 0.3, 0, 1)
    hit = (rs.rand(n) < 0.022 * e * jerk) * rs.lognormal(0, 0.7, n) * rs.choice([-1, 1], n)
    out = np.zeros(n)
    for f, q, g in ((260, .010, .9), (430, .008, 1.0), (720, .006, .8), (1150, .004, .55), (1900, .003, .30), (3100, .002, .14)):
        k = np.sin(2 * np.pi * f * dark * T(.05)) * np.exp(-T(.05) / q)
        out += g * np.convolve(hit, k)[:n]
    return out * np.sqrt(e) + 0.10 * band(rs.randn(n), 180, 900) * e * jerk


def wiggle(dur, beat, tail=0.12):
    """one push of stone on earth for every half swing of rock_duru.wiggle, in the picture's own rhythm"""
    t = T(dur + tail)
    k = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.8
    return scrape(k * np.abs(np.cos(2 * np.pi * t / beat)) ** 1.5)             # loudest while it moves fastest: through the middle


def pebbles(n, spread, first=0.0, size=1.0):
    out = np.zeros(N(first + spread + 0.5))
    for i in range(n):
        t0, g, f = first + spread * rs.beta(1.1, 2.2), rs.uniform(.35, 1), rs.uniform(1100, 3000) / size
        gap = rs.uniform(.05, .10)
        for b in range(rs.randint(1, 4)):                                       # a small stone jumps two or three times
            x = modes([f, f * 1.53, f * 2.41], [.010, .007, .004], [1, .6, .35], .05) + 0.25 * band(rs.randn(N(.05)), 900, 4200) * np.exp(-T(.05) / .004)
            add(out, x, t0, g * .55 ** b)
            t0, gap = t0 + gap, gap * .62
    return out


def earth(d, lo=140, hi=1500, q=0.07):
    """a lump of earth meets the grass: dull, with a crumbly edge"""
    t = T(d)
    x = band(rs.randn(len(t)), lo, hi) * np.exp(-t / q) * np.minimum(1, t / .003)
    return x / abs(x).max() + 0.7 * modes([95, 150, 235], [.06, .045, .03], [1, .8, .5], d) + 0.5 * scrape(np.exp(-t / (1.7 * q)))


def drum(f, d, decay, drop, stick, body):
    """a small wooden drum with a skin: the skin's own overtones, a short knock, the hollow shell"""
    x = modes(f * np.array([1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.6]), decay * np.array([1, .75, .55, .5, .4, .35, .25]), [1, .62, .45, .30, .26, .2, .12], d, drop)
    x += stick * band(rs.randn(N(d)), 700, 3200) * np.exp(-T(d) / .006) + body * modes([f * 2.5, f * 3.9], [.03, .02], [1, .5], d)
    return x


def snore(d_in, d_out, pause=0.03, flut=34, amp_in=1.0):
    """a sleepy breath: the soft palate flutters on the way in, a breathy puff with a tiny whistle on the way out"""
    a, b = N(d_in), N(d_out)
    n = a + N(pause) + b
    src, t, k = np.zeros(n), 0.0, 0
    while t < d_in:
        u = t / d_in
        g = amp_in * np.sin(np.pi * u ** 0.8) ** 0.8 * rs.uniform(.75, 1.1)
        m = N(.022)
        add(src, (rs.randn(m) * .55 + np.sin(2 * np.pi * 115 * T(.022))) * np.exp(-T(.022) / .006), t, g)
        t += 1 / (flut * (0.85 + 0.4 * u) * rs.uniform(.92, 1.08))
    src[:a] += .05 * rs.randn(a) * np.sin(np.pi * np.arange(a) / a) * amp_in
    y = sum(g * band(src, f * .8, f * 1.25, 1) for f, g in ((230, 1.0), (520, 1.0), (1050, .55), (2100, .18)))
    if b:
        u = np.arange(b) / b
        puff = band(rs.randn(b), 350, 1500) * np.sin(np.pi * u ** .6) ** 1.3
        wh = np.sin(2 * np.pi * np.cumsum(980 - 260 * u + 14 * np.sin(2 * np.pi * 6 * u * d_out)) / SR) * np.sin(np.pi * u) ** 2
        y[a + N(pause):][:b] += abs(y).max() * (.30 * puff / abs(puff).max() + .10 * wh)
    return y


def breeze(d):
    n = N(d)
    slow = lambda s: np.interp(np.arange(n) / SR, np.arange(0, d + s, s), rs.rand(len(np.arange(0, d + s, s))))      # noqa: E731
    w = np.convolve(.35 + .65 * slow(2.3), np.hanning(N(1.0)) / np.hanning(N(1.0)).sum(), "same")
    return band(rs.randn(n), 120, 420, 2) * w + .05 * band(rs.randn(n), 900, 2200, 3) * w ** 2       # leaves only when it blows; nothing high: no hiss


def make():
    save("wiggle_a", wiggle(1.35, .54))
    save("wiggle_b", wiggle(1.15, .46))
    save("wiggle_c", wiggle(1.45, .48))
    e = T(.75)
    save("rise", scrape(np.sin(np.pi * np.clip(e / .68, 0, 1)) ** .7, .85) + .0)
    save("pebbles_few", pebbles(5, .5))
    save("pebbles_many", pebbles(16, .7))
    save("drum_tap", room(drum(172, .5, .11, .30, .55, .35)), fade=.1)
    save("drum_hand", room(drum(150, .5, .10, .25, .16, .25)), fade=.1)
    save("drum_down", room(drum(140, .35, .05, .1, .25, .7), wet=.1), fade=.08)
    b = drum(84, 1.3, .30, 1.3, .30, .30) + .95 * drum(168, 1.3, .20, .6, 0, .2)
    save("drum_boom", room(np.tanh(1.6 * b / abs(b).max()), .8, .22, 120, 1800), fade=.4)
    t = T(.16)
    p = np.sin(2 * np.pi * np.cumsum(330 + 620 * np.clip(t / .06, 0, 1) ** 1.4) / SR) * np.exp(-t / .032) * np.minimum(1, t / .002)
    save("pop", room(p + .35 * band(rs.randn(len(t)), 500, 2500) * np.exp(-t / .010), .25, .15), fade=.05)
    save("lump", earth(.40))
    save("lump_small", earth(.28, 220, 2200, .045))
    save("stomp", earth(.36, 110, 900, .055) + .5 * modes([74, 118], [.09, .07], [1, .8], .36))
    save("crumble", scrape(np.exp(-T(.9) / .28) * np.minimum(1, T(.9) / .03)) + .5 * pebbles(9, .6)[:N(.9)] * .8)
    s = T(1.12)
    save("shake", scrape((.25 + .75 * np.abs(np.sin(2 * np.pi * s / .66))) * np.sin(np.pi * np.clip(s / 1.1, 0, 1)) ** .5, 1.15))
    save("snore_far", snore(.42, 0, 0, 36))
    save("snore_one", snore(.30, .24, .02))
    save("snore_two", snore(.36, .42, .03, 31))
    save("snore_deep", snore(.52, .36, .04, 30))
    save("breeze", breeze(20.0), fade=3.0, fade_in=3.0)


# ------------------------------------------------------------------ our tune: a slow turtle's walk, G major, 100 beats a minute
# The bars are laid so that a beat falls on every one of Duru's steps in the last ride (47.084 and every 0.6 s): the band plays with the music.
K.CH.update({"D": ["D3", "A3", "D4", "F#4"], "Bm": ["B2", "F#3", "B3", "D4"]})
K.ROOT.update({"D": ("D3", "A2"), "Bm": ("B2", "F#2")})
BEAT, BAR0, SECS = 0.6, 47.084 - 20 * 2.4, 50.965
MA = [("G", "D5 . B4 C5 D5 . . G4"), ("Em", "B4 . . E5 D5 . B4 ."), ("C", "E5 . C5 . G5 . E5 ."), ("D", "F#5 . . A4 D5 . . ."),
      ("G", "B4 D5 . G5 . . D5 ."), ("Am", "C5 . E5 . . A4 C5 ."), ("D", "D5 . E5 F#5 . A5 . ."), ("G", "G5 . . . . . . .")]
TIP = [("Em", "E5 . . B4 . . G4 ."), ("Am", "A4 . . C5 . . E5 ."), ("Em", "G4 . B4 . . E5 . ."), ("D", "F#4 . . A4 . . . .")]
# bar: style. full = strum, bass, shaker; run = the same, busier; tip = tiptoe, single plucks; calm = bells and one soft chord
STYLE = {0: "full", 1: "full", 2: "full", 3: "full", 4: "tip", 5: "tip", 6: "full", 7: "tip", 8: "tip", 9: "tip", 10: "tip", 11: "tip",
         12: "run", 13: "run", 14: "tip", 15: "calm", 16: "calm", 17: "full", 18: "calm", 19: "calm", 20: "full", 21: "end"}
MEL = {0: MA[0], 1: MA[2], 2: MA[3], 3: MA[1], 4: TIP[1], 5: TIP[2], 6: MA[4], 7: TIP[3], 8: TIP[0], 9: TIP[1], 10: TIP[2], 11: TIP[3],
       12: MA[1], 13: MA[5], 14: TIP[0], 15: MA[0], 16: MA[2], 17: MA[6], 18: MA[1], 19: MA[5], 20: MA[4], 21: MA[7]}
# loudness over time, dB (straight lines between the points). The hush: Shh, the snore, "do rocks snore?"
CURVE = [(0, 0), (.7, 0), (.9, -3), (2.5, -2), (2.8, 0), (7.6, 0), (8.0, -3), (12.9, -3), (13.3, 0), (15.80, 0), (15.90, -16), (16.7, -9), (18.9, -9), (19.6, -26), (25.0, -26), (25.6, -5), (27.0, -1),
         (28.4, 0), (32.9, 0), (33.2, -14), (34.35, -14), (34.8, -3), (39.6, -3), (40.2, 0), (42.3, 0), (42.6, -3), (46.6, -3), (47.0, 1), (SECS, 1)]


def tune():
    out, r = np.zeros(N(SECS + 4)), np.random.RandomState(9)

    def put(x, t, g):
        t += r.uniform(-.005, .005)
        if t < 0:
            x, t = x[N(-t):], 0.0
        add(out, x, t, g)
    for b in range(22):
        t0, st, (ch, mel) = BAR0 + 4 * BEAT * b, STYLE[b], MEL[b]
        half = BEAT / 2
        for k, m in enumerate(mel.split()):
            if m != "." and t0 + k * half > -.05:
                if st == "tip":
                    put(K.pluck(K.hz(m), .35, r, .35), t0 + k * half, .42)
                else:
                    put(K.bell(K.hz(m)), t0 + k * half, .16 if st != "calm" else .13)
                    put(K.pluck(K.hz(m) / 2, .6, r, .3), t0 + k * half, .12)
        if st in ("calm", "end"):
            for j, n in enumerate(K.CH[ch]):
                put(K.pluck(K.hz(n), 2.2, r, .25), t0 + j * .04, .22)
            put(K.bass(K.hz(K.ROOT[ch][0]), 1.6), t0, .30)
            continue
        if st == "tip":
            put(K.bass(K.hz(K.ROOT[ch][0]), .28), t0, .32)
            put(K.bass(K.hz(K.ROOT[ch][1]), .28), t0 + 2 * BEAT, .26)
            continue
        for k, (up, g) in enumerate([(0, .26), (0, 0), (0, .20), (1, .13), (0, .24), (1, .10), (0, .20), (1, .14)]):
            if st == "run":
                g = max(g, .15)
            if g and t0 + k * half > -.02:
                for j, n in enumerate(K.CH[ch][::-1] if up else K.CH[ch]):
                    put(K.pluck(K.hz(n), .5, r, .45), t0 + k * half + j * .011, g * .6)
        for k, w, g in ((0, 0, .42), (4, 1, .36)) + (((2, 1, .24), (6, 0, .24)) if st == "run" else ()):
            if t0 + k * half > -.02:
                put(K.bass(K.hz(K.ROOT[ch][w]), .55), t0 + k * half, g)
        for k in range(8):
            if t0 + k * half > 0:
                put(np.diff(r.randn(N(.05) + 1)) * np.exp(-T(.05) * 70), t0 + k * half, .014 if k % 2 else .024)
    out = out[:N(SECS)]
    out[-N(.4):] *= np.linspace(1, 0, N(.4))
    out *= 10 ** (np.interp(np.arange(len(out)) / SR, *zip(*CURVE)) / 20)
    os.makedirs(os.path.join(CLIP, "audio"), exist_ok=True)
    sf.write(os.path.join(CLIP, "audio", "music.flac"), (out / abs(out).max() * .7).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ the friends without words: cut from takes/snd (from, to in seconds)
VOICES = {"gasp_sori": ("snd/gasp_sori_32.wav", .33, .72, .01, .06), "gasp_sori2": ("snd/gasp_sori_31.wav", .27, .67, .01, .06),
          "gasp_pado": ("snd/gasp_pado_11.wav", .17, .50, .01, .06), "gasp_pado2": ("snd/gasp_pado_12.wav", .17, .46, .01, .06),
          "laugh_sori": ("snd/laugh_sori_21.wav", .41, 1.40, .01, .15), "laugh_pado": ("snd/giggle_pado_31.wav", .17, 1.10, .01, .08),
          "laugh_duru": ("snd/laugh_duru_31.wav", .10, 1.20, .02, .10), "giggle_sori": ("snd/giggle_sori_31.wav", .54, .97, .01, .04),
          "giggle_pado": ("snd/giggle_pado_12.wav", .73, 1.36, .01, .04), "yawn_duru": ("mix/14y_duru_3.wav", 1.74, 2.36, .12, .10)}


def voices():
    for name, (take, a, z, fi, fo) in VOICES.items():
        x, r = sf.read(os.path.join(CLIP, "takes", take))
        x = resample_poly(x, SR, r)[N(a):N(z)]
        if name == "yawn_duru":                                   # the fades of the clip the CEO approved: a rounder start, a softer end
            x[:N(fi)] *= np.sin(np.linspace(0, np.pi / 2, N(fi))) ** 2
            x[-N(.08):] *= np.linspace(1, 0, N(.08))
            fi = 0
        save(name, x, fade=fo, fade_in=fi)


# ------------------------------------------------------------------ the effect list: [time, name, gain (1 = 5 dB over the voice's mean level), length]
def effects():
    L = []

    def at(t, *q):
        for name, g, *d in q:
            L.append([round(t, 3), name, g] + d)
    for t in (0.0, 17.0, 34.0):                                   # soft wind, one long breath into the next
        at(t, ("f4_breeze", .09))
    for t, g, d in ((2.35, .07, 1.2), (7.05, .09, 1.0), (12.80, .07, .8), (18.95, .09, .75), (33.45, .08, 1.0), (35.92, .07, .6), (38.72, .07, .7), (46.95, .07, .5)):
        at(t, ("bird", g, d))                                     # robins, in the gaps between the words
    # 1-3: up on the rock
    at(.917, ("f4_lump_small", .20)), at(.96, ("f4_pebbles_few", .05))
    at(6.25, ("f4_lump_small", .28)), at(6.29, ("f4_pebbles_few", .10)), at(6.724, ("f4_lump_small", .14))
    at(7.76, ("f4_drum_down", .45))
    # 4: the first wiggle, and two gasps when it stops
    at(7.958, ("f4_wiggle_a", .62)), at(8.95, ("f4_pebbles_few", .14))
    at(9.74, ("f4_gasp_sori", .36)), at(9.82, ("f4_gasp_pado", .34))
    # 6-7: two taps, the wiggle, BOOM, small stones
    for t in (13.857, 14.237):
        at(t, ("f4_drum_tap", .48)), at(t + .01, ("f4_drum_hand", .30))
    at(14.958, ("f4_wiggle_b", .55, .9))
    at(15.918, ("f4_drum_boom", 1.15)), at(15.93, ("f4_lump", .30)), at(16.0, ("f4_pebbles_many", .32)), at(16.17, ("cloth", .10))
    # 8-10: down into the grass, listen, a sleepy breath from the rock
    at(20.75, ("f4_lump_small", .10)), at(20.833, ("f4_lump_small", .10))
    at(21.13, ("f4_snore_far", .36))
    at(21.625, ("f4_snore_one", .46)), at(22.185, ("f4_snore_two", .48))
    at(23.99, ("f4_snore_one", .36))
    # 11-12: three wiggles, it stands up, feet
    at(25.291, ("f4_wiggle_c", .62)), at(26.75, ("f4_pebbles_few", .12))
    at(26.921, ("f4_rise", .55)), at(27.50, ("f4_stomp", .34)), at(27.56, ("f4_pebbles_few", .16))
    at(27.70, ("f4_gasp_sori2", .34)), at(27.78, ("f4_gasp_pado2", .34))
    # the rock walks: every footfall, and the drum rattles on top of it
    for t, g in ((29.287, .36), (29.767, .13), (30.247, .13), (30.727, .15), (31.207, .17), (31.659, .55), (31.989, .55), (32.329, .58), (32.664, .42), (33.0, .38)):
        at(t, ("f4_stomp", g))
        if t > 31.5:
            at(t, ("step_grass", round(g * .45, 2))), at(t + .27, ("f4_drum_down", round(g * .2, 2)))
    at(33.379, ("f4_snore_deep", .34))
    # 15: pop, the pieces land where their dust goes up, his two front feet
    at(34.40, ("f4_pop", .50)), at(34.43, ("f4_crumble", .26))
    at(34.688, ("f4_lump_small", .24)), at(34.848, ("f4_lump", .28)), at(35.048, ("f4_lump", .30)), at(35.08, ("f4_pebbles_few", .12))
    at(34.70, ("f4_gasp_pado2", .10))
    at(35.198, ("f4_stomp", .18)), at(35.578, ("f4_stomp", .18))
    at(35.84, ("f4_yawn_duru", .40))                             # approved by the CEO (2026-12-29): after "head!", over before "Good morning"
    # 17: he shakes like a wet dog, the cover slides off left and right, the drum hops and lands, all three laugh
    at(40.0, ("f4_shake", .30)), at(40.30, ("cloth", .12)), at(40.42, ("f4_crumble", .24)), at(40.82, ("f4_crumble", .24))
    at(41.0, ("f4_lump", .30)), at(41.047, ("f4_drum_down", .45)), at(41.05, ("f4_lump_small", .22))
    at(41.34, ("f4_lump", .28)), at(41.38, ("f4_lump_small", .20)), at(41.42, ("f4_pebbles_few", .12))
    at(41.24, ("f4_laugh_sori", .60)), at(41.36, ("f4_laugh_pado", .50)), at(41.30, ("f4_laugh_duru", .36))
    # 19: both land on the shell, his slow steps, the band plays on them
    at(47.512, ("f4_lump_small", .26)), at(47.612, ("f4_lump_small", .22))
    for t in (47.684, 48.284, 48.884):
        at(t, ("f4_stomp", .20), ("step_grass", .12), ("f4_drum_tap", .30)), at(t + .01, ("f4_drum_hand", .20))
        if t < 48.7:
            at(t + .30, ("f4_drum_hand", .24))
    at(48.73, ("f4_giggle_pado", .22, .5))
    # 20: the last laugh, after the last word
    at(50.42, ("f4_giggle_sori", .55)), at(50.46, ("f4_laugh_pado", .45, .48))
    json.dump(sorted(L, key=lambda e: e[0]), open(os.path.join(CLIP, "sfx_extra.json"), "w"))
    return L


if __name__ == "__main__":
    make(), voices(), tune()
    miss = {e[1] for e in effects() if not glob.glob(os.path.join(LIB, e[1] + ".wav")) + glob.glob(os.path.join(LIB, e[1] + "_[0-9]*.wav"))}
    print("done", "MISSING %s" % miss if miss else "")
