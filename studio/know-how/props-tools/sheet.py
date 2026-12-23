"""sheet.py out.jpg : before/after pairs of the film frames (B*/A* jobs); contact tiles big on top, film frames below"""
import sys,json,os,glob
from PIL import Image,ImageDraw,ImageFont
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
except Exception: F=ImageFont.load_default()
def tiles():
    for jf in sorted(glob.glob('bk/A??.ids')):
        n=os.path.basename(jf)[1:3]; ids=json.load(open(jf))
        for k,i in enumerate(ids):
            b='r_B%s/%04d.png'%(n,k+1); a='r_A%s/%04d.png'%(n,k+1)
            if os.path.exists(a) and os.path.exists(b): yield 'b%s %s'%(n,i),b,a
def pair(lab,b,a,h,crop=None):
    ims=[]
    for f in (b,a):
        im=Image.open(f).convert('RGB')
        if crop: im=im.crop(crop)
        ims.append(im.resize((round(im.width*h/im.height),h),Image.LANCZOS))
    w=ims[0].width; c=Image.new('RGB',(2*w+2,h+18),'white'); d=ImageDraw.Draw(c)
    c.paste(ims[0],(0,18)); c.paste(ims[1],(w+2,18)); d.text((2,1),lab+' BEFORE',fill=(170,30,30),font=F); d.text((w+4,1),'AFTER',fill=(20,120,40),font=F)
    return c
def flow(cells,W):
    x=y=0; rh=0; pos=[]
    for c in cells:
        if x+c.width>W and x>0: x=0; y+=rh+8; rh=0
        pos.append((x,y)); x+=c.width+8; rh=max(rh,c.height)
    S=Image.new('RGB',(W,y+rh),'white')
    for (x,y),c in zip(pos,cells): S.paste(c,(x,y))
    return S
T=list(tiles()); CL=('startflag','puddle_rim','post_','finish_east','arch_pot')
big=[pair(l,b,a,560) for l,b,a in T if any(q in l for q in CL)]
small=[pair(l,b,a,400) for l,b,a in T if not any(q in l for q in CL)]
if len(sys.argv)>2 and sys.argv[2]=='big': flow(big,2*(2*315+2)+8).save(sys.argv[1],quality=90)
elif len(sys.argv)>2 and sys.argv[2]=='small': flow(small,4*(2*225+2)+24).save(sys.argv[1],quality=90)
else:
    A=flow(big,4*(2*315+2)+24); Bm=flow(small,A.width)
    S=Image.new('RGB',(A.width,A.height+Bm.height+10),'white'); S.paste(A,(0,0)); S.paste(Bm,(0,A.height+10)); S.save(sys.argv[1],quality=88); print(S.size)
