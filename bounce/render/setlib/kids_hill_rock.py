"""kids_hill_rock: the kids_hill set dressed for "The Walking Rock" (saved set; metadata in kids_hill_rock.json).

Everything is built by kids_hill.py: the same hill, heights, ridge path, trees and flowers. The only differences:
  - the mushroom house stands on a small rise at HOUSE, where line 19's camera (in front of the riders, on Sori's side)
    sees it behind them; the ridge itself keeps its heights (checked: under 0.02 studs)
  - big flower clumps beside the ridge for lines 14 and 19 (CLUMPS), never on the path (7 studs stay free)
  - sight lanes: nothing tall stands between the cameras of lines 14 and 19 and the friends (LANES)
kids_hill itself is not touched: this file works on copies of kids_hill.py and hillmap.py under other names.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOUSE = (64.5, -36.0)          # on a small rise of its own (RISE), so that it looks out above the friends' heads
RISE = (64.5, -36.0, 9.5, 8.0, 6.5)
CLUMPS = [(107.0, 5.8), (128.5, 2.6), (119.0, -13.0), (131.0, -15.2), (104.5, -10.5)]          # beside the ridge path, 8 studs or more from its middle
BARE = [(119.0, -13.0)]          # not drawn: it stood in the shadow of a tree right before the camera of lines 17 and 18, a dull lump that looked see-through
FORM = 0.30                      # what looks down is this much darker (render/toonlib.py): without it flowers and grass in a cast shadow are one flat colour
PLAIN = ("cloud", "hill", "path", "smoke", "window", "sea")        # light things that stay as they are
LANES = [((117.0, 26.0), (106.0, -2.0), (128.0, -6.0)), ((160.0, -3.0), (139.0, -7.8), (112.0, -3.0))]      # camera, two points on the path


def _load(name, path):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _hill():
    m = _load("setlib_kids_hill_rock_base", os.path.join(HERE, "kids_hill.py"))
    if m.H.__name__ != "hillmap_rock":
        H = _load("hillmap_rock", os.path.join(os.path.dirname(os.path.dirname(HERE)), "core", "hillmap.py"))
        H.HOUSE = HOUSE
        H.RISES = H.RISES + [RISE]
        H.PADS = H.PADS + [(HOUSE[0], HOUSE[1], 5.0, 9.0)]
        m.H, m.ground_z = H, H.ground_z
        m.CLUMPS = m.CLUMPS + CLUMPS
        m.LANES = m.LANES + LANES
        m.BARE = BARE
        far = lambda p: (p[0] - HOUSE[0]) ** 2 + (p[1] - HOUSE[1]) ** 2 > 15.0 ** 2      # noqa: E731
        m.TREES, m.SAPLINGS = [t for t in m.TREES if far(t)], [t for t in m.SAPLINGS if far(t)]
    return m


def ground_z(x, y):
    return _hill().ground_z(x, y)


def ground_kind(x, y):
    return _hill().ground_kind(x, y)


def build(rng, lk):
    import bpy
    _hill().build(rng, lk)
    for m in bpy.data.materials:
        if m.name.startswith("kid_") and not any(w in m.name for w in PLAIN):
            m["form"] = FORM
