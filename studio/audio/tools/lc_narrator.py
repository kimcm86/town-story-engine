"""Film 5, the narrator's three lines: Kokoro af_heart, cut and joined so that "up, up, up" really climbs and "plop" stays clear.

    python3 studio/audio/tools/lc_narrator.py <clip>      -> <clip>/takes/nar/01.wav, 07.wav, 21.wav

Said in one go, Kokoro's third "up" falls. So the three are taken from places where the same voice says it low, middle and high: no pitch is changed.
"""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "audio_tools"))
import lips  # noqa: E402

R = 24000
k = lips.model()


def cut(text, speed, a, b, fi=.004, fo=.012):
    y = np.asarray(k.create(text, voice="af_heart", speed=speed, lang="en-us")[0], float)[int(a * R):int(b * R)].copy()
    i, o = int(fi * R), int(fo * R)
    y[:i] *= np.linspace(0, 1, i)
    y[-o:] *= np.linspace(1, 0, o)
    return y / (np.convolve(y ** 2, np.ones(480) / 480, "same") ** .5).max()


def z(d):
    return np.zeros(int(d * R))


low, mid, high = cut("Up? Up? Up!", 1.0, .28, .61), cut("Up, up, up... plop!", 1.0, .05, .272), cut("Up, up, up... plop!", 1.0, .275, .475)
plop, plop2, home = cut("It went, plop!", .95, .43, 1.0), cut("The cloud went plop!", .95, .76, 1.28), cut("They are home!", .85, .42, 1.03, .02, .05)
J = np.concatenate
out = os.path.join(sys.argv[1], "takes", "nar")
os.makedirs(out, exist_ok=True)
sf.write(out + "/01.wav", J([z(.1), plop * .18, z(.1)]), R)
sf.write(out + "/07.wav", J([low * .13, z(.08), mid * .15, z(.08), high * .17, z(.34), plop2 * .17]), R)
sf.write(out + "/21.wav", J([low * .09, z(.10), mid * .105, z(.10), high * .12, z(.16), home * .15]), R)
