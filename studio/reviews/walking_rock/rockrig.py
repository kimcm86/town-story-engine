"""Grey test rig for "walking_rock" (2026-12-26): Duru as the rock. Pure python + numpy.

Duru's approved model is NOT changed. The bake carries, for every frame, where each of his six joints stands (place,
turn, stretch along the limb) and a recipe for a TEST shell made from his own shell mesh; hook.py applies both while the
picture is drawn. Studs below are Duru's own units (his height factor 0.97 comes on top).
Root frame of the rock: x right, y the way he walks, z up, 0 = ground.
"""
import math

import numpy as np

PIV = {"Torso": (0, 0, 3.0), "Head": (0, 0, 2.55), "Left Arm": (-0.68, 0, 2.2), "Right Arm": (0.68, 0, 2.2),
       "Left Leg": (-0.42, 0, 0.8), "Right Leg": (0.42, 0, 0.8)}
RIM_Y, SC_Z = -0.37, 1.58            # rest pose: the plane of the rim's lower edge, the middle of the shell
SIZE = 0.97
# limb axis at rest: from the pivot to the middle of the sole / the fist's lowest point
TIP = {"Left Arm": (-0.466, 0.147, -1.279), "Right Arm": (0.466, 0.147, -1.279), "Left Leg": (0, 0.05, -0.81), "Right Leg": (0, 0.05, -0.81)}


def rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Shell:
    """k = how much wider and longer than the approved shell, h = how much higher, p = roundness of the top
    (2 = the approved curve, 2.8 = a boulder with a broader top)."""

    def __init__(self, k=1.0, h=1.0, p=2.0, arch=0.0, dome=None, flare=1.0):
        """dome = a real tortoise's round hill instead of h and p: its height over the rim plane; flare = how much of the
        approved brim's overhang is left"""
        self.k, self.h, self.p, self.arch, self.dome, self.flare = k, h, p, arch, dome, flare

    def hill(self, r):
        return 0.30 + (self.dome - 0.30) * (1 - (np.clip(r, 0, 1) * 0.985) ** 2.8) ** 0.62

    def gain(self, r):
        r = np.clip(r, 0, 0.97)
        return np.minimum(1.4, np.sqrt((1 - r ** self.p) / (1 - r ** 2)))

    def map(self, v):
        """rest mesh points of the approved shell -> points in the rock's frame with the rim on z = 0"""
        v = np.asarray(v, float)
        X, Y, Z = v[:, 0], RIM_Y - v[:, 1], v[:, 2] - SC_Z
        r = np.sqrt((X / 1.2) ** 2 + (Z / 1.08) ** 2)
        up = np.where(Y > 0, Y * self.h * self.gain(r), Y * 0.03)          # the closed underside becomes a flat plate
        x, y = X * self.k, Z * self.k
        if self.dome:
            y0 = np.sqrt(np.clip(1 - np.clip(r, 0, 1) ** 2, 0, None)) * 0.72 + 0.6 + RIM_Y
            up = np.where(Y > 0, Y * self.hill(r) / y0, Y * 0.03)
            q = np.where(r > 1, (1 + (r - 1) * self.flare) / np.maximum(r, 1e-6), 1)
            x, y = x * q, y * q
        if self.arch:                                       # the front edge arches over the neck, as on a real tortoise
            f = np.clip((y - 0.45 * self.k) / (0.75 * self.k), 0, 1)
            up = up + self.arch * np.exp(-(x / 1.22) ** 4) * f * f * (3 - 2 * f) * (1 - np.clip(up / 1.9, 0, 1)) ** 1.5
        return np.stack([x, y, up], 1)

    def top(self, x, y):
        """height of the dome over (x, y) above the rim plane (the approved dome: middle 0.6 behind, half depth 0.72)"""
        r = np.sqrt((np.asarray(x) / self.k / 1.2) ** 2 + (np.asarray(y) / self.k / 1.08) ** 2)
        if self.dome:
            return np.where(r < 1, self.hill(r), 0.0)
        d = np.sqrt(np.clip(1 - r ** 2, 0, None)) * 0.72 + 0.6 + RIM_Y
        return np.where(r < 1, np.maximum(d, 0) * self.h * self.gain(r), 0.0)


def quat(R):
    """rotation matrix -> (w, x, y, z)"""
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    i = int(np.argmax(np.diag(R)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(1e-9, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
    q = [0.0] * 4
    q[0] = (R[k, j] - R[j, k]) / s
    q[i + 1], q[j + 1], q[k + 1] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    return q


def aim(a, b):
    """smallest turn that takes direction a to direction b"""
    a, b = np.array(a, float) / np.linalg.norm(a), np.array(b, float) / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


ATT = {"Left Arm": (-1.15, 1.05, 0.62), "Right Arm": (1.15, 1.05, 0.62), "Left Leg": (-1.15, -1.05, 0.22), "Right Leg": (1.15, -1.05, 0.22)}


def pose(B, feet, head, k=1.8, tilt=None, stand=None):
    """B = (R, o): the shell's frame in the rock's root frame (o = the middle of the rim plane).
    feet: {limb: sole point in the root frame, or None = drawn in}. head: (place of the neck joint in the SHELL's frame,
    turn matrix in the root frame, scale). -> {part: (loc, quat, scale)} local to the parents hook.py has, and the stretch."""
    R, o = B
    out, stretch = {}, {}
    # the body lies on its tummy inside the shell: rest z -> forward, rest front -> down; tummy 0.05 above the plate
    RT = R @ rx(-90)
    c = o + R @ np.array([0, 0.0, 0.80])                      # rest point (0, 0, 1.5) sits here
    To = c - RT @ np.array([0, 0, 1.5 - 3.0])
    if tilt is not None:                                      # awake: the chest leans up out of the shell, carrying the neck
        RT = R @ rx(-90 + tilt)
        To = o + R @ np.array(head[0], float) - RT @ (np.array(PIV["Head"]) - np.array(PIV["Torso"]))
    out["Torso"] = (To, RT, 1.0)
    for n in ATT:
        a = To + RT @ (np.array(PIV[n]) - PIV["Torso"]) if tilt is not None and "Arm" in n else o + R @ (np.array(ATT[n]) * np.array([k / 1.8, k / 1.8, 1]))
        tip = np.array(TIP[n])
        if stand and "Leg" in n:                             # hind leg straight up from a flat sole: no lean, only turned out a little
            t_, s_ = stand
            Q = R @ rz(t_ * (1 if a[0] < 0 else -1))
            out[n], stretch[n] = (np.array(feet[n]) - Q @ (np.array([0.04 * np.sign(a[0]), 0.16, -0.819]) * s_), Q, s_), s_
            continue
        if feet.get(n) is None:                              # inside, folded up small
            out[n], stretch[n] = (o + R @ np.array([ATT[n][0] * 0.6, ATT[n][1] * 0.6, 1.25]), R, 0.8), None
            continue
        d = np.array(feet[n]) - a
        L = np.linalg.norm(d)
        s = L / np.linalg.norm(tip)
        out[n], stretch[n] = (a, aim(tip, d), s), s
    p, Rh, sh = head
    out["Head"] = (o + R @ np.array(p), Rh, sh)
    J = {}
    Ti = RT.T
    for n, (loc, Q, s) in out.items():
        if n == "Torso":
            J[n] = [list(map(float, loc)), quat(Q), 1.0]
        else:
            J[n] = [list(map(float, Ti @ (np.array(loc) - To))), quat(Ti @ Q), float(s)]
    J["_base"] = [list(map(float, o)), quat(R), 1.0]           # the shell and what lies on it
    return J, stretch
