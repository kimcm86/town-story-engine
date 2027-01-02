"""Sound of film 6: makes our own effects, our own tune, and the effect list the normal render reads.

    python bounce/clips/sparkly_footprints/sound.py            (again after every change of voices or animation)

Writes assets/sfx/f6_*.wav (worked out here from numbers; the snow steps have a model of snow by earshot, sfx_src/, and a little of our library's real carpet step; the
friends' wordless sounds are cut from audio/vo_sounds.wav), sfx_extra.json, sfx.json, sound_events.tsv (what hangs on which picture)
and audio/music.flac (mix.py picks it up).
Times: a row of effects() names a picture event of picture_events.tsv, ev(shot, "part of its text", which one), or a spoken word, w(line, word).
Only steps and contacts that are in no list stand here as film seconds: STEPS, read off the grey film's bakes (feet touch the snow).
Every step is in STEPS, so story_render.py must not add its own grass steps: sound_options.json says {"foley": false}.
Mix with SFX_PHONE=1 MUSIC_DB=12 (inside the clip folder: python ../../../audio_tools/mix.py 48.792), then check with audio_tools/sfx_phone.py <clip>.
The level column is dB against the voice as a phone plays it (sfx_phone.py explains it). Where nobody speaks the mastering lifts a sound by about 3 to 5 dB: the
rows of such moments (opening bells, lonely steps) are set that much lower.
The film's little tune is its bells: G B D ask in shot 1 (one beat of the waltz apart), the tree answers G B D G, the last print rings the high G.
"""
import csv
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
rs = np.random.RandomState(6)
N = lambda d: int(round(d * SR))                                                  # noqa: E731
T = lambda d: np.arange(N(d)) / SR                                                # noqa: E731

TM = json.load(open(os.path.join(CLIP, "timings.json"), encoding="utf8"))
SECS = TM["duration"]
_lines = json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"]
LINES = [[] if ln.get("off") else ln["text"].split() for ln in _lines]
if sum(map(len, LINES)) != len(TM["words"]):
    sys.exit("voice_lines.json and timings.json do not have the same words")
W0 = np.cumsum([0] + [len(q) for q in LINES])
NUM = [int(str(ln.get("id", ln.get("n", i + 1))).lstrip("0")) for i, ln in enumerate(_lines)]
w = lambda n, k=0: TM["times"][W0[NUM.index(n)] + k][0]                            # noqa: E731
EV = [(float(r["time_s"]), int(r["shot"]), r["picture event"]) for r in csv.DictReader(open(os.path.join(CLIP, "picture_events.tsv"), encoding="utf8"), delimiter="\t")]


def ev(shot, text, which=0):
    q = [t for t, s, x in EV if s == shot and text in x]
    if len(q) <= which:
        sys.exit("picture_events.tsv has no '%s' number %d in shot %d" % (text, which + 1, shot))
    return q[which]


def band(x, lo, hi, order=2):
    if lo and hi:
        return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
    return sosfilt(butter(order, hi or lo, "low" if hi else "high", fs=SR, output="sos"), x)


def add(out, x, t, g=1.0):
    i = N(t)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(out) - i)
    if n > 0:
        out[i:i + n] += g * x[:n]


def room(x, d=0.35, wet=0.16, lo=250, hi=3000):
    r = band(rs.randn(N(d)), lo, hi) * np.exp(-T(d) / (d / 5))
    r /= np.sqrt((r ** 2).sum())
    n = len(x) + len(r)
    return np.pad(x, (0, len(r))) + wet * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)


def save(name, x, peak=0.9, fade=0.02, fade_in=0.0):
    x = sosfiltfilt(butter(2, 45, "high", fs=SR, output="sos"), np.array(x, float))
    f = min(len(x) // 2, N(fade))
    x[-f:] *= np.linspace(1, 0, f)
    if fade_in:
        x[:N(fade_in)] *= np.linspace(0, 1, N(fade_in))
    sf.write(os.path.join(LIB, "f6_%s.wav" % name), (x / abs(x).max() * peak).astype(np.float32), SR, subtype="PCM_16")


def env(d, points):
    return np.interp(T(d), *zip(*points))


# ------------------------------------------------------------------ bells
def handbell(note, d=1.6, warm=1.0):
    """a small brass hand bell: its note, the twelfth above, a few weaker high partials, each split in two that beat slowly; a felt clapper, no hard tick"""
    f = K.hz(note) if isinstance(note, str) else note
    t = T(d)
    x = np.zeros(len(t))
    for r, a, dec in ((1, 1, .50), (2.0, .16, .34), (3.0, .42, .26), (4.17, .13, .15), (5.43, .09, .10), (6.8, .04, .06)):
        if f * r < 9000:
            a = a * warm ** -(r > 1)
            x += a * np.exp(-t / (dec * (1000 / f) ** .3)) * (.6 * np.sin(2 * np.pi * f * r * t) + .4 * np.sin(2 * np.pi * f * r * 1.0022 * t + .7))
    c = band(rs.randn(len(t)), 1500, 5000) * np.exp(-t / .004)
    x = x * np.minimum(1, t / .0025) + .10 * c / abs(c).max() * np.minimum(1, t / .0008)
    return room(x, .7, .12, 500, 5000)


def ting(note, d=.55):
    """one sparkle: a very small, soft bell"""
    f, t = K.hz(note), T(d)
    return room((np.sin(2 * np.pi * f * t) * np.exp(-t / .13) + .28 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / .05)) * np.minimum(1, t / .003), .4, .18, 800, 6000)


GLIT = [K.hz(v) for v in ("B6", "D7", "E7", "G7", "A7", "B7", "D8")]


def grain(f, dec):
    z = T(.16)
    return np.sin(2 * np.pi * f * z) * np.exp(-z / dec) * np.minimum(1, z / .0015)


def trickle(points, rate=55, sand=.16):
    """glitter runs out of a small hole: hundreds of tiny soft glass grains with a little fine sand between. points: [(seconds, 0..1)]"""
    d = points[-1][0]
    x = np.zeros(N(d + .2))
    amt = lambda t: np.interp(t, *zip(*points))                                   # noqa: E731
    for t in np.sort(rs.uniform(0, d, int(rate * d))):
        add(x, grain(GLIT[rs.randint(0, 7)] * rs.uniform(.985, 1.015), rs.uniform(.010, .035)), t, amt(t) * rs.lognormal(-.6, .45))
    for t in np.sort(rs.uniform(0, d, int(5 * rate * d))):                          # the sand
        q = T(.010)
        add(x, rs.randn(len(q)) * np.exp(-q / .002), t, sand * amt(t) * rs.lognormal(-.8, .5))
    return room(band(x, 900, 6500), .3, .16, 900, 6000)


def burst(n, d, notes=(2, 7)):
    """a pinch of glitter: a loose handful of grains that thins out"""
    x = np.zeros(N(d + .2))
    for t in np.sort(rs.beta(1, 2.2, n) * d):
        add(x, grain(GLIT[rs.randint(*notes)], rs.uniform(.02, .05)), t, .4 + .6 * rs.rand())
    return room(x, .4, .2, 900, 6000)


# ------------------------------------------------------------------ snow
def src(name):
    """a raw sound of sfx_src/ (earshot's own synthesis, see LICENSES.md; the commands that made them stand there)"""
    x, r = sf.read(os.path.join(CLIP, "sfx_src", name + ".wav"))
    x = x if x.ndim == 1 else x.mean(1)
    return resample_poly(x, SR, r) if r != SR else x


def slower(x, k):
    """played k times slower: longer and deeper"""
    return np.interp(np.arange(0, len(x) - 1, 1 / k), np.arange(len(x)), x)


SOFT = os.environ.get("SNOW", "A")                                               # A: a soft press with fine grains; B: nearly only powder


def soften(x, rise=.045, lo=320, hi=2600):
    """the CEO, 2027-01-02: the steps thudded ("퍽퍽"). So: nothing low, nothing sharp, single hard grains pressed down, and the sound swells in"""
    x = band(band(x, lo, None, 2), None, hi, 2)
    e = np.sqrt(np.convolve(x ** 2, np.ones(N(.006)) / N(.006), "same")) + .05 * abs(x).max()
    x = x / e ** .6
    t = np.arange(len(x)) / SR
    return x / abs(x).max() * np.sin(np.pi / 2 * np.minimum(1, t / rise)) ** 2 * np.exp(-np.maximum(0, t - rise) / (.30 * len(x) / SR))


def crunch(size, i, k=1.0, weight=.5):
    """a foot presses fresh snow: the modelled snow step (hundreds of ice grains that give way), softened. weight 0 (Lolo) .. 1 (Moko) makes it
    a little slower and darker, never a thud"""
    x = slower(src("snow_%s_%d" % (size, i % 4 + 1)), k * 1.15)
    hi = 2900 - 900 * weight
    x = soften(x, .04 + .02 * weight, 320, hi)
    if SOFT == "B":
        r = np.random.RandomState(100 + i)                                        # its own numbers: the other sounds stay as they were
        p = soften(r.randn(len(x)), .06 + .02 * weight, 320, hi * .8)
        x = .25 * x + p
    return x


def puff(d=.5, size=1.0):
    """loose snow is pushed aside: a soft pillow of air that swells and sinks, powder that settles. No hard edge anywhere"""
    t = T(d)
    a = band(rs.randn(len(t)), 220 / size, 1500 / size, 1) * np.minimum(1, t / (.035 * size)) ** 1.5 * np.exp(-t / (.085 * size))
    x = .8 * band(a / abs(a).max(), 250, None)                                   # no low thump under it (CEO, 2027-01-02)
    for s in rs.uniform(.03, d - .03, int(160 * d)):
        q = T(.008)
        add(x, np.sin(2 * np.pi * np.exp(rs.uniform(6.9, 8.4)) * q) * np.exp(-q / .0013), s, .32 * np.exp(-s / .2) * rs.rand() ** 1.5)
    return room(x, .25, .08)


# ------------------------------------------------------------------ air, leaves, wings
def leaves(points, rate=8000):
    """leaves brush against each other: thousands of tiny dry ticks of every size, in little gusts"""
    d = points[-1][0]
    n = N(d + .05)
    x, t = np.zeros(n), np.arange(n) / SR
    e = np.interp(t, *zip(*points)) * (.15 + np.interp(t * 10, np.arange(int(d * 10) + 9), rs.rand(int(d * 10) + 9) ** 2))
    k = rs.randint(0, n, int(rate * d))
    np.add.at(x, k, rs.choice([-1, 1], len(k)) * np.minimum(rs.rand(len(k)) ** -.4, 12) * e[k])
    y, b = band(x, 1000, 5000, 1), band(rs.randn(n), 1000, 5000, 1) * e
    return y / np.sqrt((y ** 2).mean()) + .5 * b / np.sqrt((b ** 2).mean())


def glide(d):
    """wide wings let the air carry them: a soft broad breath that opens, sinks with him and closes. One slow flutter in it"""
    u = T(d) / d
    n = rs.randn(N(d))
    k = np.sin(np.pi * u ** .8) ** 1.3
    hi = band(n, 900, 2300) * (1 - u) ** .8 + .9 * band(n, 420, 1150) * np.sin(np.pi * u) + .9 * band(n, 300, 750) * u
    tone = .10 * np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, .3, 1], [620, 660, 330])) / SR)
    return room((hi + tone) * k * (1 + .22 * np.sin(2 * np.pi * 7 * T(d))), .35, .18)


def flap(i, k=.62):
    """one beat of a small soft wing: a cloth that fills with air once, shortened, without its sharp end, and a real cloth of our library in it"""
    x = slower(src("cloth_flap_%d" % i), k)
    p = int(np.argmax(np.convolve(abs(x), np.ones(480) / 480, "same")))
    x = x[max(0, p - N(.07)):p + N(.10)].copy()
    c, _ = sf.read(os.path.join(LIB, "cloth_%d.wav" % i))
    c = (c if c.ndim == 1 else c.mean(1))
    p = int(np.argmax(np.convolve(abs(c), np.ones(480) / 480, "same")))
    c = np.pad(c, (N(.1), N(.2)))[p:p + len(x)]
    x = x / abs(x).max() + .8 * c / abs(c).max()
    return room(band(x * np.hanning(len(x)) ** .7, 250, 3200, 1), .12, .06)


def away(d=.42):
    """he jumps and is gone upwards"""
    u = T(d) / d
    n = rs.randn(N(d))
    return room((band(n, 400, 1100) * (1 - u) + band(n, 800, 2400) * u) * np.sin(np.pi * u ** .75) ** 1.5 + .12 * np.sin(2 * np.pi * np.cumsum(380 + 700 * u ** 1.5) / SR) * np.sin(np.pi * u) ** 2, .3, .15)


def shimmer(d=1.3):
    """all petals glow: a soft warm swell of bell tones, no strike"""
    x, t = np.zeros(N(d)), T(d)
    for i, m in enumerate(("G5", "B5", "D6", "G6", "B6", "D7")):
        f = K.hz(m)
        x += (.9 ** i) * np.sin(2 * np.pi * f * t + i) * (1 + .3 * np.sin(2 * np.pi * (4.2 + .6 * i) * t + i)) * np.clip((t - .04 * i) / .22, 0, 1) ** 1.5 * np.exp(-np.maximum(0, t - .3) / .35)
    add(x, burst(14, .7), .08, .35)
    return room(x, .5, .25, 600, 6000)


OPEN3, TREE4 = ("G5", "B5", "D6"), ("G5", "B5", "D6", "G6")
T_STREAM = ev(15, "sparkles stream")
WORDLESS = {"laugh_huh": (19.215, 20.465), "small_oh": (33.11, 33.56), "hoo": (35.17, 35.85), "laugh_foot": (45.52, 46.51), "ahh": (47.53, 48.64)}


def make():
    for i, m in enumerate(OPEN3):
        save("bell_open_%s" % "abc"[i], handbell(m) + 0, fade=.3)
    for i, m in enumerate(TREE4):
        x = handbell(m, 1.5)
        add(x, handbell(K.hz(m) / 2, 1.2), 0, .35)                                 # the tree's are rounder: the octave under them
        save("bell_tree_%s" % "abcd"[i], x, fade=.3)
    x = handbell("G6", 1.4, .9)
    add(x, handbell("G5", 1.4), 0, .7)
    save("bell_last", x, fade=.3)
    for n, m in (("moko_a", "G4"), ("moko_b", "B4"), ("lolo_a", "D6"), ("lolo_b", "E6"), ("tavi_a", "G5"), ("tavi_b", "A5"), ("wobi_a", "B5"), ("wobi_b", "D6")):
        save("bell_foot_" + n, handbell(m, .8), fade=.2)
    for m in ("B5", "D6", "E6", "G6", "A6"):
        save("ting_" + m, ting(m), fade=.1)
    x = ting("G6", .9)                                                             # the sparkle that lands on Lolo's forehead: one clear drop of light and its echo
    add(x, ting("D7", .5), .07, .35)
    save("star_land", x, fade=.15)
    x = np.zeros(N(.9))
    for m, t, g in (("D7", 0, .9), ("B6", .07, .8), ("G6", .15, 1)):
        add(x, ting(m, .5), t, g)
    save("star_drop", x, fade=.15)
    save("glitter_pinch", burst(9, .35), fade=.1)
    save("glitter_sole", burst(12, .55), fade=.1)
    d = 29.458 - T_STREAM
    save("trickle_hole", trickle([(0, .6), (.15, .9), (.8, .75), (d - .25, 1), (d, .2)]), fade=.1, fade_in=.03)
    save("trickle_pool", trickle([(0, .5), (.5, .7), (.9, 1), (1.17, .3)], 60), fade=.1, fade_in=.03)
    save("bag_shakes", np.concatenate([trickle([(0, 1), (.06, .9), (.16, .1)], 130, .25)[:N(.17)], trickle([(0, 1), (.08, 1), (.35, .2), (.7, 0)], 110, .2)]), fade=.1)
    for i in range(4):
        save("snow_heavy_%d" % i, crunch("big", i, 1.10, .8), fade=.05)
        save("snow_mid_%d" % i, crunch("mid", i, .92, .35), fade=.05)
        save("snow_light_%d" % i, crunch("small", i, .80, .05), fade=.04)
    x = np.pad(crunch("big", 2, 1.3, 1), (0, N(.25)))
    add(x, puff(.5, 1.2), .0, .7)
    save("snow_stomp", x, fade=.08)
    x = np.pad(crunch("big", 1, 1.55, 1), (0, N(.1)))                               # a whole slow foot on the print: two layers give way one after the other
    add(x, crunch("big", 3, 1.35, .5), .10, .6)
    save("snow_cover", x, fade=.06)
    save("snow_lift", crunch("mid", 3, 1.1, .1), fade=.05)
    x = np.pad(puff(.45, .9), (0, N(.2)))
    add(x, crunch("mid", 1, 1.0, .2), .01, .7)
    add(x, crunch("small", 2, .9, 0), .06, .5)
    save("snow_heaps", x, fade=.05)
    x = np.pad(puff(.6, 1.1), (0, N(.25)))                                          # both his feet, and the snow goes up round them
    add(x, crunch("mid", 0, 1.2, .5), .0, .9)
    add(x, crunch("mid", 2, 1.1, .2), .035, .7)
    save("snow_land", x, fade=.1)
    x = np.pad(puff(.35, .8), (0, N(.1)))
    add(x, crunch("small", 1, .9, 0), .0, .45)
    save("snow_small_puff", x, fade=.05)
    save("leaves_toes", leaves([(0, 0), (.06, .7), (.22, .3), (.34, .6), (.60, 0)]), fade=.05)
    save("leaves_branch", leaves([(0, .2), (.07, 1), (.20, .6), (.30, .7), (.50, .2), (.68, 0)]), fade=.1)
    save("glide", glide(ev(14, "feet touch") - ev(14, "wings open") + .05), fade=.05, fade_in=.03)
    save("wings_open", flap(1, .95), fade=.03)
    save("flap_a", flap(1), fade=.02)
    save("flap_b", flap(2, .56), fade=.02)
    save("away", away(), fade=.05, fade_in=.02)
    save("shimmer", shimmer(), fade=.3)
    v, _ = sf.read(os.path.join(CLIP, "audio", "vo_sounds.wav"))                    # the friends' 11 wordless sounds, in their own balance
    for name, (a, z) in WORDLESS.items():
        save("vo_" + name, v[N(a):N(z)], fade=.03, fade_in=.01)


# ------------------------------------------------------------------ the tune: "First Snow", our own slow waltz in G. One beat = the distance of two opening bells
K.CH.update({"Gm": ["G3", "B3", "D4", "G4"], "Em": ["E3", "B3", "E4", "G4"], "C": ["C3", "G3", "C4", "E4"], "D": ["D3", "A3", "D4", "F#4"], "Bm": ["B2", "F#3", "B3", "D4"],
             "Am": ["A2", "E3", "A3", "C4"], "G/D": ["D3", "G3", "B3", "D4"]})
ROOT_ = {"Gm": "G2", "Em": "E2", "C": "C3", "D": "D3", "Bm": "B2", "Am": "A2", "G/D": "D2"}
B0 = ev(1, "print 1")
BEAT = ev(1, "print 2") - B0                                                        # 0.667 s
GLOW, LAST = ev(24, "petals glow"), ev(26, "last print")
#        chord, six half beats, how it is played. Bar 0 is the three bells alone
SONG = [(None, "", ""),
        ("Gm", "G4 . B4 . D5 .", "first"), ("Em", "B4 . . . G4 .", "walk"), ("C", "E4 . G4 . C5 .", "walk"), ("D", "A4 . . . . .", "walk"),
        ("Gm", "G4 . B4 . E5 .", "walk"), ("Bm", "D5 . . . F#4 .", "walk"), ("C", "E5 . D5 . G4 .", "walk"), ("D", "A4 . . B4 A4 .", "walk"),
        ("Gm", "G4 . B4 . D5 .", "walk"), ("Am", "E5 . . . . .", "hush"), ("D", ". . A4 . D5 .", "hush"),
        ("Gm", "B4 . D5 . G5 .", "walk"), ("Em", "E5 . D5 . B4 .", "walk"), ("C", "C5 . E5 . G5 .", "walk"), ("D", "F#5 . . . D5 .", "walk"),
        ("Em", "B4 . . . G4 .", "calm"), ("C", "E4 . . . G4 .", "calm"),
        ("Gm", "G4 B4 D5 . G5 .", "up"), ("Em", "E5 . G5 . B5 .", "up"), ("C", "G5 . E5 . C5 .", "up")]


def celesta(f, d=1.3):
    t = T(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .30 * np.sin(4 * np.pi * f * t) * np.exp(-6 * t) + .10 * np.sin(8 * np.pi * f * t) * np.exp(-14 * t)) * np.minimum(1, t / .004)


def pad(chord, d, attack=.5, release=.7):
    """warm breath of a small string choir: three slightly different voices a note, no edge"""
    t = T(d + release)
    x = np.zeros(len(t))
    for i, m in enumerate(K.CH[chord][1:] + [K.CH[chord][1][:-1] + str(int(K.CH[chord][1][-1]) + 1)]):
        for c in (-.0016, 0, .0019):
            ph = 2 * np.pi * K.hz(m) * (1 + c) * t + 5 * rs.rand()
            x += np.sin(ph) + .35 * np.sin(2 * ph) + .14 * np.sin(3 * ph)
    return x / 12 * np.clip(t / attack, 0, 1) ** 1.3 * np.clip((d + release - t) / release, 0, 1)


def tune():
    out, r = np.zeros(N(SECS + 5)), np.random.RandomState(12)

    def put(x, t, g, loose=.006):
        add(out, x, t + r.uniform(-loose, loose), g)

    def bar(t0, beat, ch, mel, st):
        h, L = beat / 2, 3 * beat
        for k, m in enumerate(mel.split()):
            if m != ".":
                put(celesta(K.hz(m)), t0 + k * h, {"first": .30, "walk": .32, "hush": .26, "calm": .28, "up": .32, "glow": .36}[st])
                if st in ("up", "glow"):
                    put(celesta(K.hz(m) * 2, .8), t0 + k * h, .09)
        put(pad(ch, L, .9 if st in ("first", "hush") else .35), t0, {"first": .30, "walk": .17, "hush": .34, "calm": .36, "up": .30, "glow": .46}[st], 0)
        root = K.hz(ROOT_[ch])
        if st in ("walk", "up", "glow"):
            put(K.bass(root, .9), t0, .34)
            put(K.bass(root * 2, .5), t0, .12)
            for b in (1, 2):                                                       # the two light steps of the waltz, plucked
                for j, n in enumerate(K.CH[ch][1:]):
                    put(K.pluck(K.hz(n), .6, r, .3), t0 + b * beat + j * .014, .17 if b == 1 else .13)
        elif st == "calm":
            for j, n in enumerate(K.CH[ch]):
                put(K.pluck(K.hz(n), 2.0, r, .2), t0 + j * .07, .20)
            put(K.bass(root, 1.6), t0, .24)
        if st == "glow":                                                           # a harp runs through the chord
            q = K.CH[ch][1:]
            for k, n in enumerate((q + [q[0][:-1] + str(int(q[0][-1]) + 1), q[1][:-1] + str(int(q[1][-1]) + 1), q[2][:-1] + str(int(q[2][-1]) + 1)])[:6]):
                put(K.pluck(K.hz(n), 1.2, r, .35), t0 + k * h, .15)
    for n, (ch, mel, st) in enumerate(SONG):
        if ch:
            bar(B0 + 3 * BEAT * n, BEAT, ch, mel, st)
    t1 = B0 + 3 * BEAT * len(SONG)
    put(pad("G/D", GLOW - .25 - t1, .8, .5), t1, .40, 0)                            # the tree: the band only breathes, the four bells play
    b2 = (LAST - GLOW) / 6                                                         # from "flower" on a little slower, so that the last bell is a first beat
    bar(GLOW, b2, "Gm", "D5 . B4 D5 G5 .", "glow")
    bar(GLOW + 3 * b2, b2, "C", "E5 . G5 . A5 .", "glow")
    put(pad("Gm", 1.5, .04), LAST, .50, 0)
    for j, n in enumerate(("G3", "B3", "D4", "G4", "B4")):
        put(K.pluck(K.hz(n), 2.0, r, .3), LAST + .03 * j, .20)
    put(K.bass(K.hz("G2"), 1.6), LAST, .34)
    out = out[:N(SECS)]
    # loudness over time, dB: it makes room for the small sounds the story hangs on
    star, land = ev(12, "one sparkle"), ev(14, "feet touch")
    c = [(0, -2), (w(4) - .3, -1), (w(6), -2), (ev(7, "walk"), 1), (w(8), -1), (ev(11, "Tavi stops") + .1, 0), (ev(11, "Tavi stops") + .5, -3), (star - .3, -4), (star - .05, -9),
         (star + .5, -7), (w(12) - .2, -3), (w(13), 0), (land - .15, -3), (land + .25, -2), (T_STREAM, -3), (w(15) - .4, -3), (w(16), -4), (w(17) + 1.5, -3), (w(18), -1), (w(19) - .2, 1), (w(20) - .2, -3), (w(20, 1) - .1, -3),
         (w(20, 3) + .4, 0), (ev(23, "ring 1") - .3, -4), (ev(23, "ring 4") + .2, -4), (GLOW - .1, 1), (GLOW + .3, 3.5), (w(23), 1), (w(23, 3) + .5, 2), (LAST, 3), (SECS, 3)]
    c = [q for i, q in enumerate(c) if i == 0 or q[0] > c[i - 1][0]]
    out *= 10 ** (np.interp(np.arange(len(out)) / SR, *zip(*c)) / 20)
    out = band(out, 60, None)
    sf.write(os.path.join(CLIP, "audio", "music.flac"), (out / abs(out).max() * .7).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ steps: film seconds at which a foot touches the snow (bakes of the grey film, 2027-01-01)
STEPS = {
    # (Lolo's step at 4.408 falls together with Moko's and cannot be heard: left out)
    2: dict(moko=(4.05, 4.417, 4.783, 5.158, 5.521, 5.892), lolo=(3.996, 4.808, 5.212, 5.617)),
    3: dict(moko=(6.45,)),                                                         # then the stomp, in picture_events
    7: dict(moko=(13.587, 13.983, 14.379), tavi=(13.625, 14.129), lolo=(13.842, 14.25)),
    10: dict(tavi=(19.12, 19.463)),
    11: dict(tavi=(19.917,), moko=(20.04,), lolo=(20.083,)),                         # and all stop at once
}
KIND = {"moko": ("f6_snow_heavy", -11), "tavi": ("f6_snow_mid", -12), "wobi": ("f6_snow_mid", -11), "lolo": ("f6_snow_light", -13)}


# level = dB against the voice on a phone (sfx_phone.py): story -3..+2, supporting -10..-5, background under -18. Room = distance to a word spoken at that moment
def effects():
    L = []

    def at(t, tied, name, level, d=None, room=-6, g=.3):
        L.append((round(max(0, t), 3), tied, name, g, d, level, room))
    for i, lv in enumerate((-3.2, -3.2, -3)):                                            # THE opening: each bell on its print's light
        at(ev(1, "lights, glitter", i), "picture: print %d lights" % (i + 1), "f6_bell_open_" + "abc"[i], lv)
    at(ev(1, "Tavi's face") - .05, "picture: Tavi pops in, snow under his hands", "f6_snow_small_puff", -8)
    for shot, who in STEPS.items():
        for m, ts in who.items():
            for t in ts:
                at(t, "shot %d: %s's foot" % (shot, m.capitalize()), KIND[m][0], KIND[m][1] + (1 if shot in (10, 11) else 0), room=-8)
    at(ev(3, "stomp"), "picture: Moko stomps to a stop", "f6_snow_stomp", -5)
    at(ev(4, "covers") - .06, "picture: Moko's foot covers the print", "f6_snow_cover", -6, room=-6)
    at(ev(4, "comes up") + .05, "picture: his foot comes up", "f6_snow_lift", -7)
    at(ev(4, "comes up") + .24, "picture: the small print is still there", "f6_ting_E6", -6)
    at(ev(4, "Lolo's foot") + .03, "picture: Lolo's foot beside the print", "f6_snow_light", -6)
    for t, m in ((13.542, "D6"), (13.75, "E6"), (14.292, "B5")):
        at(t, "picture: they pass a print", "f6_ting_" + m, -10)
    at(ev(8, "his own print"), "picture: his own print glitters", "f6_star_land", -3, room=-1)
    at(ev(10, "off his sole"), "picture: sparkles fall off his sole", "f6_glitter_sole", -7, room=-7)
    at(ev(11, "Tavi stops"), "picture: all stop, heaps of snow", "f6_snow_heaps", -8)
    at(ev(12, "one sparkle"), "picture: the sparkle lands on Lolo's forehead", "f6_star_land", -1)
    at(ev(13, "toe") - .06, "picture: the toes in the leaves", "f6_leaves_toes", -8)
    at(ev(13, "wings out") - .09, "picture: he hops, the branch nods, leaves and snow", "f6_leaves_branch", -5, room=-9)
    at(ev(14, "wings open") - .02, "picture: the wings open", "f6_wings_open", -9, room=-16)
    at(ev(14, "wings open") + .03, "picture: the glide", "f6_glide", -3, room=-9)
    at(ev(14, "feet touch") + .01, "picture: Wobi lands in the snow", "f6_snow_land", -3, room=-4)
    at(T_STREAM, "picture: glitter runs out of the hole", "f6_trickle_hole", -6, room=-9)
    at(ev(15, "lifts his foot"), "picture: the print under his foot shines", "f6_bell_foot_wobi_b", -5, room=-2)
    at(ev(16, "eye slides") + .04, "picture: the eye in the hole", "f5_pop_eyes", -7, room=-7)
    at(ev(18, "drops off"), "picture: the sparkle drops off Lolo's forehead", "f6_star_drop", -3)
    at(35.25, "picture: glitter runs into a pool of light", "f6_trickle_pool", -9, room=-9)
    for who, n in (("moko", 2), ("lolo", 2), ("tavi", 2), ("wobi", 2)):
        for i in range(n):
            t = ev(20, who + " lands", i)
            at(t + .02, "picture: %s lands" % who.capitalize(), "f6_snow_stomp" if who == "moko" else "f6_snow_mid" if who != "lolo" else "f6_snow_light", -10 if who == "moko" else -12.5, d=.5, room=-6)
            at(t, "picture: the print lights", "f6_bell_foot_%s_%s" % (who, "ab"[i]), -7.5, room=-6)
    at(ev(22, "two flaps") + .08, "picture: first flap", "f6_flap_a", -4, room=-6)
    at(ev(22, "two flaps") + .30, "picture: second flap", "f6_flap_b", -3, room=-5)
    at(ev(22, "jumps") + .05, "picture: he jumps out of the picture", "f6_away", -4)
    at(ev(22, "jumps") + .06, "picture: snow where he stood", "f6_snow_small_puff", -6)
    at(ev(23, "rain down") - .04, "picture: glitter rains, he shakes the bag", "f6_bag_shakes", -8, room=-10)
    for i, (lv, rm) in enumerate(((0, -3), (0, -3), (-6, -3), (-5, -3))):               # the tree plays the opening again, and this time finishes it
        at(ev(23, "of the tree lights", i), "picture: ring %d of the tree" % (i + 1), "f6_bell_tree_" + "abcd"[i], lv, room=rm)
    at(GLOW, "picture: all petals glow", "f6_shimmer", -6, room=-8)
    at(ev(25, "under his foot"), "picture: glitter under his foot", "f6_glitter_sole", -8)
    at(LAST, "picture: the last print lights", "f6_bell_last", 1, room=0)
    for name, lv in (("laugh_huh", -4), ("small_oh", -6), ("hoo", -4), ("laugh_foot", -5), ("ahh", -2)):
        at(WORDLESS[name][0], "sound_times.tsv: the friends without words", "f6_vo_" + name, lv, room=0 if name != "laugh_foot" else -4)
    L.sort(key=lambda q: q[0])
    rows = [[t, name, g, d, level, room] for t, _, name, g, d, level, room in L]
    for f in ("sfx_extra.json", "sfx.json"):                                         # the render writes sfx.json again from the first; here so that mix.py can run at once
        json.dump(rows, open(os.path.join(CLIP, f), "w"))
    json.dump({"foley": False}, open(os.path.join(CLIP, "sound_options.json"), "w"))
    with open(os.path.join(CLIP, "sound_events.tsv"), "w", encoding="utf8") as f:
        f.write("start_s\tsound\tphone_level_db\thangs on\n" + "".join("%.2f\t%s\t%s\t%s\n" % (t, name, level, tied) for t, tied, name, g, d, level, room in L))
    return L


if __name__ == "__main__":
    make(), tune()
    miss = {q[2] for q in effects() if not glob.glob(os.path.join(LIB, q[2] + ".wav")) + glob.glob(os.path.join(LIB, q[2] + "_[0-9]*.wav"))}
    print("done", "MISSING %s" % miss if miss else "")
