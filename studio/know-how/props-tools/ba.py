"""ba.py out.jpg cols size spec...   spec = label|before|after   before/after = job:id (pf/ r_job) or aud:job:id (audit, before) or - 
phone.py-like: size px per tile."""
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
PF='/tmp/claude-0/s/391583893702/scratchpad/pf/'; AUD='/tmp/claude-0/s/391583893702/scratchpad/aud/'
def img(ref,w):
    if ref=='-': return None
    p=ref.split(':')
    base,job,i=(AUD,p[1],p[2]) if p[0]=='aud' else (PF,p[0],p[1])
    ids=json.load(open(base+'bk/%s.ids'%job)); k=ids.index(i)
    f=base+'r_%s/%04d.png'%(job,k+1)
    if not os.path.exists(f): print('missing',ref); return None
    return Image.open(f).convert('RGB').resize((w,w),Image.LANCZOS)
def main():
    out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); specs=[s.split('|') for s in sys.argv[4:]]
    try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',max(10,w//22))
    except Exception: font=ImageFont.load_default()
    cells=[]
    for lab,b,a in specs:
        ib,ia=img(b,w),img(a,w)
        if ib is None and b!='-': continue
        n=2 if ib is not None else 1
        c=Image.new('RGB',(n*w+ (2 if n==2 else 0),w+18),'white')
        d=ImageDraw.Draw(c)
        if ib is not None: c.paste(ib,(0,18)); d.text((3,2),lab+'  BEFORE',fill=(170,30,30),font=font); d.text((w+5,2),'AFTER',fill=(20,120,40),font=font)
        else: d.text((3,2),lab+'  (new)',fill=(20,120,40),font=font)
        if ia is not None: c.paste(ia,((w+2) if n==2 else 0,18))
        cells.append(c)
    # flow layout
    W=cols*(2*w+2)+(cols-1)*8; x=y=0; rows=[]; row=[]
    for c in cells:
        if x+c.width>W and row: rows.append(row); row=[]; x=0
        row.append((x,c)); x+=c.width+8
    if row: rows.append(row)
    S=Image.new('RGB',(W,len(rows)*(w+18+8)),'white')
    for r,row in enumerate(rows):
        for x,c in row: S.paste(c,(x,r*(w+18+8)))
    S.save(out,quality=88); print(out,S.size)
main()
