"""sheet3.py: film5b-<name>.jpg: present above, new below, the seven states; third row: the new model's eyes far to the sides.
Present pictures of Pipo, Miso, Tali: the tiles of film5-<name>-present-new.jpg (same camera), "brows raised" from job H; Bomi all from job H"""
from PIL import Image, ImageDraw
import os
T=342; N=("rest","three-quarter","half shut","shut","brows raised","wide open","laughing"); G=("new: eyes far to one side","new: eyes far to the other")
P=lambda f,k: Image.open('%s/frames/%04d.png'%(f,k)).convert('RGB') if os.path.exists('%s/frames/%04d.png'%(f,k)) else Image.new('RGB',(480,480),'grey')
ORD={'pipo':(0,1,5,4,None,2,3),'miso':(0,1,5,4,None,2,3),'tali':(0,1,6,5,None,3,4)}
for n,(x,y,w) in {'pipo':(102,134,238),'miso':(100,108,238),'tali':(102,108,238),'bomi':(96,86,278)}.items():
    b=(x,y,x+w,y+w); S='r_s_'+n if n!='bomi' else 'r_G1'
    new=[P(S,k).crop(b) for k in range(1,10)]
    if n=='bomi': old=[P('r_H1',k).crop(b) for k in (8,7,10,9,4,5,6)]
    else:
        s=Image.open('../f4look/film5-%s-present-new.jpg'%n).convert('RGB')
        old=[P('r_H1',('pipo','miso','tali').index(n)+1).crop(b) if c is None else s.crop((480*c,0,480*c+480,480)).resize((w,w),3) for c in ORD[n]]
    im=Image.new('RGB',(T*7,T*3+90),'white'); d=ImageDraw.Draw(im); yy=0
    for lab,row,nm in (('PRESENT',old,N),('NEW',new[:7],N),('NEW, eyes to the sides',new[7:],G)):
        d.text((8,yy+4),'%s  %s'%(n.capitalize(),lab),fill='black',font_size=20); yy+=30
        for i,t in enumerate(row):
            im.paste(t.resize((T,T),3),(i*T,yy)); d.text((i*T+6,yy+T-24),nm[i],fill='black',stroke_fill='white',stroke_width=3,font_size=17)
        yy+=T
    im.save('../f4look/film5b-%s.jpg'%n,quality=93)
