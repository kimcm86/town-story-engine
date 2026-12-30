"""Is the skin under an eye one smooth surface? Brightness along straight lines from just under the eye white down
to the cheek (skin only: choose the ends yourself), compared with its own smooth run.

    python3 tools/eye_line_check.py <picture> <x0,y0,x1,y1> [<x0,y0,x1,y1> ...]      (pixels)
    python3 tools/eye_line_check.py <picture> auto <x0,y0,x1,y1>      four lines under every eye white in that box
Prints for every line: the brightness at its ends (0..255), the largest step between neighbouring samples, and the
largest dip or bump against a smooth curve through the line (third-degree fit). A line, groove or ridge shows as a
dip/bump of several units; smooth skin stays near 1."""
import sys

import numpy as np
from PIL import Image


def profile(im, x0, y0, x1, y1, half=2):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    t = np.linspace(0, 1, n)
    px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    d = np.array([x1 - x0, y1 - y0], float)
    nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    acc = np.zeros(n)
    for k in range(-half, half + 1):                       # a 5 pixel wide stripe: the grain of the surface averages out
        xi = np.clip(np.round(px + k * nrm[0]).astype(int), 0, im.shape[1] - 1)
        yi = np.clip(np.round(py + k * nrm[1]).astype(int), 0, im.shape[0] - 1)
        acc += im[yi, xi]
    return acc / (2 * half + 1)


def check(path, line):
    im = np.asarray(Image.open(path).convert("RGB"), float) @ np.array([0.299, 0.587, 0.114])
    p = profile(im, *line)
    t = np.linspace(-1, 1, len(p))
    fit = np.polyval(np.polyfit(t, p, 3), t)
    return dict(ends=(round(float(p[0]), 1), round(float(p[-1]), 1)), step=round(float(np.abs(np.diff(p)).max()), 2),
                dip=round(float(np.abs(p - fit).max()), 2), n=len(p))


def auto_lines(path, box):
    """Four lines under every eye white inside box (x0, y0, x1, y1): they start 7 pixels under the white's lowest
    pixel of their column and go straight down half the eye's height."""
    im = np.asarray(Image.open(path).convert("RGB"), float)
    x0, y0, x1, y1 = [int(v) for v in box]
    w = im[y0:y1, x0:x1].min(2) > 235
    cols = w.sum(0) > 0
    out, i = [], 0
    while i < len(cols):
        if cols[i]:
            j = i
            while j < len(cols) and cols[j]:
                j += 1
            if j - i > 40:
                h = np.nonzero(w[:, i:j].sum(1))[0]
                for f in (0.15, 0.3, 0.7, 0.85):          # (not the middle: there the iris reaches the lid)
                    x = int(i + f * (j - i))
                    yb = np.nonzero(w[:, x])[0].max()
                    out.append((x0 + x, y0 + yb + 7, x0 + x, y0 + yb + 7 + 0.5 * (h.max() - h.min())))
            i = j
        else:
            i += 1
    return out


if __name__ == "__main__":
    if sys.argv[2] == "auto":            # auto <x0,y0,x1,y1 of the face part to look in>
        for ln_ in auto_lines(sys.argv[1], sys.argv[3].split(",")):
            print("%d,%d,%d,%d" % ln_, check(sys.argv[1], ln_))
        sys.exit()

    for a in sys.argv[2:]:
        print(a, check(sys.argv[1], [float(v) for v in a.split(",")]))
