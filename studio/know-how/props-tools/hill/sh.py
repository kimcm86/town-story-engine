import sys,json,os
from PIL import Image,ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); w=int(sys.argv[3]); tiles=[]
for j in sys.argv[4:]:
    ids=json.load(open('bk/%s.ids'%j))
    for k,i in enumerate(ids):
        f='r_%s/%04d.png'%(j,k+1)
        if os.path.exists(f): tiles.append((i,f))
tiles.sort()
h=w*16//9; S=Image.new('RGB',(cols*(w+4),-(-len(tiles)//cols)*(h+18)),'white'); d=ImageDraw.Draw(S)
for k,(i,f) in enumerate(tiles):
    S.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(k%cols*(w+4),k//cols*(h+18)+16)); d.text((k%cols*(w+4)+3,k//cols*(h+18)+2),i,fill='black')
S.save(out,quality=90); print(S.size)
