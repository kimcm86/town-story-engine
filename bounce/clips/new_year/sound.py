"""Sound of the New Year special "The Big New Year Hug!": our own effects, our tune "First Snow" in a New Year arrangement, and the effect list the normal render reads.

    python3 bounce/clips/new_year/sound.py            (again after every change of voices or picture)
    cd bounce/clips/new_year && SFX_PHONE=1 MUSIC_DB=<the number it prints> python3 ../../../audio_tools/mix.py 51.68
    python3 audio_tools/sfx_phone.py bounce/clips/new_year

Writes assets/sfx/ny_*.wav, sfx_extra.json, sfx.json, sound_options.json, sound_events.tsv, amb.json and audio/music.flac. Times: picture_events.tsv (a copy of
branch new_year), the words of timings.json, and the four clock ticks TICKS. Level and room as in audio_tools/sfx_phone.py. The tools down to pad() are
those of film 6 (bounce/clips/sparkly_footprints/sound.py), and so is the tune (its bars put in
a new order and at new speeds; only the one bar at twelve and the single note at the star are new). Nothing was downloaded. sfx_src/ = film 6's raw snow
and cloth (earshot, cleared with film 6)."""
import csv
import glob
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

CLIP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(CLIP)))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import kids_tune as K  # noqa: E402

SR, LIB = 48000, os.path.join(ROOT, "assets", "sfx")
rs = np.random.RandomState(27)
N = lambda d: int(round(d * SR))                                                  # noqa: E731
T = lambda d: np.arange(N(d)) / SR                                                # noqa: E731
TM = json.load(open(os.path.join(CLIP, "timings.json"), encoding="utf8"))
SECS = TM["duration"]
TICKS = (0.25, 1.25, 42.69, 43.69)                                                # the vowels of "Three!", "Two!"; after "moving!"; "One!"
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
    sf.write(os.path.join(LIB, "ny_%s.wav" % name), (x / abs(x).max() * peak).astype(np.float32), SR, subtype="PCM_16")


def env(d, points):
    return np.interp(T(d), *zip(*points))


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


def burst(n, d, notes=(2, 7)):
    """a pinch of glitter: a loose handful of grains that thins out"""
    x = np.zeros(N(d + .2))
    for t in np.sort(rs.beta(1, 2.2, n) * d):
        add(x, grain(GLIT[rs.randint(*notes)], rs.uniform(.02, .05)), t, .4 + .6 * rs.rand())
    return room(x, .4, .2, 900, 6000)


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


# ------------------------------------------------------------------ the clock
def wood(f, decay=.03, d=.3, click=.25, body=.5, top=.28):
    """a small mallet on warm wood: three dull partials, a soft click, a round body under it"""
    t = T(d)
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (decay * q)) for r, a, q in ((1, 1, 1), (1.62, .5, .7), (2.71, top, .45)))
    x += body * np.sin(2 * np.pi * f * .31 * t) * np.exp(-t / .06)
    c = band(rs.randn(len(t)), 1800, 5200) * np.exp(-t / .003)
    return (x + click * c / abs(c).max()) * np.minimum(1, t / .0012)


def tick(f, ring=.16, d=.8, click=.35, top=.28):
    """the star of the film: a big kind clock. Little wheel first, then the warm wooden tick, and a breath of brass that hangs on"""
    x = np.zeros(N(d))
    add(x, wood(f * 2.3, .010, .08, .5, 0), 0, .30)
    add(x, wood(f, .042, .4, click, .7, top), .016)
    t = T(d - .03)
    add(x, (np.sin(2 * np.pi * K.hz("D6") * t) + .5 * np.sin(2 * np.pi * K.hz("G6") * t)) * np.exp(-t / .16) * np.minimum(1, t / .004), .018, ring)
    return room(x, .45, .16, 300, 3500)


def rattle(d, rate, f=900, k=1.5):
    """the hand trembles: small wooden taps, slower and softer until it stops (k > 0) or the other way (k < 0)"""
    x, s = np.zeros(N(d + .2)), 0.0
    while s < d:
        u = s / d
        add(x, wood(f * rs.uniform(.94, 1.06), .012, .09, .4, .2), s, ((1 - u) ** abs(k) if k > 0 else .35 + .65 * u) * rs.uniform(.8, 1))
        s += 1 / rate * (1 + (.8 * u if k > 0 else .6 * (1 - u)))
    return room(x, .25, .12, 400, 3000)


def creak(d, f0, f1, soft=1.0):
    """wood that gives a little: a row of tiny stick-slips through a wooden box, gliding like a small sigh. Never a groan"""
    t = T(d)
    u = t / d
    f = f0 + (f1 - f0) * np.sin(np.pi * u / 2) + 9 * np.sin(2 * np.pi * 3.1 * t)
    ph = np.cumsum(f) / SR
    saw = (1 - (ph % 1)) ** 6
    x = sum(a * band(saw, c * .88, c * 1.14) for c, a in ((520, .8), (880, 1), (1400, .6), (2200, .25 / soft)))
    return room(x * np.sin(np.pi * u ** .8) ** 1.2 * (1 + .25 * np.sin(2 * np.pi * 5.3 * t)), .3, .14, 300, 2600)


def ratchet(clicks, d):
    """the key turns: little pawl clicks, tr-r-r-rk. clicks: [(second, size)], size 1 = the wooden clack at the end of a turn"""
    x = np.zeros(N(d + .3))
    for s, a in clicks:
        add(x, wood(640 if a >= 1 else 1250 * rs.uniform(.96, 1.04), .026 if a >= 1 else .009, .2, .5, .5), s, a)
        add(x, ting("B6", .2)[:N(.2)], s, .05 * a)
    return room(x, .3, .14, 400, 3500)


def whistle(points, vib=.01, breath=.05):
    """a round slide whistle: [(second, Hz, 0..1)]"""
    t = T(points[-1][0])
    s, f, a = zip(*points)
    ph = 2 * np.pi * np.cumsum(np.exp(np.interp(t, s, np.log(f))) * (1 + vib * np.sin(2 * np.pi * 6 * t))) / SR
    return room((np.sin(ph) + .18 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + breath * band(rs.randn(len(t)), 900, 3000)) * np.interp(t, s, a), .3, .14, 400, 4000)


def rub(d, lo, hi, points):
    """something soft goes along something: wool, fur, a mitten, a seat on wood"""
    t = T(d)
    gr = .7 + .3 * np.interp(t * 30, np.arange(int(d * 30) + 9), rs.rand(int(d * 30) + 9))
    return band(rs.randn(len(t)), lo, hi, 1) * gr * np.interp(t, *zip(*points))


# ------------------------------------------------------------------ ice and water
def drop(note, d=.5):
    """one clear drop: a small bubble of sound that turns up at the end, and its ring"""
    f, t = K.hz(note), T(d)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * (1 - np.exp(-t / .03)))) / SR - 1) * np.exp(-t / .055) * np.minimum(1, t / .003)
    add(x, np.sin(2 * np.pi * f * 2 * T(.3)) * np.exp(-T(.3) / .09) * np.minimum(1, T(.3) / .004), .045, .25)
    return room(x, .5, .25, 600, 5000)


def glass(notes, gap=.05, d=.9):
    """ice sparkles: thin soft glass"""
    x = np.zeros(N(d))
    for i, n in enumerate(notes):
        t, f = T(.6), K.hz(n)
        add(x, (np.sin(2 * np.pi * f * t) * np.exp(-t / .16) + .3 * np.sin(2 * np.pi * 2.32 * f * t) * np.exp(-t / .06)) * np.minimum(1, t / .004), i * gap, .85 ** i)
    return room(x, .6, .22, 900, 7000)


def crackle(d, n):
    """ice crackles softly: tiny glass and dry grains in two or three loose bunches"""
    x = np.zeros(N(d + .1))
    for c in (.05, .45, .7):
        for s in c * d + np.abs(rs.normal(0, .06, n // 3)):
            f = np.exp(rs.uniform(7.0, 8.5))
            q = T(.05)
            add(x, np.sin(2 * np.pi * f * q) * np.exp(-q / rs.uniform(.002, .010)) * np.minimum(1, q / .0006), min(s, d), rs.uniform(.3, 1))
    return room(x, .3, .18, 900, 6500)


# ------------------------------------------------------------------ New Year
def chime(note, d=2.4):
    """the clock sings twelve: a big soft bell, felt hammer, its octave and a warm third far under it"""
    f, t = K.hz(note), T(d)
    x = sum(a * np.exp(-t / q) * (.6 * np.sin(2 * np.pi * f * r * t) + .4 * np.sin(2 * np.pi * f * r * 1.0016 * t + 1)) for r, a, q in ((.5, .5, .9), (1, 1, .7), (1.5, .2, .45), (2, .45, .4), (3.01, .18, .22), (4.1, .07, .12)))
    return room(x * np.minimum(1, t / .006), .9, .18, 400, 4500)


def firework(i, big=1.0):
    """a flower of light, no bang: a pillow of air that opens in a fortieth of a second, then coloured glitter that falls. Its glitter plays notes of the tune's chord"""
    d = 1.15 if big >= 1 else .8
    x, t = np.zeros(N(d + .3)), T(.55)
    n = band(rs.randn(len(t)), 260, 1300 + 250 * (i % 3), 1)
    a = np.minimum(1, t / .025) ** 1.5
    add(x, n / abs(n).max() * a * np.exp(-t / .09), 0, .9)
    add(x, np.sin(2 * np.pi * np.cumsum((210 + 25 * (i % 4)) * (.55 + .6 * np.exp(-t / .07))) / SR) * a * np.exp(-t / .13), 0, .8)
    notes = [K.hz(v) for v in (("G6", "B6", "D7"), ("E6", "G6", "B6"), ("D6", "G6", "D7"), ("B5", "E6", "G6"), ("G6", "A6", "D7"))[i % 5]]
    for s in np.sort(rs.beta(1.3, 2.6, int(26 * big)) * d):
        add(x, grain(notes[rs.randint(0, 3)] * rs.choice([1, 1, 2]) * rs.uniform(.995, 1.005), rs.uniform(.02, .06)), .05 + s, .30 * rs.uniform(.4, 1) * (1 - .6 * s / d))
    for s in rs.beta(1.3, 2.2, int(90 * big)) * d:
        q = T(.006)
        add(x, rs.randn(len(q)) * np.exp(-q / .0012), .05 + s, .10 * rs.rand() * (1 - .7 * s / d))
    return room(band(x, 120, 6500, 1), .5, .18, 300, 4000)


def glow(d, chord=("G4", "B4", "D5", "G5", "B5")):
    """warmth goes through the clock: a swell of soft bell tones, no strike"""
    x, t = np.zeros(N(d)), T(d)
    for i, m in enumerate(chord):
        x += .88 ** i * np.sin(2 * np.pi * K.hz(m) * t + i) * (1 + .25 * np.sin(2 * np.pi * (4 + .6 * i) * t + i)) * np.sin(np.pi * np.clip((t - .05 * i) / (d - .05 * i), 0, 1) ** .6) ** 1.4
    return room(x, .5, .22, 500, 5000)


def clap(i):
    """two soft mittens"""
    t = T(.12)
    n = band(rs.randn(len(t)), 650 + 60 * i, 2300 + 150 * i) * np.exp(-t / .016) * np.minimum(1, t / .002)
    return room(n / abs(n).max() + .35 * np.sin(2 * np.pi * (430 + 20 * i) * t) * np.exp(-t / .02) * np.minimum(1, t / .002), .2, .12)


def kiss():
    """a small kiss without a voice: lips part (a tiny pop that slides up), then it flies off as a soft breath with a little heart bell on it"""
    x, t = np.zeros(N(.9)), T(.075)
    add(x, np.sin(2 * np.pi * np.cumsum(900 + 1500 * (t / .075) ** 1.6) / SR) * np.sin(np.pi * t / .075) ** .8, 0, .9)
    p = T(.03)
    add(x, band(rs.randn(len(p)), 1200, 4200) * np.exp(-p / .004), .070, .5)
    u = T(.45) / .45
    add(x, band(rs.randn(len(u)), 700, 2600, 1) * np.sin(np.pi * u) ** 2, .12, .45)
    add(x, ting("B6", .4), .20, .45)
    add(x, ting("D7", .4), .30, .35)
    return x


def toot():
    """Bomi's trunk goes up: a tiny soft horn, two quick notes"""
    x = np.zeros(N(.45))
    for s, f, d in ((0, 392, .10), (.12, 587.3, .22)):
        t = T(d)
        ph = 2 * np.pi * np.cumsum(f * (1 - .10 * np.exp(-t / .02))) / SR
        add(x, sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 7)) * np.minimum(1, t / .015) * np.minimum(1, (d - t) / .05), s)
    return room(band(x, 300, 2600, 1), .25, .12)


def rocket(d=.36):
    u = T(d) / d
    return room(.7 * np.sin(2 * np.pi * np.cumsum(620 + 800 * u ** .8) / SR) * np.sin(np.pi * u ** .7) ** 1.3 + .5 * band(rs.randn(len(u)), 900, 3200, 1) * np.sin(np.pi * u) ** 1.5, .3, .15, 500, 4000)


def air(d=12.0):
    """a still winter night: very soft wind"""
    n = N(d)
    x = band(rs.randn(n + SR), 250, 1100, 1)
    x[:SR] = x[:SR] * np.linspace(0, 1, SR) + x[n:n + SR] * np.linspace(1, 0, SR)
    return x[:n] * (1 + .4 * np.sin(2 * np.pi * np.arange(n) / n * 2))


KEY0, KEY1 = ev(7, "key starts"), ev(8, "key stops")
NECK = ev(18, "neck grows"), ev(18, "cheek touches")


def make():
    save("tick", tick(760), fade=.2)
    save("tick_open", tick(900, .22, .8, .5, .6), fade=.2)                          # the two that fall on "Three!" and "Two!": the same clock, with more of the wood's upper notes, where the vowels leave room
    save("tock_open", tick(860, .30, .8, .7, .9), fade=.2)
    save("tock", tick(640), fade=.2)
    x = np.pad(tick(700, .25, 1.0), (0, N(1.0)))
    add(x, wood(1400, .03, .3, .3, 0), .016, .5)
    save("tick_twelve", x, fade=.3)
    save("rattle_stop", rattle(.60, 15, 1250), fade=.05)
    save("rattle_wake", rattle(1.75, 11, 1000, -1), fade=.1)
    for i, f in enumerate((520, 560)):
        save("pat_%d" % i, room(wood(f, .035, .25, .10, .8) + np.pad(rub(.06, 500, 2000, [(0, 1), (.06, 0)]), (0, N(.25) - N(.06))) * .25, .25, .12), fade=.05)
    save("ice_ping", glass(("B6",), d=.7), fade=.1)
    save("ice_bell", glass(("G6", "D7", "B7"), .07, 1.2), fade=.2)
    save("ice_tick", glass(("E7",), d=.4)[:N(.35)], fade=.1)
    save("ice_crackle", crackle(.6, 36), fade=.05)
    x = np.pad(rub(.34, 900, 4200, [(0, 0), (.08, .6), (.28, 1), (.34, 0)]) * .5, (0, N(.8)))
    for s, m in ((.27, "D7"), (.33, "B6"), (.39, "E7"), (.48, "G6")):
        add(x, glass((m,), d=.6), s, .55)
    save("ice_off", x, fade=.2)
    for m in ("G5", "B5", "D6", "G6"):
        save("drop_" + m, drop(m), fade=.1)
    save("flap_a", flap(1), fade=.02)
    save("flap_b", flap(2, .56), fade=.02)
    save("creak_pull", creak(.80, 62, 105), fade=.05)
    save("creak_sigh", creak(.75, 120, 66, 2), fade=.08)
    d = ev(6, "sits down") - ev(6, "slips")
    save("slide", whistle([(0, 980, 0), (.05, 940, .7), (d * .7, 480, .8), (d, 340, 0)], .005, .1) + .45 * np.pad(rub(d, 500, 2600, [(0, 0), (.06, 1), (d * .8, 1), (d, 0)]), (0, N(.3))), fade=.05)
    x = np.pad(puff(.6, 1.15), (0, N(.25)))
    add(x, crunch("mid", 0, 1.2, .5), 0, .8)
    save("flop", x, fade=.1)
    for i in range(3):
        x = np.pad(puff(.35, .75 + .1 * i), (0, N(.1)))
        add(x, crunch("small", i, .9, 0), 0, .5)
        save("plop_%d" % i, x, fade=.05)
    turns = [KEY0, ev(8, "key turns", 0), ev(8, "key turns", 1), ev(8, "key turns", 2), KEY1]
    ck = [(0, 1.0)]
    for a, b in zip(turns, turns[1:]):
        m = max(2, int(round((b - a) / .088)))
        ck += [(a - KEY0 + (b - a) * j / m, .40 + .06 * j) for j in range(1, m)] + [(b - KEY0, 1.0)]
    save("ratchet", ratchet(ck, KEY1 - KEY0 + .1), fade=.1)
    save("clunk", room(wood(330, .05, .35, .25, 1) + .6 * np.pad(wood(520, .03, .32, .2, .4), (N(.03), 0))[:N(.35)], .3, .14), fade=.08)
    for i in range(4):
        save("snow_heavy_%d" % i, crunch("big", i, 1.10, .8), fade=.05)
        save("snow_mid_%d" % i, crunch("mid", i, .92, .35), fade=.05)
        save("snow_light_%d" % i, crunch("small", i, .80, .05), fade=.04)
    x = np.zeros(N(.8))                                                           # fifteen friends land, each a hair apart
    for k in range(15):
        add(x, crunch(("small", "mid", "big")[k % 3], k, rs.uniform(.85, 1.1), .3), rs.uniform(0, .16), rs.uniform(.4, .8))
    add(x, puff(.5, 1), .02, .8)
    save("snow_all", x, fade=.1)
    save("hug_one", rub(.55, 350, 1900, [(0, 0), (.12, 1), (.30, .5), (.40, .6), (.55, 0)]), fade=.1)
    x = np.zeros(N(1.0))
    for k in range(7):                                                             # many coats and scarves, one after the other
        add(x, rub(.5, 350, 2000 + 150 * k, [(0, 0), (.10, 1), (.5, 0)]), .06 * k, rs.uniform(.5, 1))
    save("hug_all", x, fade=.15)
    save("glow_small", glow(1.15, ("G4", "D5", "G5")), fade=.2)
    save("glow_big", glow(1.6), fade=.3)
    save("neck", whistle([(0, 392, 0), (.06, 420, .8), (NECK[1] - NECK[0] - .06, 940, 1), (NECK[1] - NECK[0], 988, 0)], .008, .05), fade=.05)
    x = np.pad(chime("G4", 1.8), (0, 0))
    add(x, handbell("G5", 1.4, 1.2), 0, .35)
    save("star_bell", x, fade=.3)
    for m in ("G5", "D5", "B5"):
        save("chime_" + m, chime(m), fade=.4)
    save("rocket", rocket(), fade=.05)
    for i in range(5):
        save("firework_%s" % "abcde"[i], firework(i, .9), fade=.2)
    x = firework(0, 1.6)
    add(x, burst(30, 1.0), .12, .30)
    save("firework_big", x, fade=.3)
    for k, ms in (("a", ("D6", "G6")), ("b", ("E6", "B6"))):
        x = np.pad(ting(ms[0], .5), (0, N(.1)))
        add(x, ting(ms[1], .5), .07, .9)
        save("wink_" + k, x, fade=.1)
    save("kiss", kiss(), fade=.1)
    for i in range(3):
        save("clap_%s" % "abc"[i], clap(i), fade=.03)
    x = np.pad(handbell("G5", 1.2, 1.1), (0, 0))
    add(x, handbell("B5", 1.0, 1.1), .09, .8)
    save("heart", x, fade=.3)
    save("toot", toot(), fade=.05)
    save("air", air(), fade=.001)


# ------------------------------------------------------------------ the tune: "First Snow" of film 6 in a New Year arrangement: its bars, in a new order; new are only the D bar at twelve and the long G at the star
K.CH.update({"Gm": ["G3", "B3", "D4", "G4"], "Em": ["E3", "B3", "E4", "G4"], "C": ["C3", "G3", "C4", "E4"], "D": ["D3", "A3", "D4", "F#4"], "Bm": ["B2", "F#3", "B3", "D4"],
             "Am": ["A2", "E3", "A3", "C4"], "G/D": ["D3", "G3", "B3", "D4"]})
ROOT_ = {"Gm": "G2", "Em": "E2", "C": "C3", "D": "D3", "Bm": "B2", "Am": "A2", "G/D": "D2"}


# start, end of the bar in film seconds, chord, melody of film 6's bar, how it is played. A bar is a waltz bar; at 1 second it swings tick-tock, one foot on each half
DANCE = ev(10, "dancers land")
SQ = ev(17, "everybody squeezes")
STAR = ev(18, "cheek touches")
HAPPY = 45.29                                                                      # "Happy" opens
SONG = [(.25, 1.25, "Gm", "G4 . B4 . D5 .", "dance"), (1.25, 2.19, "Em", "B4 . . . G4 .", "dance"),                       # and the third bar does not come
        (8.15, 9.95, "C", "E4 . G4 . C5 .", "tip"),                                                                      # Wobi tries: on tiptoe, and it breaks off
        (12.85, 14.60, "Gm", "G4 . B4 . D5 .", "tip"), (14.60, 16.24, "Em", "B4 . . . G4 .", "tip"),                      # they wind the key: breaks off again
        (DANCE - 1, DANCE, "Gm", "G4 . B4 . E5 .", "dance"), (DANCE, DANCE + 1, "Gm", "B4 . D5 . G5 .", "dance"), (DANCE + 1, DANCE + 2, "Em", "E5 . D5 . B4 .", "dance"),
        (26.45, 28.50, "Em", "B4 . . . G4 .", "hush"), (28.50, 30.55, "C", "E4 . . . G4 .", "hush"),                      # Tavi hugs the clock
        (31.35, 32.84, "D", "A4 . . B4 A4 .", "hush"),
        (32.84, 32.84 + (SQ - 32.84) / 2, "Gm", "G4 . B4 . D5 .", "walk"), (32.84 + (SQ - 32.84) / 2, SQ, "D", "F#5 . . . D5 .", "walk"),
        (SQ, SQ + (STAR - SQ) / 2, "C", "C5 . E5 . G5 .", "calm"), (SQ + (STAR - SQ) / 2, STAR, "D", "F#5 . . . D5 .", "calm"),
        (STAR, STAR + 1.9, "Gm", "G5 . . . . .", "calm"),
        (TICKS[3], HAPPY, "D", "A4 . D5 . F#5 .", "up"),                                                                 # twelve: it comes back
        (HAPPY, HAPPY + 1.5, "Gm", "G4 B4 D5 . G5 .", "glow"), (HAPPY + 1.5, HAPPY + 3, "Em", "E5 . G5 . B5 .", "glow"), (HAPPY + 3, HAPPY + 4.5, "C", "G5 . E5 . C5 .", "glow")]
LAST = HAPPY + 4.5
STOPS = [(2.19, .10), (9.95, .25), (16.24, .08), (ev(10, "they stop") + .05, .08)]      # the band holds its breath: here, and so fast
# loudness over time, dB. It keeps its distance to the words itself (mix.py ducks it a little more)
CURVE = [(0, 1), (3, 1), (8, -5), (12, -5), (12.8, -3), (17, -3), (19, 2), (22.4, 2), (26.4, -2), (31.3, -2), (32.8, -1), (35.4, 1), (37.4, 1), (37.6, -2), (39.0, 0), (41.0, -3), (43.6, -3), (43.69, 2), (45.1, 2), (45.3, 0), (46.5, 0), (46.8, 2), (SECS, 2)]


def tune():
    out, r = np.zeros(N(SECS + 5)), np.random.RandomState(12)

    def put(x, t, g, loose=.005):
        add(out, x, max(0, t + r.uniform(-loose, loose)), g)
    for a, b, ch, mel, st in SONG:
        L, h, root = b - a, (b - a) / 6, K.hz(ROOT_[ch])
        for k, m in enumerate(mel.split()):
            if m != ".":
                put(celesta(K.hz(m)), a + k * h, dict(dance=.34, tip=.20, hush=.26, walk=.32, calm=.30, up=.34, glow=.36)[st])
                if st in ("up", "glow", "dance"):
                    put(celesta(K.hz(m) * 2, .8), a + k * h, .10)
                if st == "tip":
                    put(K.pluck(K.hz(m), .35, r, .35), a + k * h, .30)
        if st != "tip":
            put(pad(ch, L, {"hush": .6, "calm": .4}.get(st, .12)), a, dict(dance=.14, hush=.38, walk=.18, calm=.38, up=.30, glow=.42)[st], 0)
        if st == "dance":                                                          # two swings in a bar, and the clock's own wood keeps the time
            for j, f in ((0, 880), (3, 700)):
                put(wood(f, .028, .2, .2, .3), a + j * h, .24, 0)
                put(K.bass(root * (1 if j == 0 else 1.5), .4), a + j * h, .32)
                for n in K.CH[ch][1:]:
                    put(K.pluck(K.hz(n), .35, r, .35), a + (j + 2) * h, .13)
        elif st in ("walk", "up", "glow"):
            put(K.bass(root, .9), a, .34)
            put(K.bass(root * 2, .5), a, .12)
            for q in (1, 2):
                for j, n in enumerate(K.CH[ch][1:]):
                    put(K.pluck(K.hz(n), .6, r, .3), a + 2 * q * h + j * .014, .17 if q == 1 else .13)
        elif st == "calm":
            for j, n in enumerate(K.CH[ch]):
                put(K.pluck(K.hz(n), 2.0, r, .2), a + j * .05, .20)
            put(K.bass(root, 1.6), a, .24)
        if st == "glow":                                                           # a harp runs through the chord
            q = K.CH[ch][1:]
            for k, n in enumerate(q + [v[:-1] + str(int(v[-1]) + 1) for v in q]):
                put(K.pluck(K.hz(n), 1.2, r, .35), a + k * h, .15)
    put(pad("Gm", SECS - LAST + .5, .05), LAST, .50, 0)                             # the last chord stands until the picture ends
    for j, n in enumerate(("G3", "B3", "D4", "G4", "B4", "D5", "G5")):
        put(K.pluck(K.hz(n), 2.2, r, .3), LAST + .035 * j, .20)
    put(celesta(K.hz("G5"), 2), LAST, .36)
    put(celesta(K.hz("G6"), 1.5), LAST + .25, .16)
    put(K.bass(K.hz("G2"), 1.9), LAST, .34)
    out = out[:N(SECS)]
    t = np.arange(len(out)) / SR
    for s, f in STOPS:
        nxt = min(q[0] for q in SONG if q[0] >= s)
        out *= np.where((t >= s) & (t < nxt - .02), np.clip(1 - (t - s) / f, 0, 1) ** 2, 1)
    out *= 10 ** (np.interp(t, *zip(*CURVE)) / 20)
    out = band(out, 60, None)
    out = out / abs(out).max() * .7
    sf.write(os.path.join(CLIP, "audio", "music.flac"), out.astype(np.float32), SR, subtype="PCM_16")
    # mix.py measures the whole file, silences too. This is the number that puts the music, where it plays, 12 dB under the voice
    c = np.sqrt(np.maximum(0, uniform_filter1d(out ** 2, N(.2))))
    on = c > c.max() * 10 ** (-26 / 20)
    return 12 - 20 * np.log10(np.sqrt(np.mean(out ** 2)) / np.sqrt(np.mean(out[on] ** 2)))


# level = dB against the voice on a phone: story -3..+2, supporting -10..-5, background under -18. room = distance to a word spoken at that moment (never nearer than 6)
def effects():
    L = []

    def at(t, tied, name, level, d=None, room=-6.5, g=.3):
        L.append((round(max(0, t), 3), tied, "ny_" + name, g, d, level, min(room, -6.5)))
    at(TICKS[0], "the hand jumps to ten", "tick_open", 1, room=-7)
    at(TICKS[1], "the hand jumps to eleven", "tock_open", 1, room=-7)
    for s, k in ((.06, "light"), (.62, "light")):
        at(ev(1, "no tick") + s, "all lose their balance: feet in snow", "snow_" + k, -13, room=-10)
    at(ev(2, "hand shakes"), "the hand shakes, weaker and weaker", "rattle_stop", -1, room=-8.4)
    at(ev(2, "blue glint"), "a blue glint runs along the hand", "ice_ping", -5)
    at(ev(3, "palm"), "Pado's palm on the clock", "pat", -6)
    t = ev(4, "Wobi flies")
    for k in range(4):
        at(t + .04 + .165 * k, "Wobi flies in", "flap_" + "ab"[k % 2], -4, room=-8)
    at(ev(5, "takes the big hand"), "Wobi takes the big hand", "ice_tick", -5)
    t = ev(5, "he pulls")
    at(t + .03, "he pulls with all his strength", "creak_pull", -3, room=-8)
    for k in range(2):
        at(t + .24 + .2 * k, "he pulls: flaps", "flap_" + "ab"[k % 2], -5, room=-14)
    at(ev(6, "slips"), "he slides down the clock", "slide", -3)
    at(ev(6, "sits down"), "he sits down in the snow", "flop", 0)
    at(ev(6, "lump") + .02, "a lump of snow on his head", "plop", -3)
    at(KEY0, "the key turns: ratchet and four clacks", "ratchet", -2, room=-9)
    at(KEY1 + .01, "the key stops", "clunk", 0)
    for k, s in enumerate((0, .13, .29)):
        at(ev(8, "three heads") + s, "snow falls on head %d" % (k + 1), "plop", -3 + .5 * k)
    for s in (0, .5):
        at(ev(9, "sway") + .085 + s, "Moko sways: his foot", "snow_mid", -12, room=-9)
    for k in range(4):
        t = ev(10, "land on the beat", k)
        for j, (kind, lv) in enumerate((("heavy", -5), ("mid", -7), ("light", -8), ("mid", -9))):
            at(t + (0, .012, .02, .16)[j], "the dancers land on beat %d" % (k + 1), "snow_" + kind, lv - 3)
    at(ev(11, "blue light"), "blue light on the dial", "ice_bell", -3)
    at(ev(12, "tiny shake"), "the hand shakes in the ice", "ice_crackle", -3, room=-9.5)
    at(25.50, "the ice glitters", "ice_ping", -7)
    at(ev(13, "palm"), "Tavi's palm on the cold clock", "hug_one", -9, d=.3)
    at(ev(13, "pat", 0), "pat", "pat", -4)
    at(ev(13, "pat", 1), "pat", "pat", -4)
    at(ev(14, "hugs") - .05, "Tavi hugs the clock", "hug_one", -5)
    at(ev(14, "hugs") + .06, "it gets warm", "glow_small", -9)
    at(ev(14, "a drop falls"), "one drop falls", "drop_D6", -1)
    at(ev(14, "second drop"), "a second drop", "drop_G6", -3)
    at(ev(15, "hops") + .30, "Somi lands", "snow_light", -11)
    t, e_ = ev(16, "they run"), ev(17, "all arms") - .05
    k = 0
    while t < e_:
        at(t, "they run through the snow", "snow_" + ("light", "mid", "light", "mid", "heavy")[k % 5], -12, room=-12)
        t, k = t + .098 + .017 * (k % 3), k + 1
    at(ev(17, "all arms"), "all arms close round the clock", "hug_all", -5)
    at(ev(17, "squeezes"), "everybody squeezes: the wood sighs", "creak_sigh", -4)
    at(ev(17, "squeezes") + .05, "it gets warm", "glow_big", -6)
    at(NECK[0], "Tali's neck grows", "neck", -4)
    at(NECK[1], "her cheek touches the star", "star_bell", -1)
    for m, n in (("first", "B5"), ("second", "D6"), ("third", "G6")):
        at(ev(19, m), m + " drop runs off the ice", "drop_" + n, -4)
    at(ev(20, "last ice") - .25, "the last ice slides off", "ice_off", -4)
    at(ev(20, "last ice") + .33, "the hand trembles again", "rattle_wake", -7, room=-9)
    at(TICKS[2], "the first tick is back", "tick", 2)
    at(TICKS[3], "the hand jumps onto the star", "tick_twelve", 3, room=-7)
    for s, n, lv in ((.06, "G5", -2), (.545, "D5", -1), (1.06, "G5", -1)):
        at(TICKS[3] + s, "twelve o'clock", "chime_" + n, lv)
    at(ev(21, "rocket"), "a rocket climbs", "rocket", -7)
    at(ev(21, "bursts"), "it writes 2027", "firework_big", -3)
    at(ev(22, "fifteen"), "fifteen friends land", "snow_all", -8, room=-9)
    small = [(ev(22, "Miso winks"), "wink_a", -3, "Miso winks"), (ev(22, "blows a kiss"), "kiss", -1, "Lolo blows a kiss"), (ev(22, "Moko lands"), "snow_heavy", -8, "Moko lands"), (ev(22, "heart"), "heart", -3, "Somi's heart"),
             (ev(22, "Pado lands"), "flop", -5, "Pado lands"), (ev(22, "trunk"), "toot", -4, "Bomi's trunk"), (ev(22, "Pipo lands"), "snow_mid", -9, "Pipo lands"), (ev(22, "Sori hops"), "snow_light", -9, "Sori hops"),
             (ev(22, "Sori hops") + .46, "snow_light", -9, "Sori hops again"), (ev(22, "Tavi lands"), "snow_mid", -9, "Tavi lands"), (ev(22, "winks again"), "wink_b", -3, "Miso winks again")]
    small += [(ev(22, "Tori claps") + .03 + .28 * k, "clap_" + "abc"[k], -1, "Tori claps %d" % (k + 1)) for k in range(3)] + [(ev(22, "Wobi flies") + .05 + .26 * k, "flap_" + "ab"[k % 2], -2, "Wobi flies up") for k in range(4)]
    for t, n, lv, tied in small:
        at(t, tied, n, lv)
    for k, t in enumerate(t for t, s, x in EV if s == 22 and x == "fireworks burst"):       # soft beside a small greeting sound, a little fuller where nothing else happens
        near = min(abs(t - q[0]) for q in small)
        at(t, "fireworks", "firework_" + "cadbe"[k % 5], -6 if near > .25 else -9, room=-9)
    for t in (46.79, 48.29, 49.79):
        at(t, "the clock sings on", "chime_" + ("B5" if t == 48.29 else "G5"), -9)
    L.sort(key=lambda q: q[0])
    rows = [[t, name, g, d, level, room] for t, _, name, g, d, level, room in L]
    for f in ("sfx_extra.json", "sfx.json"):                                         # the render writes sfx.json again from the first; here so that mix.py can run at once
        json.dump(rows, open(os.path.join(CLIP, f), "w"))
    json.dump([[0, SECS, "ny_air", 30]], open(os.path.join(CLIP, "amb.json"), "w"))
    json.dump({"foley": False}, open(os.path.join(CLIP, "sound_options.json"), "w"))
    with open(os.path.join(CLIP, "sound_events.tsv"), "w", encoding="utf8") as f:
        f.write("start_s\tsound\tphone_level_db\thangs on\n" + "".join("%.2f\t%s\t%s\t%s\n" % (t, name, level, tied) for t, tied, name, g, d, level, room in L))
    return L


if __name__ == "__main__":
    make()
    db = tune()
    miss = {q[2] for q in effects() if not glob.glob(os.path.join(LIB, q[2] + ".wav")) + glob.glob(os.path.join(LIB, q[2] + "_[0-9]*.wav"))}
    print("MUSIC_DB=%.1f" % db, "MISSING %s" % miss if miss else "")
