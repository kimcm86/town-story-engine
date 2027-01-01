"""Film 6, the narrator's one line "Big feet! Little feet!": low, then high. Kokoro af_heart, cut and joined (as lc_narrator.py).

    python3 studio/audio/tools/sf_narrator.py <clip>      -> <clip>/takes/nar/19.wav

Said as written, "Big" comes out high and "Little" low. Said the other way round, the same voice gives "Little feet?" high and "Big feet!" low:
so the two halves only change places. No pitch is changed.
"""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "audio_tools"))
import lips  # noqa: E402

R = 24000
y = np.asarray(lips.model().create("Little feet? Big feet!", voice="af_heart", speed=.9, lang="en-us")[0], float)
loud = lambda x: np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same"))  # noqa: E731


def half(a, b):
    x = y[int(a * R):int(b * R)].copy()
    x[:60] *= np.linspace(0, 1, 60)
    x[-240:] *= np.linspace(1, 0, 240)
    k = np.nonzero(loud(x) > .006)[0]
    return x[max(0, k[0] - 60):k[-1] + 240]


z = lambda d: np.zeros(int(d * R))  # noqa: E731
out = os.path.join(sys.argv[1], "takes", "nar")
os.makedirs(out, exist_ok=True)
sf.write(out + "/19.wav", np.concatenate([z(.1), half(.789, 9), z(.17), half(0, .730), z(.1)]), R)
