"""kids_hill_cloud: the hill with the sea (kids_hill_sea) dressed for film 5 "Pipo's Tiny Puff", which plays on the hilltop
(saved set; metadata in kids_hill_cloud.json). The same ground, places and heights (bounce/core/hillmap.py).

The only differences: between each camera of the VP's layout and the friends it shows there is no tree, sapling, bush, flower
clump, fern or rock (two saplings and the big clump by the top are gone); within 9 studs of the hilltop and round the three
planted tulips there is no flower, only low grass, so nothing hides feet, the cloud's shadow or the tulips. The tulips
themselves are not part of the set (render/cloudbits.py: one of them is left out in shots 1 and 3).

LANES comes from studio/reviews/little_cloud_props/lanes.py <layout.json> (camera, left end, right end): make it again when
the layout's cameras move by more than a few studs."""
import importlib.util
import os
import sys

LANES = [((187.7, 6.5), (178.9, -11.3), (186.5, -13.4)),
         ((174.6, 17.3), (173.5, -20.2), (188.5, -17.1)),
         ((188.8, 4.4), (171.6, -12.4), (185.5, -17.5)),
         ((201.4, 14.7), (169.7, -9.5), (185.6, -21.9)),
         ((170.9, 12.8), (177.8, -20.3), (188.9, -15.8)),
         ((139.1, 9.0), (179.4, -24.4), (188.2, -9.2)),
         ((164.1, 6.9), (174.0, -21.2), (188.5, -11.0)),
         ((168.4, 0.3), (171.4, -19.7), (188.9, -13.3)),
         ((163.9, -1.8), (172.9, -22.0), (188.5, -11.0)),
         ((167.2, 10.7), (174.0, -21.2), (188.9, -10.7)),
         ((174.9, 8.0), (171.9, -7.1), (184.4, -3.8)),
         ((166.9, 19.9), (175.6, -20.8), (189.0, -15.5)),
         ((189.1, 5.3), (174.3, -11.7), (186.0, -18.4)),
         ((175.7, 22.2), (174.3, -18.6), (188.3, -16.6)),
         ((189.1, 6.7), (179.1, -9.6), (186.4, -12.3)),
         ((171.1, 21.3), (174.7, -19.8), (188.5, -16.1)),
         ((139.7, 9.9), (181.8, -25.0), (190.9, -9.1)),
         ((175.7, 17.5), (172.9, -21.5), (188.4, -19.8)),
         ((188.3, 7.5), (172.4, -17.9), (186.0, -21.5)),
         ((174.9, 16.8), (170.5, -19.6), (191.5, -16.0)),
         ((177.9, 13.1), (172.9, -19.3), (189.8, -15.8)),
         ((178.1, 8.6), (172.7, -19.0), (189.7, -16.0)),
         ((175.8, 14.1), (172.7, -18.5), (189.6, -15.5))]   # shots 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 22, 23, 24 start, 24 end
BARE = [(180.0, -14.0, 9.0), (185.0, -7.8, 3.5)]          # the hilltop, the tulips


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
    h = _hill()
    h.FILM_LANES, h.FILM_BARE, h.FILM_NO_FLOWER = list(LANES), list(BARE), ("clover",)
    h.PATH_EDGE = True                                     # no notches in the path's rim (S11, S19 at full size)
    try:
        h.build(rng, lk, sea=True)
    finally:
        h.FILM_LANES, h.FILM_BARE, h.FILM_NO_FLOWER = [], [], ()
        h.PATH_EDGE = False
