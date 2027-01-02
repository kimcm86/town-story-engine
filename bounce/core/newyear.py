"""New Year special: the numbers of the clock and its winding key, shared by the set (render/setlib/new_year_square.py),
the plan key "newyear" (moves/newyearplay.py) and the layouts (scenes/newyear_layout.py). Studs, clock axis at (0, 0), its dial looks to +y
(the camera side; the right of the picture is -x)."""
import math

BASE_R, BASE_H = 2.9, 0.34                       # the low wide stone foot everybody can stand on
BODY = ((0.34, 1.62), (0.55, 1.70), (0.95, 1.62), (1.6, 1.38), (2.3, 1.24), (2.9, 1.26), (3.3, 1.38))      # z, radius of the plump body
DIAL_Z, DIAL_R, DIAL_Y = 4.75, 2.05, 0.62        # middle of the dial, outside of its rim, half its depth
HAND_Y = DIAL_Y + 0.26
HOUR, MINUTE = 0.86, 1.40                        # length of the two hands
NOTCH = 15.0                                     # degrees of one tick near the top: a real minute (6) is not seen on a phone
STAR_Z, STAR_R = 7.30, 0.72                      # the gold star on the top
STEPS = ((2.9, -1.75, 2.2), (1.95, -2.75, 2.4), (1.0, -3.7, 2.6))      # the stairs behind the clock: height, y, half width; the friend on the top step reaches the star
KEY = (-4.75, 1.3)                               # the winding key stands here, on a stone tongue that grows out of the foot
KEY_Z, KEY_R, KEY_HZ = 1.75, 1.28, 0.62          # its two loops: height of their middle, middle of a loop from the shaft, half a loop's height


def hand_angles(notch):
    """notches before (-) twelve -> degrees clockwise of (big hand, small hand)"""
    return notch * NOTCH, notch * 1.5


def hand_point(notch, r, small=False, dy=0.0):
    a = math.radians(hand_angles(notch)[1 if small else 0])
    return -math.sin(a) * r, HAND_Y + dy, DIAL_Z + math.cos(a) * r


def body_r(z):
    for (z0, r0), (z1, r1) in zip(BODY, BODY[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0))
    return BODY[-1][1]


def key_point(deg, r=KEY_R, z=KEY_Z, off=0.0):
    """a point on the key's handle: r along the wing (- = the other wing), off = in front of its flat face, in the way it turns
    (+ deg = counter-clockwise seen from above)"""
    a = math.radians(deg)
    return KEY[0] + math.cos(a) * r - math.sin(a) * off, KEY[1] + math.sin(a) * r + math.cos(a) * off, z

