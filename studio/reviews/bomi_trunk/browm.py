# python3 browm.py <friend> <present png> <new png> [frame-kind rest|raised]: brow masks, width/height/area/overlap
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
n, po, pn = sys.argv[1:4]
COL = {"sori": ((165, 120, 88), (250, 228, 210)), "pado": ((48, 140, 14), (120, 220, 10))}[n]
def mask(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(float)
    db = np.sqrt(((a - COL[0]) ** 2).sum(2)); ds = np.sqrt(((a - COL[1]) ** 2).sum(2))
    m = (db < 60) & (db < ds)
    lab, k = ndi.label(m); out = []
    for i in range(1, k + 1):
        ys, xs = np.where(lab == i)
        if 150 < len(ys) < 6000 and ys.max() < 420 and (xs.max() - xs.min()) > 1.3 * (ys.max() - ys.min()):
            out.append((xs.min(), xs.max(), ys.min(), ys.max(), len(ys), lab == i))
    return sorted(out, key=lambda t: t[0])
A, B = mask(po), mask(pn)
for nm, L in (("present", A), ("new", B)):
    for t in L: print(nm, "x %d-%d (w %d) y %d-%d (h %d) area %d" % (t[0], t[1], t[1]-t[0]+1, t[2], t[3], t[3]-t[2]+1, t[4]))
for a in A:
    for b in B:
        o = (a[5] & b[5]).sum()
        if o: print("pair: width %.0f%% height %.0f%% area %.0f%% overlap of present %.0f%% top dy %d" % (100*(b[1]-b[0]+1)/(a[1]-a[0]+1), 100*(b[3]-b[2]+1)/(a[3]-a[2]+1), 100*b[4]/a[4], 100*o/a[4], b[2]-a[2]))
