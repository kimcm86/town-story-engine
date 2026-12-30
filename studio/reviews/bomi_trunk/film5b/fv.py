from geo import *
from PIL import Image
FACES=dict(happy=dict(close=1,smile=1),joy=dict(wide=.7,smile=1.1),joy_open=dict(wide=.75,smile=1.15),talk=dict(close=.1,smile=.45,o=.15),surprise=dict(wide=.15,smile=.1,o=.9))
_c={}
def L(pk):
    if pk not in _c: _c[pk]=load(pk)
    return _c[pk]
def face(pk, f, center, half, yaw=0, px=600, shift=(0,0), extra=(), body=None, col=None, el=3.0):
    D=L(pk); b=D['body']; w=FACES[f] if isinstance(f,str) else f
    P=posed(b,**w) if body is None else body
    ms=[(P,tris_of(b['polys']),b['cols']['Col'][2] if col is None else col,(1,1,1))]
    shut=w.get('close',0)>=0.97 and w.get('wide',0)<0.05
    for nm in extra:
        o=D[nm]; 
        if nm=='mouthcap' and not shut: continue
        Q=posed(o,**{k:v for k,v in w.items() if k in('smile','sad','o')}) if o['keys'] else o['co']
        ms.append((Q,tris_of(o['polys']),o['cols']['Col'][2] if 'Col' in o['cols'] else (0.1,0.05,0.05),(1,1,1)))
    return view(ms,yaw,center,half,px=px,shift=shift,el=el)
def row(ims,out='v.png'):
    w=sum(i.size[0] for i in ims); im=Image.new('RGB',(w,max(i.size[1] for i in ims))); x=0
    for i in ims: im.paste(i,(x,0)); x+=i.size[0]
    im.save(out)
