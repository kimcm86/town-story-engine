"""Three checks sfx_phone.py does not make, on the finished mix.   SFX_PHONE=1 MUSIC_DB=<number> python3 bounce/clips/new_year/sound_check.py
1 all effects TOGETHER against the word spoken at that moment (they must stay 6 dB under it)   2 the small sounds of the greeting against all the other effects and the
music   3 no bang: how fast and how high the finished sound rises in 10 ms, the loudest moments, and the music's distance to the voice"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

CLIP = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(CLIP, "..", "..", "..", "audio_tools")
sys.path.insert(0, TOOLS)
import sfx_phone as P  # noqa: E402

SR = P.SR
f = os.path.join(CLIP, "audio", "_c.npz")
subprocess.run([sys.executable, os.path.join(TOOLS, "mix.py"), "51.68"], cwd=CLIP, check=True, env=dict(os.environ, SFX_STEMS="audio/_c.npz"), stdout=subprocess.DEVNULL)
Z = np.load(f)
os.remove(f)
ev = json.load(open(os.path.join(CLIP, "sfx.json")))
vo, n = Z["vo"], len(Z["vo"])
E = np.zeros(n)
for k, q in enumerate(ev):
    i, x = int(q[0] * SR), Z["e%d" % k]
    E[i:i + len(x)] += x[:n - i]
ph = P.Phone(vo)
word, now = ph.word, P.run(P.hp(vo))[::480]
speaks = (now > ph.ref * P.amp(-14)) & np.isfinite(word)
g = P.db(P.run(P.hp(E))[::480][:len(word)] / word)[speaks]
t = np.arange(len(word))[speaks] / 100
print("1 effects together against the word: nearest %.1f dB at %.2f s; nearer than 6 dB in %d of %d hundredths: %s" % (g.max(), t[g.argmax()], (g > -6).sum(), len(g), sorted({round(float(v), 1) for v in t[g > -6]})))
B = [butter(2, b, "band", fs=SR, output="sos") for b in P.BANDS]
print("2 greeting: how far each small sound stands out of everything else (dB, best part of the hearing)")
for k, q in enumerate(ev):
    if q[0] > 46.5 and "firework" not in q[1] and "chime" not in q[1]:
        i, x = int(q[0] * SR), Z["e%d" % k]
        x = x[:n - i]
        rest = E + Z["music"] + vo
        rest[i:i + len(x)] -= x
        a, z = max(0, i - 4800), min(n, i + len(x) + 4800)
        X = np.pad(x, (i - a, z - i - len(x)))
        print("   %6.2f %-16s %5.1f" % (q[0], q[1], max(float(np.max(P.db(P.run(sosfiltfilt(b, X)) / (P.run(sosfiltfilt(b, rest[a:z])) + 1e-5))[P.run(X) > P.run(X).max() / 2])) for b in B)))
y = P.rd(os.path.join(CLIP, "audio", "final_audio.wav"))[:n]
e = np.sqrt(uniform_filter1d(y ** 2, 480))[::480]
L = P.db(np.sqrt(uniform_filter1d(y ** 2, 19200)))[::4800]
k = np.argsort(L)[::-1]
print("3 highest sample %.1f dB; loudest 0.4 s: %s" % (P.db(np.abs(y).max()), ", ".join("%.1f s %.1f dB" % (v / 10, L[v]) for v in k[:6])))
quiet = np.array([(now[int(q[0] * 100):int(q[0] * 100) + 8] < ph.ref * .1).all() for q in ev])
for q in [q for q, w_ in zip(ev, quiet) if w_ and ("firework" in q[1] or "tick" in q[1])]:
    a = int(q[0] * 100)
    s = e[a:a + 15]
    print("   %6.2f %-18s peak of 10 ms %.1f dB, from a fifth to the top in %d ms" % (q[0], q[1], P.db(s.max()), 10 * (s.argmax() - np.argmax(s > s.max() / 5))))
m, sp = P.run(Z["music"])[::480], now > ph.ref * P.amp(-14)
vr = P.db(np.sqrt(np.mean(vo[np.abs(vo) > .01] ** 2)))
on = m > m.max() * .05
print("  music under the voice's mean: %.1f dB while somebody speaks, %.1f dB in the gaps" % (vr - P.db(np.sqrt(np.mean(m[on & sp] ** 2))), vr - P.db(np.sqrt(np.mean(m[on & ~sp] ** 2)))))
for a, b in ((2.5, 7.9), (16.6, 18.9), (22.3, 26.3)):
    print("  music %.1f-%.1f s: loudest %.0f dB under the voice" % (a, b, vr - P.db(m[int(a * 100):int(b * 100)].max())))
