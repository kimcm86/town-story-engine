"""Body-type study, step 1 (no Blender): black body silhouettes, front and side, heads covered (grey)."""
import json, math
from PIL import Image, ImageDraw
S = 62          # pixels per unit
# sh = shoulder half-width (arm pivot x), shz = shoulder height, tw/td/th = torso half width / depth / height, tz = torso centre,
# bw/bd/bz = belly (lower) half width / depth / centre, hipx, hipz = hip pivot, lr = leg radius, al/ar = arm length (shoulder to
# fist) / radius, nr = neck radius, hz/hw/hd/hh = head centre height and half sizes (as built, scale 1.26 included)
NOW = dict(sh=0.68, shz=2.2, tw=0.70, td=0.60, th=0.80, tz=1.5, bw=0.60, bd=0.55, bz=1.38, hipx=0.42, hipz=0.8, lr=0.34,
           al=1.47, ar=0.235, nr=0.40, neck=2.55, hz=3.68, hw=1.39, hd=1.23, hh=1.20, tail=None)
F = {
 'nubi':   dict(NOW, tail=('thin', 0.16)),
 'moko':   dict(NOW, tail=('heavy', 0.36)),
 'lolo':   dict(NOW, hw=1.48, hh=0.95, hz=3.55, tail=('fin', 0.3)),
 'tali':   dict(NOW, hw=1.2, hh=1.15, hz=4.35, neck=3.2, nr=0.36, tail=('thin', 0.1)),
 'mellow': dict(NOW, tw=0.88, td=0.76, th=0.86, bw=0.80, bd=0.70, bz=1.3, lr=0.36, ar=0.25, nr=0.5, hw=1.13, hh=0.9, hz=3.6, hd=1.5, tail=None),
}
NEW = {
 'nubi':   dict(F['nubi']),
 'moko':   dict(F['moko'], sh=0.62, shz=2.02, tw=0.74, td=0.66, th=0.72, tz=1.38, bw=0.84, bd=0.78, bz=1.12, hipx=0.46, hipz=0.64, lr=0.39,
                al=1.32, ar=0.255, nr=0.46, neck=2.36, hz=3.49, tail=('heavy', 0.46)),
 'lolo':   dict(F['lolo'], sh=0.54, shz=2.0, tw=0.54, td=0.47, th=0.70, tz=1.38, bw=0.47, bd=0.43, bz=1.26, hipx=0.33, hipz=0.74, lr=0.25,
                al=1.28, ar=0.175, nr=0.31, neck=2.32, hz=3.32, hw=1.40, hh=0.90, hd=1.16, tail=('fin', 0.26)),
 'tali':   dict(F['tali'], sh=0.58, shz=2.52, tw=0.56, td=0.49, th=0.84, tz=1.82, bw=0.50, bd=0.46, bz=1.66, hipx=0.36, hipz=1.08, lr=0.26,
                al=1.68, ar=0.195, nr=0.33, neck=3.5, hz=4.6, tail=('thin', 0.09)),
 'mellow': dict(F['mellow'], sh=0.86, shz=2.22, tw=1.04, td=0.90, th=0.90, tz=1.48, bw=0.98, bd=0.86, bz=1.24, hipx=0.52, hipz=0.72, lr=0.43,
                al=1.5, ar=0.30, nr=0.56, neck=2.56, hz=3.56, tail=None),
}
def cap(d, a, b, r, fill):
    d.line([a, b], fill=fill, width=int(2 * r)); 
    for p in (a, b): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)
def draw(p, view, W=300, H=400, headcol=(190, 190, 190)):
    im = Image.new('RGB', (W, H), (236, 232, 222)); d = ImageDraw.Draw(im); cx = W / 2; gy = H - 14
    X = lambda x: cx + x * S; Z = lambda z: gy - z * S; K = (20, 20, 20)
    d.line([(0, gy), (W, gy)], fill=(150, 150, 150))
    if view == 'front':
        for sx in (-1, 1):
            cap(d, (X(sx * p['hipx']), Z(p['hipz'] + 0.1)), (X(sx * (p['hipx'] + 0.03)), Z(0.3)), p['lr'] * S * 0.95, K)
            d.ellipse([X(sx * (p['hipx'] + 0.05)) - p['lr'] * S * 0.95, Z(0.4), X(sx * (p['hipx'] + 0.05)) + p['lr'] * S * 0.95, Z(0)], fill=K)
            a = math.atan2(0.47, 0.86); ex = sx * (p['sh'] + math.sin(a) * p['al'] * 0.92); ez = p['shz'] - math.cos(a) * p['al'] * 0.92
            cap(d, (X(sx * p['sh']), Z(p['shz'])), (X(ex), Z(ez)), p['ar'] * S, K)
            d.ellipse([X(ex) - p['ar'] * S * 1.15, Z(ez + 0.1) , X(ex) + p['ar'] * S * 1.15, Z(ez - 0.42)], fill=K)
            d.ellipse([X(sx * (p['sh'] - 0.1)) - 0.3 * S, Z(p['shz'] + 0.27), X(sx * (p['sh'] - 0.1)) + 0.3 * S, Z(p['shz'] - 0.27)], fill=K)
        d.ellipse([X(-p['tw']), Z(p['tz'] + p['th']), X(p['tw']), Z(p['tz'] - p['th'])], fill=K)
        d.ellipse([X(-p['bw']), Z(p['bz'] + 0.55), X(p['bw']), Z(p['bz'] - 0.55)], fill=K)
        d.rectangle([X(-p['nr']), Z(p['neck'] + 0.5), X(p['nr']), Z(p['shz'])], fill=K)
        if p['tail'] and p['tail'][0] == 'thin': cap(d, (X(0.1), Z(p['hipz'] + 0.5)), (X(p['tw'] + 0.25), Z(p['hipz'] + 1.0)), p['tail'][1] * S * 0.6, K)
        d.ellipse([X(-p['hw']), Z(p['hz'] + p['hh']), X(p['hw']), Z(p['hz'] - p['hh'])], fill=headcol)
    else:
        cap(d, (X(0), Z(p['hipz'] + 0.1)), (X(0.02), Z(0.3)), p['lr'] * S * 0.95, K)
        d.ellipse([X(-0.2), Z(0.38), X(0.2 + 0.44), Z(0)], fill=K)
        d.ellipse([X(0.02 - p['td']), Z(p['tz'] + p['th']), X(0.02 + p['td']), Z(p['tz'] - p['th'])], fill=K)
        d.ellipse([X(0.14 - p['bd']), Z(p['bz'] + 0.55), X(0.14 + p['bd']), Z(p['bz'] - 0.55)], fill=K)
        d.rectangle([X(-p['nr']), Z(p['neck'] + 0.5), X(p['nr']), Z(p['shz'])], fill=K)
        cap(d, (X(0), Z(p['shz'])), (X(0.09), Z(p['shz'] - p['al'] * 0.8)), p['ar'] * S, (70, 70, 70))
        t = p['tail']
        if t:
            y0 = -p['bd'] * 0.6; z0 = p['hipz'] + 0.4
            if t[0] == 'heavy': cap(d, (X(y0), Z(z0 - 0.1)), (X(y0 - 0.75), Z(z0 - 0.45)), t[1] * S, K); cap(d, (X(y0 - 0.75), Z(z0 - 0.45)), (X(y0 - 1.2), Z(z0 - 0.25)), t[1] * S * 0.5, K)
            elif t[0] == 'fin': cap(d, (X(y0), Z(z0 - 0.05)), (X(y0 - 0.8), Z(z0 - 0.25)), t[1] * S, K); cap(d, (X(y0 - 0.8), Z(z0 - 0.25)), (X(y0 - 1.3), Z(z0 + 0.1)), t[1] * S * 0.45, K)
            else: cap(d, (X(y0), Z(z0 + 0.1)), (X(y0 - 0.6), Z(z0 + 0.1)), t[1] * S, K); cap(d, (X(y0 - 0.6), Z(z0 + 0.1)), (X(y0 - 0.75), Z(z0 + 0.6)), t[1] * S * 0.8, K)
        d.ellipse([X(0.1 - p['hd']), Z(p['hz'] + p['hh']), X(0.1 + p['hd']), Z(p['hz'] - p['hh'])], fill=headcol)
    return im
names = list(F)
W, H = 300, 400
sheet = Image.new('RGB', (W * 5, H * 4 + 4 * 26), 'white'); d = ImageDraw.Draw(sheet)
for r, (lab, T, v) in enumerate((('NOW (build c8) front', F, 'front'), ('PROPOSED front', NEW, 'front'), ('NOW side', F, 'side'), ('PROPOSED side', NEW, 'side'))):
    y = r * (H + 26)
    d.text((6, y + 6), lab + '   (heads covered in grey; body black; same scale)', fill=(0, 0, 0))
    for i, n in enumerate(names):
        sheet.paste(draw(T[n], v), (i * W, y + 26)); d.text((i * W + 8, y + 30), n, fill=(0, 0, 0))
sheet.save('body-types-step1.jpg', quality=92)
rows = {}
for n in names:
    for lab, T in (('now', F), ('new', NEW)):
        p = T[n]; top = p['hz'] + p['hh']; body = p['neck']
        rows[n + ' ' + lab] = dict(shoulder_w=round(2 * p['sh'], 2), torso_w=round(2 * max(p['tw'], p['bw']), 2), torso_d=round(2 * max(p['td'], p['bd']), 2),
            torso_h=round(p['tz'] + p['th'] - p['hipz'], 2), leg_len=p['hipz'], leg_thick=round(2 * p['lr'], 2), arm_len=p['al'], arm_thick=round(2 * p['ar'], 2),
            neck_thick=round(2 * p['nr'], 2), head_h=round(2 * p['hh'], 2), head_to_body=round(2 * p['hh'] / body, 2), total_h=round(top, 2))
json.dump(rows, open('body-types-step1.json', 'w'), indent=1)
print('| friend | shoulder w | torso w | torso d | torso h | leg len | leg thick | arm len | arm thick | neck | head:body | total h |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for k, v in rows.items(): print('| %s | %s |' % (k, ' | '.join(str(v[c]) for c in ('shoulder_w', 'torso_w', 'torso_d', 'torso_h', 'leg_len', 'leg_thick', 'arm_len', 'arm_thick', 'neck_thick', 'head_to_body', 'total_h'))))
