"""kids_hill_sea: the kids_hill set with its far strip of sea switched on (saved set; metadata in kids_hill_sea.json).

Everything is built by kids_hill.py: the same hill, places and heights (bounce/core/hillmap.py). The only
differences: beyond the low hills on the -y side there is water from about y -300 to the horizon (a sand edge,
three far islands, glints that twinkle), and the far blue hills leave a gap there so it shows. Seen from the
ridge and the hilltop; from the foot the hills hide it. Use this set for a whole film that shows the sea once.
"""
import importlib.util
import os
import sys


def _hill():
    name = "setlib_kids_hill_base"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kids_hill.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def ground_z(x, y):
    return _hill().ground_z(x, y)


def ground_kind(x, y):
    return _hill().ground_kind(x, y)


def build(rng, lk):
    _hill().build(rng, lk, sea=True)
