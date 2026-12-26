import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/391583893702/scratchpad/rock/bk/'; O='/tmp/claude-0/s/391583893702/scratchpad/rock_wt/studio/reviews/img/'
g=12; P=[Image.open(B+'ceo/%04d.png'%i).convert('RGB') for i in (4,10,16)]; w,h=P[0].size
o=Image.new('RGB',(3*w+2*g,h),'white'); d=ImageDraw.Draw(o); f=ImageFont.load_default(22)
for i,a in enumerate(P):
    o.paste(a,(i*(w+g),0)); d.text((i*(w+g)+14,h-36),str(i+1),fill='white',font=f)
o.save(O+'walking_rock-ceo.jpg',quality=92); print(o.size)
C=[Image.open(B+'cover/%04d.png'%i).convert('RGB') for i in range(4,41,6)]
w,h=C[0].size; o=Image.new('RGB',(3*w,2*h+190),'white')
for i in range(6): o.paste(C[i],(i%3*w,i//3*h))
s=Image.open('/tmp/claude-0/s/391583893702/scratchpad/rock/c.png').convert('RGB').crop((0,0,1140,190)).resize((1140,190)); s2=Image.new("RGB",(1620,190),"white"); [s2.paste(s.crop((k*380,0,k*380+380,190)),(k*540+80,0)) for k in range(3)]; s=s2   # outlines: front, 3/4, side
o.paste(s,(0,2*h)); o.save(O+'walking_rock-cover.jpg',quality=90); print(o.size)
T=[C[1],C[4],C[6],P[1],P[2]]; T=[t.resize((180,round(180*t.height/t.width)),Image.LANCZOS) for t in T]
q=Image.new('RGB',(900,240),'white')
for i,t in enumerate(T): q.paste(t,(i*180,0))
q.save(O+'walking_rock-cover-phone.jpg',quality=92)
for i,n in enumerate(('front','3/4','side')):
    a=np.asarray(C[i].convert('HSV')).astype(int)[140:380]; x=np.asarray(C[i]).astype(int)[140:380]
    print(n,'honey pixels',int(((a[...,0]>17)&(a[...,0]<32)&(a[...,1]>190)&(x[...,0]>190)).sum()))
