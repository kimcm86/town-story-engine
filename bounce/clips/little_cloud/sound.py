"""Sound of film 5: makes our own effects, our own tune, and the effect list the normal render reads.

    python bounce/clips/little_cloud/sound.py            (again after every change of voices or animation)

Writes assets/sfx/f5_*.wav (worked out here from numbers, no outside material; the friends' giggles are cut from takes/snd),
sfx_extra.json (steps, hops and landings come from foley.py by themselves), sound_events.tsv (what hangs on which word) and
audio/music.flac (mix.py picks it up).
The friends' blows and breaths are the exception: they follow the picture, so their film seconds stand in one list, BLOWS. Everything else has no typed
time: w(line, word) and e(line, word) are the start and the end of a spoken word (timings.json), and the small numbers added are
those of the picture's contacts in studio/reviews/little_cloud/mkplan.py (branch little_cloud_layout). To move one effect, change its row in effects().
Mix film 5 with SFX_PHONE=1 MUSIC_DB=18 (inside the clip folder: python ../../../audio_tools/mix.py 48.514), then check it with
audio_tools/sfx_phone.py <clip>. The level column of effects() is dB against the voice as a phone plays it (sfx_phone.py explains it).
CEO, 2026-12-31 and 2027-01-01: narration never stands in for an effect (no spoken "plop"), and nothing comes three times in a row:
the climbs are one slide up that follows the cloud's height in the picture, f5_climb_*.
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
rs = np.random.RandomState(5)
N = lambda d: int(round(d * SR))                                                  # noqa: E731
T = lambda d: np.arange(N(d)) / SR                                                # noqa: E731

TM = json.load(open(os.path.join(CLIP, "timings.json"), encoding="utf8"))
LINES = [[] if ln.get("off") else ln["text"].split() for ln in json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"]]
W0 = np.cumsum([0] + [len(q) for q in LINES])
SECS = TM["duration"]
# what the picture does where the narrator's words were taken out or changed: film seconds of the drawn contacts (mkplan.py PIC)
PIC = {(1, 0): .15, (7, 0): 12.415, (7, 3): 13.695, (21, 0): 39.031, (21, 3): 40.141}
w = lambda n, k=0: PIC.get((n, k)) or TM["times"][W0[n - 1] + k][0]                # noqa: E731
e = lambda n, k=-1: TM["times"][(W0[n - 1] + k) if k >= 0 else W0[n] - 1][1]      # noqa: E731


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
    sf.write(os.path.join(LIB, "f5_%s.wav" % name), (x / abs(x).max() * peak).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ the little cloud: a tiny round voice, no words
def hum(points, d, open_=0.0, air=0.05, vib=0.0, attack=0.03, release=0.08):
    """a small voice: pitch along points [(0..1, Hz)], mouth shut (open_ 0) or a little open (1)"""
    t = T(d)
    u = t / d
    f = np.interp(u, *zip(*points)) * (1 + vib * np.sin(2 * np.pi * 6.5 * t) * np.clip(u * 3 - .6, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(g * np.sin((k + 1) * ph) for k, g in enumerate((1, .22 + .45 * open_, .06 + .32 * open_, .02 + .12 * open_, .05 * open_)))
    x += air * band(rs.randn(len(t)), 1200, 5000) * (1 + open_)
    return x * np.minimum(1, t / attack) * np.minimum(1, (d - t) / release)


def pof(d=.34, low=130, soft=1.0):
    """a pillow lands: air pushed out of something soft, no hard edge"""
    t = T(d)
    return (band(rs.randn(len(t)), 120, 900 / soft) * np.exp(-t / .055) * np.minimum(1, t / .008) * 1.6
            + .9 * np.sin(2 * np.pi * np.cumsum(low * (.65 + .5 * np.exp(-t / .04))) / SR) * np.exp(-t / .07) * np.minimum(1, t / .006))


def sniff(d, lo=1500, hi=4200):
    u = T(d) / d
    n = rs.randn(N(d))
    return (band(n, lo, hi) + .5 * band(n, lo * .55, lo * .8)) * np.sin(np.pi * u ** 1.5) ** 1.2 * (1 + .35 * np.sin(2 * np.pi * 31 * T(d)))


# ------------------------------------------------------------------ breaths: every friend blows in his own way
def shape(d, a, r):
    t = T(d)
    return np.clip(t / a, 0, 1) ** .8 * np.clip((d - t) / r, 0, 1) ** 1.2


def slow(d, step, lo=.7):
    q = np.arange(0, d + step, step)
    return np.interp(T(d), q, lo + (1 - lo) * rs.rand(len(q)))


def lift(d, peak, hold=None):
    """loudness of one breath: up to its peak, held until hold, away until d; all seconds from its start"""
    t, hold = T(d), peak if hold is None else hold
    up, down = np.clip(t / peak, 0, 1), np.clip((t - hold) / (d - hold), 0, 1)
    return np.sin(np.pi / 2 * up) ** 2 * np.cos(np.pi / 2 * down) ** 1.5


def toot(d, peak, hz):
    """Bomi, one toot: a round "oo" through a long soft nose. Nearly a pure tone with a little air: no brass, no rattle"""
    u = T(d) / d
    ph = 2 * np.pi * np.cumsum(hz * np.interp(u, [0, .35, .75, 1], [.90, 1, 1.01, .96])) / SR
    x = np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph)
    return room((x + .22 * band(rs.randn(N(d)), 300, 1300)) * lift(d, peak), .25, .14)


def trunk(d, peak, hold):
    """Bomi, the long breath: round air through a long tube, one soft toot at its front"""
    n = rs.randn(N(d))
    x = .5 * band(n, 180, 700) + sum(g * band(n, f * .93, f * 1.07, 1) for f, g in ((294, 1.3), (587, .8), (880, .35)))
    x = band(x, None, 2000, 3) * slow(d, .12) * lift(d, peak, hold)
    add(x, toot(.55, peak, 294), 0, .9 * abs(x).max())
    return x


def huge(d, peak, hold=None):
    """Tali: big and airy, it opens wide and flies away"""
    n, k = rs.randn(N(d)), lift(d, peak, hold)
    return band(1.1 * band(n, 90, 340) + band(n, 300, 1400) * (.4 + .6 * k) + .40 * band(n, 1400, 3800) * k ** 2, None, 5000, 3) * k * slow(d, .05, .8)


def neat(d, peak, hold=None):
    """Miso: one light, soft "hoo", like cooling soup"""
    n = rs.randn(N(d))
    return band(band(n, 1100, 3600) + .5 * band(n, 650, 1100), None, 5000, 3) * lift(d, peak, hold)


def pff(d, peak, size=1.0, pop=.28):
    """Pipo: a tiny round "pff". Dry and smooth: no flutter of the lips (that sounds rude), a small soft "p" and a little "oo" in the air"""
    t = T(d)
    n = rs.randn(N(d))
    p = np.sin(2 * np.pi * np.cumsum((330 + 260 * np.exp(-t / .015)) / size ** .5) / SR) * np.exp(-t / .016) * np.minimum(1, t / .003)
    oo = np.sin(2 * np.pi * np.cumsum(np.interp(t / d, [0, .3, 1], [700, 760, 620]) / size ** .5) / SR)
    return band(band(n, 1000, 3200) + .5 * band(n, 3000, 6500) + .16 * oo, None, 7500, 3) * lift(d, peak) + pop * p


def puffed(d, peak):
    """Tali out of breath: a quick little "hhip" in, never a sigh (a sigh falls, this climbs)"""
    n, u = rs.randn(N(d)), T(d) / d
    a = band(n, 700, 1300) * (1 - u) + band(n, 1100, 2100) * u + .4 * band(n, 2400, 4200) * u
    return (a + .10 * np.sin(2 * np.pi * np.cumsum(480 + 420 * u) / SR) * u) * lift(d, peak)


def draw(d, lo, hi, end=.05):
    """air going in: rises, stops short"""
    u = T(d) / d
    n = rs.randn(N(d))
    return (band(n, lo, hi) * (1 - u) + band(n, lo * 1.35, hi * 1.35) * u) * u ** 1.1 * np.clip((1 - u) * d / end, 0, 1)


def rain(d, curve):
    """drops on soft fur and grass: hundreds of tiny taps, no hiss. curve: [(seconds, 0..1)]"""
    out = np.zeros(N(d + .1))
    env = lambda t: np.interp(t, *zip(*curve))                                    # noqa: E731
    for t in np.sort(rs.uniform(0, d, int(150 * d))):
        a = env(t)
        if a <= 0 or rs.rand() > .25 + .75 * a:
            continue
        q, f = T(.045), rs.uniform(900, 2600)
        x = np.sin(2 * np.pi * f * (1 + .25 * np.exp(-q / .004)) * q) * np.exp(-q / rs.uniform(.004, .010)) * np.minimum(1, q / .001)
        add(out, x + .5 * band(rs.randn(len(q)), 500, 2200) * np.exp(-q / .006), t, a * rs.lognormal(-.7, .5))
    b = band(rs.randn(len(out)), 500, 2400) * np.interp(np.arange(len(out)) / SR, *zip(*curve))
    return out + .035 * b


def drop(f=900, d=.22):
    t = T(d)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.clip(t / .05, 0, 1) ** 2)) / SR) * np.exp(-t / .035) * np.minimum(1, t / .002)


def breeze(d):
    n = N(d)
    g = np.convolve(slow(d, 2.3, .35)[:n], np.hanning(N(1.0)) / np.hanning(N(1.0)).sum(), "same")
    return band(rs.randn(n), 120, 420) * g + .05 * band(rs.randn(n), 900, 2200, 3) * g ** 2


# ------------------------------------------------------------------ lengths that follow the words
T_RAIN = w(14) - .55 + .12
RAIN = [(0, 0), (.38, 1), (w(15, 2) - .15 - T_RAIN, .8), (w(15, 2) - T_RAIN, .15), (w(15, 2) + .12 - T_RAIN, 0)]

# ------------------------------------------------------------------ THE LIST of blows and breaths. Film seconds, read off the picture: a redraw changes only this list
# shot, sound, who, start, peak, held until (None: not held), end, loudest 50 ms in dB against the voice's mean level, what is heard
BLOWS = [
    (6, "bomi_a", "Bomi", 12.28, 12.40, None, 12.56, -11, lambda d, p, h: toot(d, p, 294)),              # three toots up the chord: D, F sharp, A
    (6, "bomi_b", "Bomi", 12.71, 12.80, None, 12.93, -11, lambda d, p, h: toot(d, p, 370)),
    (6, "bomi_c", "Bomi", 12.98, 13.10, None, 13.25, -11, lambda d, p, h: toot(d, p, 440)),
    (8, "tali_in", "Tali", 17.69, 17.83, None, 17.89, -13, lambda d, p, h: draw(d, 160, 1300)),
    (8, "tali_big", "Tali", 17.98, 18.10, None, 18.32, -3, lambda d, p, h: room(huge(d, p), .45, .22, 100, 1800)),
    (11, "miso", "Miso", 22.77, 22.86, None, 23.07, -9, lambda d, p, h: neat(d, p)),
    # Pipo's first puff, 29.05: no sound of its own. It would fill the gap before the "ff" of his word "puff" and the word is heard as "pup" (tested)
    (15, "pipo_b", "Pipo", 29.20, 29.23, None, 29.32, -14, lambda d, p, h: pff(d, p, .85, 0)),           # lies on that "ff", so without the "p"
    (15, "pipo_c", "Pipo", 29.34, 29.37, None, 29.44, -13, lambda d, p, h: pff(d, p, .75, .1)),
    (17, "all_bomi", "Bomi", 32.20, 32.35, 34.42, 34.74, -7, lambda d, p, h: under(trunk(d, p, h))),
    (17, "all_miso", "Miso", 32.20, 32.35, 34.42, 34.74, -16, lambda d, p, h: under(neat(d, p, h))),
    (17, "all_tali", "Tali", 32.20, 32.35, 33.10, 33.44, -6, lambda d, p, h: huge(d, p, h)),             # she stops first: "Almost..." is hers
    (19, "tali_hh_a", "Tali", 34.87, 34.99, None, 35.04, -12, lambda d, p, h: puffed(d, p)),
    (19, "tali_hh_b", "Tali", 35.66, 35.77, None, 35.81, -12, lambda d, p, h: puffed(d, p)),
    (20, "pipo_in", "Pipo", 37.99, 38.14, None, 38.20, -13, lambda d, p, h: draw(d, 700, 2800, .04)),
    (20, "pipo_puff", "Pipo", 38.25, 38.30, None, 38.55, 0, lambda d, p, h: room(pff(d, p), .22, .10)),  # THE puff of the film
    (21, "touch", "the puff touches the cloud", 39.03, 39.08, None, 39.45, -13, lambda d, p, h: boing(d)),
    (21, "home_settle", "'home!': the big clouds fold round the little one", 40.20, 40.24, None, 41.30, -14, lambda d, p, h: settle(d)),
]
T_BIG, T_MISO, T_ALL, T_IN, T_PFFF = (next(q[3] for q in BLOWS if q[1] == n) for n in ("tali_big", "miso", "all_bomi", "pipo_in", "pipo_puff"))


def under(x):
    """the long breath steps back while Tali speaks (line 19)"""
    t = T_ALL + np.arange(len(x)) / SR
    return x * 10 ** (np.interp(t, [w(19) - .30, w(19) - .06], [0, -13]) / 20)


def boing(d):
    """something round bumps softly into a pillow and is carried: one low wobble"""
    t = T(d)
    f = 294 * (1 + .30 * np.exp(-t / .10) * np.sin(2 * np.pi * 8.5 * t - .9))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .15 * np.sin(2 * ph)) * np.minimum(1, t / .02) * np.exp(-t / .13) + .25 * band(rs.randn(len(t)), 200, 900) * np.exp(-t / .05) * np.minimum(1, t / .01)


def settle(d):
    """home: a few warm low bells and something very soft that sinks into a cushion. No air in it: our cloud never blows"""
    x = np.zeros(N(d))
    for i, (m, g) in enumerate((("D5", 1), ("F#5", .75), ("A5", .7), ("D6", .4))):
        b = K.bell(K.hz(m), 1.0)
        b[:N(.012)] *= np.linspace(0, 1, N(.012))
        add(x, sosfilt(butter(2, 2500, "low", fs=SR, output="sos"), b), .01 + i * .075, g)
    x /= abs(x).max()
    t = T(.45)
    c = np.sin(2 * np.pi * np.cumsum(105 + 45 * np.exp(-t / .08)) / SR) * np.sin(np.pi / 2 * np.clip(t / .05, 0, 1)) ** 2 * np.exp(-t / .11)
    add(x, c / abs(c).max(), .03, .55)
    return x


def blows():
    """makes them all, gives back their gains: the level column holds in the finished effect track (gain 1 of mix.py = a peak 5 dB over the voice's mean)"""
    out = []
    for shot, name, who, a, p, h, z, level, make_one in BLOWS:
        name = name if name.startswith("home") else "blow_" + name
        save(name, make_one(z - a, p - a, None if h is None else h - a), fade=.012 if z - a < .3 else .04, fade_in=.004)
        x, _ = sf.read(os.path.join(LIB, "f5_%s.wav" % name))
        r = max(np.sqrt((x[i:i + 2400] ** 2).mean()) for i in range(0, max(1, len(x) - 2400), 240))
        out.append((a, shot, who, name, round(float(10 ** ((level - 5) / 20) * .9 / r), 3)))
    return out


# ------------------------------------------------------------------ film 5 on a phone (2027-01-01): few kinds, each always the same thing
q5 = np.random.RandomState(55)                                                     # own dice: the sounds above stay as they were


def plop(size=1.0, soft=0.0, tail=1.0):
    """THE sound of the film: something round and soft lands. A lip "p", a bubble that closes upward ("lop"), a pillow under it, a small wet hiccup after"""
    d = .46
    t = T(d)
    f = (285 + 560 * np.clip(t / .105, 0, 1) ** 2.2) / size
    b = np.sin(2 * np.pi * np.cumsum(f) / SR)
    b += .30 * np.sin(4 * np.pi * np.cumsum(f) / SR) + .10 * np.sin(6 * np.pi * np.cumsum(f) / SR)
    x = b * np.minimum(1, t / (.004 + .008 * soft)) * np.where(t < .085, 1, np.exp(-(t - .085) / .024))
    p = band(q5.randn(len(t)), 700, 2600) * np.exp(-t / .006) * np.minimum(1, t / .001)
    x += .30 * (1 - soft) * p / abs(p).max()
    u = T(.10)
    g = (520 + 760 * np.clip(u / .055, 0, 1) ** 2) / size
    add(x, np.sin(2 * np.pi * np.cumsum(g) / SR) * np.minimum(1, u / .004) * np.where(u < .045, 1, np.exp(-(u - .045) / .014)), .155, .34 * tail)
    c = np.sin(2 * np.pi * np.cumsum(150 / size * (.65 + .6 * np.exp(-t / .04))) / SR) * np.exp(-t / .07) * np.minimum(1, t / .006)
    n = band(q5.randn(len(t)), 150, 900) * np.exp(-t / .05) * np.minimum(1, t / .008)
    return room(x + .55 * c + .16 * n / abs(n).max(), .22, .10)


def spring(f0=230, d=.42):
    """a hop: our rubber spring. Up quickly, then a wobble that dies"""
    t = T(d)
    f = f0 * (1 + 1.05 * (1 - np.exp(-t * 15))) * (1 + .20 * np.exp(-t * 5) * np.sin(2 * np.pi * 16 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return room((np.sin(ph) + .38 * np.sin(2 * ph) + .13 * np.sin(3 * ph)) * np.minimum(1, t / .010) * np.exp(-t * 7.5), .2, .08)


def slide(points, vib=.010, end=None):
    """the cloud climbs or falls: one soft whistle that follows its height. points: [(seconds, Hz, loudness)]"""
    d = points[-1][0]
    t = T(d)
    s, hz, g = zip(*points)
    f = np.exp(np.interp(t, s, np.log(hz)))
    k = np.hanning(N(.06))
    f = np.convolve(np.pad(f, len(k) // 2, "edge"), k / k.sum(), "same")[len(k) // 2:][:len(t)] * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.clip(t / .25, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + .20 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + .05 * band(q5.randn(len(t)), 1500, 4500)) * np.interp(t, s, g) * np.minimum(1, t / .04)
    if end:                                                                        # it arrives: a small bell on that note
        x = np.pad(x, (0, N(.7)))
        for m, a, dt in ((end, .8, 0), (end * 1.5, .4, .05)):
            z = K.bell(m, .7)
            z[:N(.008)] *= np.linspace(0, 1, N(.008))
            add(x, z, d - .02 + dt, a)
    return room(x, .3, .14)


def glitter(d=1.05):
    """the rainbow is there: a loose handful of tiny bells that drift upward, no tune, no count"""
    x = np.zeros(N(d + .5))
    m = [K.hz(v) for v in ("D6", "E6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7")]
    for s in np.sort(q5.uniform(0, d, 26)):
        j = int(np.clip(s / d * 6 + q5.randint(0, 4), 0, 8))
        z = T(.35)
        add(x, np.sin(2 * np.pi * m[j] * z) * np.exp(-z / .09) * np.minimum(1, z / .004), s, (.35 + .65 * q5.rand()) * np.interp(s, [0, .12, .8 * d, d], [.8, 1, 1, .5]))
    return room(x, .5, .25, 800, 6000)


def flutter(n, step, d, lo=700, hi=2600):
    """something light moves the air: a petal, a small wing"""
    x = np.zeros(N(n * step + d))
    for i in range(n):
        u = T(d)
        add(x, band(q5.randn(len(u)), lo, hi) * np.sin(np.pi * u / d) ** 2, i * step * (1 + .12 * q5.rand()), 1 - .22 * i)
    return x


def climb(shot):
    """the cloud's height in the picture (plan.json, "top" of its keys) as a slide: [(seconds of the film, 0..1)]"""
    beat = next(b for b in json.load(open(os.path.join(CLIP, "plan.json"), encoding="utf8"))["beats"] if b["shots"][0]["name"] == "S%02d" % shot)
    t0 = {6: 12.0, 21: 38.8333}[shot]
    ks = [(t0 + k["t"], k["top"]) for k in beat["cloud"]["small"]["keys"] if "top" in k]
    a, z = min(v for _, v in ks), max(v for _, v in ks)
    return [(t, (v - a) / (z - a)) for t, v in ks]


CLIMB_A, TOP_A, HOME_T = 12.33, 13.33, 40.02                                       # leaves Pipo's head; its highest point; touches the big cloud


def phone_sounds():
    save("plop", plop(1.0), fade=.05)
    save("plop_hat", plop(1.10, .35, .8), fade=.05)
    save("plop_small", plop(.80, .5, .6), fade=.05)
    save("spring", spring(), fade=.05)
    save("spring_small", spring(290, .30), fade=.05)
    save("spring_big", spring(150, .60), fade=.08)
    c = [q for q in climb(6) if q[0] <= TOP_A + .01]                               # up from Bomi's breath, a little slower at each rest, and left hanging
    save("climb_a", slide([(0, 392, .5)] + [(t - CLIMB_A, 440 * 2 ** (v * 13 / 12), .75 + .25 * v) for t, v in c if t > 12.5] + [(TOP_A - CLIMB_A + .08, 932, 0)]), fade=.05)
    c = [q for q in climb(21) if 39.0 < q[0] <= HOME_T]                             # the same whistle, and this time it gets there
    save("climb_home", slide([(t - c[0][0], 440 * 2 ** (v / c[-1][1] * 17 / 12), .7 + .3 * v) for t, v in c] + [(HOME_T - c[0][0], K.hz("D6"), .9), (HOME_T - c[0][0] + .06, K.hz("D6"), 0)], end=K.hz("D6")), fade=.1)
    save("down", slide([(0, 880, .5), (.10, 760, 1), (.27, 330, .8), (.30, 300, 0)], 0), fade=.02)
    save("down_quick", slide([(0, 1000, .6), (.06, 860, 1), (.13, 480, .8), (.16, 440, 0)], 0), fade=.02)
    save("sink", slide([(0, 620, .6), (.10, 600, 1), (.32, 440, .7), (.40, 415, 0)], .02), fade=.03)
    save("glitter", glitter(), fade=.2)
    save("petal", flutter(2, .13, .07, 1200, 4000))
    save("wings", flutter(5, .25, .13, 500, 2200))
    save("bomi_long", trunk5(.98), fade=.05)
    save("eep_high", room(hum([(0, 1500), (.35, 2250), (1, 2650)], .17, .4, .03, 0, .015, .06), .25), fade=.05)      # f5_eep lay inside the word "cloud!" and was lost


def trunk5(d):
    """Bomi's breath under the first climb: one long soft "hooo" through the trunk, no toots (nothing in threes)"""
    n, k = q5.randn(N(d)), lift(d, .16, d - .35)
    x = .6 * band(n, 220, 900) + sum(g * band(n, f * .94, f * 1.06, 1) for f, g in ((294, 1.0), (587, .9), (880, .5)))
    return band(x, None, 2400, 3) * k


def make():
    save("bump", room(pof()), fade=.08)
    save("bump_small", room(pof(.26, 175, .8), .25), fade=.08)
    save("eep", room(hum([(0, 760), (.35, 1180), (1, 1420)], .16, .7, .05, 0, .012, .05), .25), fade=.05)
    save("mm_ask", room(hum([(0, 600), (.3, 560), (.65, 700), (1, 900)], .30, .05, .04, 0, .04, .07), .25), fade=.05)
    save("sniff_a", sniff(.15) + .16 * abs(sniff(.15)).max() * hum([(0, 700), (1, 820)], .15, .1, 0))
    save("sniff_b", sniff(.12, 1700, 4600))
    x = np.zeros(N(.85))                                                          # the big ones take the little one in their arms
    for f, g, t in ((262, .8, 0), (330, .6, .03), (393, .5, .05), (786, .55, .10)):
        add(x, hum([(0, f * .94), (.25, f), (.7, f * 1.015), (1, f * .97)], .70, .04, .03, .006, .12, .25), t, g)
    save("mmm_home", room(x, .5, .22), fade=.15)
    save("pop_eyes", room(np.concatenate([drop(520, .09), drop(660, .12)]), .2), fade=.04)
    save("breath_trunk", draw(.26, 220, 900), fade=.01)
    save("rain", rain(RAIN[-1][0], RAIN), fade=.05)
    save("drop", room(drop(980), .3, .2), fade=.05)
    t = T(.24)
    save("fall", band(rs.randn(len(t)), 500, 1800) * np.sin(np.pi * t / .24) ** 2 * .25 + np.sin(2 * np.pi * np.cumsum(1250 - 2900 * t) / SR) * np.sin(np.pi * t / .24) ** 2 * .5)
    save("breeze", breeze(20.0), fade=3.0, fade_in=3.0)


# ------------------------------------------------------------------ the friends without words: only takes that timbre.py gives to the right friend
VOICES = {"giggle_pipo": ("snd/s24_pipo_52.wav", .18, .92, .01, .05), "hm_bomi": ("snd/s12b_bomi_32.wav", .13, .74, .01, .05)}


def voices():
    for name, (take, a, z, fi, fo) in VOICES.items():
        x, r = sf.read(os.path.join(CLIP, "takes", take))
        save(name, resample_poly(x, SR, r)[N(a):N(z)], fade=fo, fade_in=fi)


# ------------------------------------------------------------------ our tune: a small curious climb, D major. "home" is the first beat of a bar
K.CH.update({"D": ["D3", "A3", "D4", "F#4"], "A": ["A3", "C#4", "E4", "A4"], "Bm": ["B2", "F#3", "B3", "D4"]})
K.ROOT.update({"D": ("D3", "A2"), "A": ("A2", "E3"), "Bm": ("B2", "F#2")})
BEAT = 0.60
BAR = 4 * BEAT
HOME = w(21, 3)
FIRST = -int(np.ceil(HOME / BAR))                                                  # bars are counted from "home" = 0
# the three steps up are the film's little theme; it only arrives at the top when the cloud is home
CLIMB = [("D", "A4 . D5 . F#5 . . ."), ("G", "B4 . D5 . G5 . . D5"), ("Em", "G4 . B4 . E5 . . ."), ("A", "A4 . C#5 . E5 . . .")]
PLAY = [("D", "F#5 . . D5 E5 . D5 ."), ("Bm", "D5 . F#5 . . B4 . ."), ("G", "G5 . . D5 B4 . D5 ."), ("A", "E5 . C#5 . A4 . . .")]
TIP = [("Bm", "F#4 . B4 . . D5 . ."), ("G", "D5 . . B4 . . G4 ."), ("Em", "E5 . . B4 . . G4 ."), ("A", "A4 . . E4 . . A4 .")]
UP = [("D", "D5 F#5 A5 . D6 . A5 ."), ("G", "B5 . D6 . . B5 G5 ."), ("D", "A5 . . F#5 . . D5 ."), ("D", "D5 . F#5 . A5 . D6 .")]


def style(t):
    """what the band does in the bar that begins at t"""
    for until, st in ((w(3) - .3, "tip"), (w(6) - .5, "play"), (w(8) - .5, "climb"), (w(10) - .3, "tip"), (w(14) - 1.0, "play"), (w(18) - .6, "calm"), (w(20) - .4, "climb"), (HOME - .1, "tip")):
        if t < until:
            return st
    return "up"


def tune():
    out, r = np.zeros(N(SECS + 5)), np.random.RandomState(11)

    def put(x, t, g):
        add(out, x, t + r.uniform(-.005, .005), g)
    b = FIRST
    while HOME + BAR * b < SECS - .3:
        t0 = HOME + BAR * b
        st = style(t0 + .01)
        ch, mel = {"tip": TIP, "calm": TIP, "play": PLAY, "climb": CLIMB, "up": UP}[st][b % 4]
        last = t0 + BAR > SECS - .2
        if last:
            ch, mel = "D", "D6 . . . . . . ."
        h = BEAT / 2
        for k, m in enumerate(mel.split()):
            if m != ".":
                if st in ("tip", "climb"):
                    put(K.pluck(K.hz(m), .40, r, .35), t0 + k * h, .40)
                    if st == "climb":
                        put(K.bell(K.hz(m)), t0 + k * h, .07)
                else:
                    put(K.bell(K.hz(m)), t0 + k * h, {"calm": .12, "play": .13, "up": .19}[st])
                    if st != "calm":
                        put(K.pluck(K.hz(m) / 2, .6, r, .3), t0 + k * h, .13)
        if st == "calm" or last:
            for j, n in enumerate(K.CH[ch]):
                put(K.pluck(K.hz(n), 2.2, r, .25), t0 + j * .05, .20)
            put(K.bass(K.hz(K.ROOT[ch][0]), 1.6), t0, .26)
        elif st in ("tip", "climb"):
            put(K.bass(K.hz(K.ROOT[ch][0]), .28), t0, .30)
            put(K.bass(K.hz(K.ROOT[ch][1]), .28), t0 + 2 * BEAT, .24)
        else:
            for k, (up, g) in enumerate([(0, .24), (0, 0), (0, .17), (1, .11), (0, .21), (1, .08), (0, .17), (1, .12)]):
                if g:
                    for j, n in enumerate(K.CH[ch][::-1] if up else K.CH[ch]):
                        put(K.pluck(K.hz(n), .5, r, .45), t0 + k * h + j * .012, g * (.65 if st == "up" else .5))
            for k, q, g in ((0, 0, .38), (4, 1, .32)):
                put(K.bass(K.hz(K.ROOT[ch][q]), .55), t0 + k * h, g)
            for k in range(8):
                put(np.diff(r.randn(N(.05) + 1)) * np.exp(-T(.05) * 70), t0 + k * h, .012 if k % 2 else .020)
        b += 1
    for i, m in enumerate(("D5", "F#5", "A5", "D6", "F#6", "A6")):                 # the rainbow opens: one run of bells, just before the word
        put(K.bell(K.hz(m), 1.4), w(22, 2) - .42 + i * .075, .10)
    out = out[:N(SECS)]
    out[-N(.7):] *= np.cos(np.linspace(0, np.pi / 2, N(.7))) ** 1.5              # the last chord rings out softly under the picture
    # loudness over time, dB: hush for the small sounds and the two quiet lines
    c = [(0, -1), (w(4) - .6, 0), (w(4) - .4, -4), (e(4), -3), (w(5) + .3, 0), (13.275, 0), (w(7, 3) - .1, -8), (w(7, 3) + .3, -3), (w(10), 0),
         (T_MISO - .25, 0), (T_MISO + .02, -12), (w(14) - .2, -9), (e(14), -7), (w(15), -4), (w(17) - .3, -4), (w(17), -6), (e(17), -6), (w(18), -3), (w(19), 0), (e(19), 0),
         (e(20), -3), (T_IN - .05, -9), (T_PFFF - .08, -20), (T_PFFF + .34, -20), (w(21) + .1, -5), (HOME - .15, -4), (HOME, 2.5), (e(22), 2.5), (w(23), -1), (e(23), -1), (w(24), 0), (e(24), 1.5), (e(24) + .15, 6), (SECS, 9)]
    c = [q for i, q in enumerate(c) if i == 0 or q[0] > c[i - 1][0]]
    out *= 10 ** (np.interp(np.arange(len(out)) / SR, *zip(*c)) / 20)
    os.makedirs(os.path.join(CLIP, "audio"), exist_ok=True)
    sf.write(os.path.join(CLIP, "audio", "music.flac"), (out / abs(out).max() * .7).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ the effect list: time, what it hangs on, name, gain of the old mix, length, level, room
# level = dB against the voice on a phone (sfx_phone.py): story -3..+2, supporting -10..-5, background under -18. Room = distance to a word spoken at that moment
def effects():
    L = []

    def at(t, tied, name, level, d=None, room=-6, g=.3):
        L.append((round(max(0, t), 3), tied, name, g, d, level, room))
    for i, t in enumerate((0.0, 17.0, 34.0)):
        at(t, "bed, own wind", "f5_breeze", None, g=.08)
    at(.20, "picture: the cloud closes over Pipo", "f5_plop", 2)
    at(w(2, 0) + .64, "Pipo's blind feet pat", "step_grass", -12)
    at(3.0, "picture: the eyes pop out", "f5_pop_eyes", -2, room=0)
    at(4.92, "line 3 'cloud!': it jumps off", "f5_eep_high", -5, room=-9)
    at(5.31, "picture: it sits down on Pipo's head", "f5_plop_small", -3, room=-8)
    at(w(4) - .40, "gap before line 4: it looks up", "f5_mm_ask", -4)
    at(w(7) - .50, "Bomi breathes in", "f5_breath_trunk", -8)
    at(12.28, "picture: air out of the trunk", "f5_bomi_long", -11)
    at(CLIMB_A, "picture: the first climb, it follows the cloud's height", "f5_climb_a", -3)
    at(13.40, "picture: it falls", "f5_down", -4)
    at(13.68, "picture: on Bomi's head, a hat", "f5_plop_hat", 0)
    BL = {"tali_in": -9, "tali_big": 0, "miso": -4, "pipo_b": -10, "pipo_c": -9, "all_bomi": -4, "all_miso": -8, "all_tali": -2, "tali_hh_a": -8, "tali_hh_b": -8,
          "pipo_in": -8, "pipo_puff": 1, "touch": -4, "home_settle": -5}                                       # the three toots bomi_a, b, c are out: nothing in threes
    for t, shot, who, name, g in blows():
        if name.replace("blow_", "") in BL:
            at(t, "BLOWS, shot %d: %s" % (shot, who), "f5_" + name, BL[name.replace("blow_", "")])
    at(18.37, "picture: it falls on Tali", "f5_down_quick", -7)
    at(18.50, "picture: on her nose", "f5_plop_small", -1)
    at(18.72, "picture: it slips down, a beard", "f5_bump_small", -7)
    at(20.865, "Pipo hops", "f5_spring_small", -5, room=-7)
    at(21.465, "and once more", "f5_spring_small", -7, room=-7)
    at(22.86, "picture: the beard comes off", "f5_plop_small", -7)
    at(w(14) - .50, "before line 14: first sniffle", "f5_sniff_a", -7)
    at(w(14) - .27, "second sniffle", "f5_sniff_b", -8)
    at(T_RAIN, "0.43 s before line 14, until 'huh?'", "f5_rain", -10, room=-9)
    at(27.03, "picture: the last drop on Miso's head", "f5_drop", -8)
    at(w(15, 2) + .46, "after 'huh?': one last sniff", "f5_sniff_b", -11)
    at(29.44, "picture: the petal moves", "f5_petal", -13, room=-9)
    at(e(18) - .06, "end of line 18: they breathe in", "f5_breath_trunk", -8)
    at(34.13, "picture: 'almost', it sinks a little", "f5_sink", -7)
    at(36.86, "picture: Pipo hops up, 'I can!'", "f5_spring", 0)
    at(37.15, "picture: she lands", "f5_bump_small", -8)
    at(39.08, "picture: the climb home, it arrives with the touch", "f5_climb_home", -2)
    at(HOME_T + .27, "picture: the big clouds have come down round it (picture 967)", "f5_spring_big", -3)
    at(HOME + .40, "after 'home!': happy clouds", "f5_mmm_home", -7)
    at(40.75, "picture: the rainbow", "f5_glitter", -6, room=-8)
    at(46.07, "Pipo hops", "f5_spring_small", -7)
    at(47.18, "picture: she waves, after the last word", "f5_wings", -12)
    for t, tied, g, d in ((e(5) + .02, "gap after line 5", .06, .6), (e(9) - .05, "end of line 9", .05, .5), (e(12) + .05, "gap after line 12", .05, .6), (e(22) + .02, "gap after line 22", .07, .8)):
        at(t, tied, "bird", None, d, g=g)
    # OFF, the friends' own wordless sounds wait for the CEO: f5_hm_bomi at w(12, 1) - .05 (-8) and f5_giggle_pipo at e(24) + .56 (-3)
    L.sort(key=lambda q: q[0])
    rows = [[t, name, g, d, level, room] for t, _, name, g, d, level, room in L]
    json.dump(rows, open(os.path.join(CLIP, "sfx_extra.json"), "w"))
    p = os.path.join(CLIP, "sfx.json")                                             # what the render writes: the steps of foley.py and ours. Kept up to date here, so mix.py can run at once
    if os.path.exists(p):
        mine = {q[1] for q in rows} - {"step_grass"}
        foley = [q for q in json.load(open(p)) if not q[1].startswith("f5_") and q[1] not in mine and len(q) < 5]
        json.dump(sorted(foley + rows, key=lambda q: q[0]), open(p, "w"))
    with open(os.path.join(CLIP, "sound_events.tsv"), "w", encoding="utf8") as f:
        f.write("start_s\tsound\tphone_level_db\thangs on\n" + "".join("%.2f\t%s\t%s\t%s\n" % (t, name, "background" if level is None else level, tied) for t, tied, name, g, d, level, room in L))
    return L


if __name__ == "__main__":
    make(), voices(), tune()
    L_ = effects()
    phone_sounds()                                                                 # last: room() throws the shared dice, the older sounds stay as they were
    miss = {q[2] for q in L_ if not glob.glob(os.path.join(LIB, q[2] + ".wav")) + glob.glob(os.path.join(LIB, q[2] + "_[0-9]*.wav"))}
    print("done", "MISSING %s" % miss if miss else "")
