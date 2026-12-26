import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/391583893702/scratchpad/rock/bk/'; O='/tmp/claude-0/s/391583893702/scratchpad/rock_wt/studio/reviews/img/'
g=12; P=[Image.open(B+'ceo/%04d.png'%i).convert('RGB') for i in (4,10,16)]; w,h=P[0].size
o=Image.new('RGB',(3*w+2*g,h),'white'); d=ImageDraw.Draw(o); f=ImageFont.load_default(22)
for i,a in enumerate(P):
    o.paste(a,(i*(w+g),0)); d.text((i*(w+g)+14,h-36),str(i+1),fill='white',font=f)
o.save(O+'walking_rock-ceo2.jpg',quality=92); print(o.size)
Image.open(B+'cover/0034.png').convert('RGB').save(O+'walking_rock-awake-side2.jpg',quality=92)
R=[Image.open(B+'cover/%04d.png'%i).convert('RGB') for i in (4,10,16)]
for n,a in zip(('front','3/4','side'),R):
    h_=np.asarray(a.convert('HSV')).astype(int)[280:760]; x=np.asarray(a).astype(int)[280:760]
    print(n,'honey pixels',int(((h_[...,0]>17)&(h_[...,0]<32)&(h_[...,1]>190)&(x[...,0]>190)).sum()))
q=Image.new('RGB',(180*4,240),'white')
for i,t in enumerate(P+[Image.open(B+'cover/0034.png').convert('RGB')]): t=t.resize((180,round(180*t.height/t.width)),Image.LANCZOS); q.paste(t,(i*180,0))
q.save(O+'walking_rock-ceo2-phone.jpg',quality=92)
z=Image.new('RGB',(1620,480))
for i,a in enumerate(R): z.paste(a.resize((540,480)),(i*540,0))
z.save('/tmp/claude-0/s/391583893702/scratchpad/rock/z.jpg')
