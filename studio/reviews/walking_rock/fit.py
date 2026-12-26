"""Numbers, no pictures: how big must the shell be? python3 fit.py
For a shell k (wider/longer), h (higher), p (roundness): slope and unevenness under two seats 2*gx apart and the drum."""
import numpy as np
import rockrig as RR

S = RR.SIZE


def patch(sh, x, y, r):
    """plane through the shell under a round footprint: slope in degrees, and how far the shell leaves that plane"""
    a, q = np.meshgrid(np.linspace(0, 2 * np.pi, 24, endpoint=False), np.linspace(0.2, 1, 5))
    X, Y = x + r * (q * np.cos(a)).ravel(), y + r * (q * np.sin(a)).ravel()
    Z = sh.top(X / S, Y / S) * S
    A = np.stack([X - x, Y - y, np.ones_like(X)], 1)
    c = np.linalg.lstsq(A, Z, rcond=None)[0]
    return np.degrees(np.arctan(np.hypot(c[0], c[1]))), np.ptp(Z - A @ c), Z.min(), c


if __name__ == "__main__":
    print("shell w x l x h (studs)   seat slope / uneven   drum slope / uneven")
    for k, h, p in ((1, 1, 2), (1.5, 2.0, 2.6), (1.6, 2.2, 2.6), (1.8, 2.5, 2.6), (1.8, 2.65, 3.6), (1.9, 2.65, 3.6), (2.0, 2.65, 3.6), (2.1, 2.65, 3.6)):
        sh = RR.Shell(k, h, p)
        a, b = patch(sh, 1.45, -0.45, 0.6), patch(sh, 0, 0.75, 0.68)
        print("k%.1f h%.1f p%.1f  %.2f x %.2f x %.2f   %4.1f deg / %.2f   %4.1f deg / %.2f" % (
            k, h, p, 2.8 * k * S, 2.4 * k * S, sh.top(np.array(0.0), np.array(0.0)) * S, a[0], a[1], b[0], b[1]))
