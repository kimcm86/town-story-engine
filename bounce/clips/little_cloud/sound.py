"""Sound of film 5: makes our own effects, our own tune, and the effect list the normal render reads.

    python bounce/clips/little_cloud/sound.py            (again after every change of voices or animation)

Writes assets/sfx/f5_*.wav (worked out here from numbers, no outside material; the friends' giggles are cut from takes/snd),
sfx_extra.json (steps, hops and landings come from foley.py by themselves), sound_events.tsv (what hangs on which word) and
audio/music.flac (mix.py picks it up).
The friends' blows and breaths are the exception: they follow the picture, so their film seconds stand in one list, BLOWS. Everything else has no typed
time: w(line, word) and e(line, word) are the start and the end of a spoken word (timings.json), and the small numbers added are
those of the picture's contacts in studio/reviews/little_cloud/mkplan.py (branch little_cloud_layout). To move one effect, change its row in effects().
Mix film 5 with MUSIC_DB=18: the music then lies as far under the lines as in film 4.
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
LINES = [ln["text"].split() for ln in json.load(open(os.path.join(CLIP, "voice_lines.json"), encoding="utf8"))["lines"] if not ln.get("off")]
W0 = np.cumsum([0] + [len(q) for q in LINES])
SECS = TM["duration"]
w = lambda n, k=0: TM["times"][W0[n - 1] + k][0]                                  # noqa: E731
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
    c = [(0, -1), (w(4) - .6, 0), (w(4) - .4, -4), (e(4), -3), (w(5) + .3, 0), (e(7, 2), 0), (w(7, 3) - .1, -8), (w(7, 3) + .3, -3), (w(10), 0),
         (T_MISO - .25, 0), (T_MISO + .02, -12), (w(14) - .2, -9), (e(14), -7), (w(15), -4), (w(17) - .3, -4), (w(17), -6), (e(17), -6), (w(18), -3), (w(19), 0), (e(19), 0),
         (e(20), -3), (T_IN - .05, -9), (T_PFFF - .08, -20), (T_PFFF + .34, -20), (w(21) + .1, -5), (HOME - .15, -4), (HOME, 2.5), (e(22), 2.5), (w(23), -1), (e(23), -1), (w(24), 0), (e(24), 1.5), (e(24) + .15, 6), (SECS, 9)]
    c = [q for i, q in enumerate(c) if i == 0 or q[0] > c[i - 1][0]]
    out *= 10 ** (np.interp(np.arange(len(out)) / SR, *zip(*c)) / 20)
    os.makedirs(os.path.join(CLIP, "audio"), exist_ok=True)
    sf.write(os.path.join(CLIP, "audio", "music.flac"), (out / abs(out).max() * .7).astype(np.float32), SR, subtype="PCM_16")


# ------------------------------------------------------------------ the effect list: time, what it hangs on, name, gain (1 = 5 dB over the voice's mean level), length
def effects():
    L = []

    def at(t, tied, name, g, *d):
        L.append((round(max(0, t), 3), tied, name, g) + d)
    for i, t in enumerate((0.0, 17.0, 34.0)):
        at(t, "bed, own wind", "f5_breeze", .08)
    at(w(1) + .06, "line 1 Plop!", "f5_bump", .62)
    at(w(2, 5) + .06, "line 2 'already?': the eyes pop out", "f5_pop_eyes", .22)
    at(w(3, 3) + .06, "line 3 'cloud!': it jumps", "f5_eep", .30)
    at(w(3, 3) + .46, "0.4 s later: it sits on Pipo's head", "f5_bump_small", .34)
    at(w(4) - .40, "gap before line 4: it looks up", "f5_mm_ask", .40)
    at(w(7) - .50, "before line 7: Bomi breathes in", "f5_breath_trunk", .22)
    for t, shot, who, name, g in blows():
        at(t, "BLOWS, shot %d: %s" % (shot, who), "f5_" + name, g)
    at(w(7, 3) - .26, "just before 'plop!': it falls", "f5_fall", .13)
    at(w(7, 3) + .03, "line 7 'plop!': on Bomi's head", "f5_bump", .55)
    at(w(11) - .28, "before line 11: on her nose", "f5_bump_small", .40)
    at(w(11) - .04, "then on her chin", "f5_bump_small", .14)
    at(T_MISO + .10, "the beard comes off", "f5_bump_small", .16)
    at(w(14) - .50, "before line 14: first sniffle", "f5_sniff_a", .34)
    at(w(14) - .27, "second sniffle", "f5_sniff_b", .28)
    at(T_RAIN, "0.43 s before line 14, until 'huh?'", "f5_rain", .17)
    at(w(15, 2) + .42, "after 'huh?': one last sniff", "f5_sniff_b", .16)
    at(e(15) + .02, "after line 15: the last drop", "f5_drop", .20)
    at(e(18) - .06, "end of line 18: they breathe in", "f5_breath_trunk", .24)
    at(HOME + .40, "after 'home!': happy clouds", "f5_mmm_home", .30)
    for t, tied, g, d in ((e(5) + .02, "gap after line 5", .06, .6), (e(9) - .05, "end of line 9", .05, .5), (e(12) + .05, "gap after line 12", .05, .6), (e(22) + .02, "gap after line 22", .07, .8)):
        at(t, tied, "bird", g, d)
    at(w(12, 1) - .05, "line 12, under Pipo's words: Bomi laughs with a closed mouth", "f5_hm_bomi", 0.0)          # OFF: the friends' wordless sounds wait. On = .17
    at(e(24) + .56, "after the last word: Pipo giggles", "f5_giggle_pipo", 0.0)      # OFF, as above. On = .62
    L.sort(key=lambda q: q[0])
    json.dump([[t, name, g, *d] for t, _, name, g, *d in L], open(os.path.join(CLIP, "sfx_extra.json"), "w"))
    with open(os.path.join(CLIP, "sound_events.tsv"), "w", encoding="utf8") as f:
        f.write("start_s\tsound\tgain\thangs on\n" + "".join("%.2f\t%s\t%.2f\t%s\n" % (t, name, g, tied) for t, tied, name, g, *_ in L))
    return L


if __name__ == "__main__":
    make(), voices(), tune()
    miss = {q[2] for q in effects() if not glob.glob(os.path.join(LIB, q[2] + ".wav")) + glob.glob(os.path.join(LIB, q[2] + "_[0-9]*.wav"))}
    print("done", "MISSING %s" % miss if miss else "")
