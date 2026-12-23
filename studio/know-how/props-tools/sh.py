import sys,json,os
from PIL import Image,ImageDraw
# sh.py job out cols size a b [names]
j,out,cols,w,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
ids=json.load(open('bk/%s.ids'%j));n=[i for i in range(a,b) if os.path.exists('r_%s/%04d.png'%(j,i+1))]
S=Image.new('RGB',(cols*w,-(-len(n)//cols)*w))
for k,i in enumerate(n):
    im=Image.open('r_%s/%04d.png'%(j,i+1)).convert('RGB').resize((w,w),3)
    ImageDraw.Draw(im).text((5,4),str(i+1)+(' '+ids[i] if len(sys.argv)>7 else ''),fill='black')
    S.paste(im,(k%cols*w,k//cols*w))
S.save(out,quality=90)
