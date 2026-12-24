"""Closest arm-to-arm distance of every pair of friends in one beat, sampled BETWEEN the frames too (a hand that goes
through an arm from one frame to the next is missed by one sample per frame: film 1, v6, 42.21 s).

    KIDS_AVATARS=<avatars> python3 bounce/tools/arm_check.py bounce/clips/<clip> <segment> [sub-steps, 16]

Distances are between the centre lines of the arms (studs); an arm is about 0.2 thick each side, a hand 0.27. Under
about 0.15 the arms go through each other; look at the picture under 0.3."""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("core", "moves", "tools")]
import anim  # noqa: E402


def pts(o,t,side,n=9):
    nm,arm=("Right Arm","rarm") if side>0 else ("Left Arm","larm")
    _c,parts,th=anim.body_shape(o.avatar); seg=anim.limb_geo(o.avatar)[nm]
    w=o.world(t); eul=w['eul']; p=w['pose']; T=anim._euler(eul['Torso']); M=anim._mm(T,anim.joint_matrix(nm,eul[nm])); pw=anim._mv(T,parts[nm][0]); yw=w['yaw']; L=w['loc']
    out=[]
    for i in range(n):
        f=i/(n-1); v=anim._mv(M,anim.limb_point(seg,tuple(f*c for c in seg['tip']),p[arm+'.elbow']))
        x,y,z=[v[k]+pw[k] for k in range(3)]
        out.append((L[0]+x*math.cos(yw)-y*math.sin(yw),L[1]+x*math.sin(yw)+y*math.cos(yw),L[2]+z+th))
    return out


def segd(P,Q):
    """min distance of polylines P,Q (n,3) with points; densified by exact segment-segment clamp"""
    p1=P[:-1,None];d1=P[1:,None]-p1;p2=Q[None,:-1];d2=Q[None,1:]-p2
    r=p1-p2;a=(d1*d1).sum(-1);e=(d2*d2).sum(-1);f=(d2*r).sum(-1);c=(d1*r).sum(-1);b=(d1*d2).sum(-1)
    den=a*e-b*b; s=np.where(den>1e-9,np.clip((b*f-c*e)/np.where(den>1e-9,den,1),0,1),0)
    t=(b*s+f)/e; t2=np.clip(t,0,1); s=np.clip((b*t2-c)/a,0,1)
    A_=p1+d1*s[...,None];B_=p2+d2*t2[...,None]; D=np.sqrt(((A_-B_)**2).sum(-1)); i=np.unravel_index(D.argmin(),D.shape)
    return D[i],A_[i],B_[i],(i[0]+s[i])/(len(P)-1),(i[1]+t2[i])/(len(Q)-1)


def run(clip, segment, sub=16):
    os.environ["SEG"] = str(segment)
    sp = importlib.util.spec_from_file_location("st", os.path.join(clip, "story.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    sc = m.build()
    sc.prepare()
    A = {a.name: a for a in sc.actors if anim.body_shape(a.avatar) and anim.limb_geo(a.avatar) and not a.name.startswith("_")}
    names, res = list(A), {}
    for k in range((int(round(sc.duration * 24)) - 1) * sub + 1):
        t = k / 24 / sub
        arms = {(n, s): np.array(pts(A[n], t, 1 if s == "R" else -1)) for n in names for s in "RL"}
        for i, n in enumerate(names):
            for o in names[i + 1:]:
                for s in "RL":
                    for q in "RL":
                        d = segd(arms[(n, s)], arms[(o, q)])[0]
                        if d < res.get((n, s, o, q), (9.0,))[0]:
                            res[(n, s, o, q)] = (d, 1 + k / sub)
    return res


if __name__ == "__main__":
    out = run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 16)
    for key, v in sorted(out.items(), key=lambda z: z[1][0]):
        if v[0] < 0.9:
            print("%s %s - %s %s: %.3f at frame %.2f%s" % (*key, *v, "   <- through" if v[0] < 0.15 else ""))
