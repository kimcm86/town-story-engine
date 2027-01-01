# mean brightness (0..100) of each face (the box without ears) and of the ring of background beside the head
import sys,os
sys.path[:0]=["bounce/core","bounce/moves","bounce/scenes"]
import sparkly_layout as L, numpy as np
from PIL import Image
for i,sh in enumerate(L.LIST):
    if sh["shot"] not in sys.argv[2:]: continue
    a=np.asarray(Image.open("%s/frames/%04d.png"%(sys.argv[1],L.frame_of(i))).convert("RGB")).astype(float)/255
    H,W=a.shape[:2]; y=a@np.array([.2126,.7152,.0722])
    for n,b in L.measure(sh).items():
        x0,x1=b["left"],b["right"]; w=x1-x0; cx=(x0+x1)/2
        s=a[int(b["top"]*H+.1*(b["chin"]-b["top"])*H):int(b["chin"]*H),max(0,int((cx-w*.35)*W)):int((cx+w*.35)*W)]
        print(sh["shot"],n,"luma %.0f"%(100*(s@np.array([.2126,.7152,.0722])).mean()),"darkest tenth %.0f"%(100*np.percentile(s@np.array([.2126,.7152,.0722]),10)),"mean rgb",[int(255*v) for v in s.reshape(-1,3).mean(0)])
