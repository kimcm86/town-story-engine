# sheet2.py <friend> [new only: 1]: present above, new below; each picture 480 px cropped to the head
import sys, os
from PIL import Image, ImageDraw
n=sys.argv[1]; one=len(sys.argv)>2; X={'bomi':(.06,.94),'tali':(.2,.8)}.get(n,(.2,.8)); Y={'bomi':(.07,.76),'tali':(.03,.8)}.get(n,(.1,.78))
b=[int(480*v) for v in (X[0],Y[0],X[1],Y[1])]; w,h=b[2]-b[0],b[3]-b[1]; T=480; H=int(T*h/w)
names=("rest","three-quarter","half shut","shut","brows raised","wide open","laughing","eyes to one side","eyes to the other")
rows=[(0,5),(5,9)]; sets=[('s_','NEW')] if one else [('o_','PRESENT'),('s_','NEW')]
im=Image.new('RGB',(T*5,(H*2+30)*len(sets)),'white'); d=ImageDraw.Draw(im); y=0
for pre,lab in sets:
    d.text((8,y+6),"%s  %s"%(n.capitalize(),lab),fill='black',font_size=20); y+=30
    for a,z in rows:
        for k in range(a,z):
            p='r_%s%s/frames/%04d.png'%(pre,n,k+1)
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').crop(b).resize((T,H),3),((k-a)*T,y))
            d.text(((k-a)*T+8,y+H-26),names[k],fill='black',stroke_fill='white',stroke_width=3,font_size=18)
        y+=H
im.save('v_new.png' if one else '../f4look/film5b-%s.jpg'%n,quality=92); print(im.size)
