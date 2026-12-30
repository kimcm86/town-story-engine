import sys
from PIL import Image; import numpy as np
from scipy import ndimage as ndi
def dmap(p):
    a=np.asarray(Image.open(p).convert("RGB")).astype(float)
    L=(a[...,0]*.299+a[...,1]*.587+a[...,2]*.114)
    g=(a[...,1]>a[...,0]*1.15)&(a[...,1]>a[...,2]*1.5); g=ndi.binary_erosion(g,iterations=3)
    Ls=ndi.uniform_filter(L,2)
    d=np.maximum(np.abs(Ls-np.roll(Ls,2,0)),np.abs(Ls-np.roll(Ls,2,1)))
    ok=g&np.roll(g,2,0)&np.roll(g,2,1); d[~ok]=0; return a,d
if __name__=="__main__":
    p,out=sys.argv[1:3]; box=tuple(map(int,sys.argv[3:7])); a,d=dmap(p); x0,y0,x1,y1=box
    v=d[y0:y1,x0:x1]; print(p,"p98 %.1f max %.1f"%(np.percentile(v[v>0],98),v.max()))
    c=a[y0:y1,x0:x1].copy(); h=np.clip(v/8,0,1)[...,None]; c=c*(1-h)+np.array([255,0,255])*h
    im=Image.new("RGB",((x1-x0)*8*2,(y1-y0)*8)); im.paste(Image.fromarray(a[y0:y1,x0:x1].astype("uint8")).resize(((x1-x0)*8,(y1-y0)*8),Image.LANCZOS),(0,0)); im.paste(Image.fromarray(c.astype("uint8")).resize(((x1-x0)*8,(y1-y0)*8),Image.NEAREST),((x1-x0)*8,0)); im.save(out,quality=92)
