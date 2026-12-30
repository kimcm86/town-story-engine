"""The lip tools for a friend with a beak (Pipo, film 5, 2026-12-30). tools/lip_edge.py and tools/lip_even.py tell the inside of the mouth
from the skin by its red paint (red over green); an orange beak is as red as that, so they took the whole beak for mouth. Here the inside
is what is dark (the lining) or pink (the tongue: as much blue as green). Both tools run unchanged with this `inside`:
    blender -b --python tools/lip_beak.py -- edge <in.blend> <out.blend>        (SMOOTH, AT, WIDE as lip_edge.py)
    blender -b --python tools/lip_beak.py -- even <in.blend> <out.blend>        (KEYS, REST, SKIN, IN, BLUR, SOFT as lip_even.py)"""
import os
import sys

import numpy as np


def inside(c):
    return np.clip(np.maximum((0.95 - c[:, 0]) / 0.35, (c[:, 2] / np.maximum(c[:, 1], 1e-4) - 0.35) / 0.4), 0, 1)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    a = sys.argv[sys.argv.index("--") + 1:]
    name = {"edge": "lip_edge.py", "even": "lip_even.py"}[a[0]]
    src = open(os.path.join(here, name)).read()
    old = src[src.index("def inside(c):"):src.index("def rings(" if a[0] == "edge" else "def far(")]
    sys.argv = [name, "--"] + a[1:]
    exec(compile(src.replace(old, "from lip_beak import inside\n\n\n"), os.path.join(here, name), "exec"), {"__name__": "__main__"})
