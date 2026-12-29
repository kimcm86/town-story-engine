"""cmp.py <before> <after> <x0,y0,x1,y1 crop> <scale> <out>: pixel differences per mouth, and a before/after sheet of the crops"""
import sys, numpy as np
from PIL import Image, ImageDraw
M="/tmp/claude-0/s/391583893702/scratchpad/mouth"
b,a,crop,sc,out=sys.argv[1:6]; box=tuple(int(q) for q in crop.split(",")); sc=float(sc)
order=["smile","M","F","S","EE","EH","AHhalf","AH","OH","OO","yawn_half","yawn","joy_open"]
w,h=int((box[2]-box[0])*sc),int((box[3]-box[1])*sc)
sh=Image.new("RGB",(w*len(order),h*2+20),"white"); dr=ImageDraw.Draw(sh)
for i,k in enumerate(order):
    A=Image.open(f"{M}/{b}/{k}.png").convert("RGB"); B=Image.open(f"{M}/{a}/{k}.png").convert("RGB")
    d=np.abs(np.asarray(A).astype(int)-np.asarray(B).astype(int)).max(2)
    ys,xs=np.nonzero(d>8)
    print("%-10s differing pixels (>0) %6d, (>8) %6d, max %3d, box of >8: %s"%(k,(d>0).sum(),(d>8).sum(),d.max(),(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else "-"))
    sh.paste(A.crop(box).resize((w,h),Image.LANCZOS),(i*w,20)); sh.paste(B.crop(box).resize((w,h),Image.LANCZOS),(i*w,20+h)); dr.text((i*w+4,4),k,fill=(0,0,0))
sh.save(f"{M}/{out}",quality=92); print(sh.size)
