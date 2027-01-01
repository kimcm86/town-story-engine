import numpy as np
from PIL import Image,ImageDraw
g=0.005
rows=[]
for n in ("wobi","moko","lolo","tavi"):
    d=np.load(n+".npz"); v=d["v"]; t=d["t"]
    s=v[(v[:,2]<0.45)&(v[:,0]>0.0)&(v[:,1]>-0.5)]
    tt=t[(v[t][:,:,2].max(1)<0.45)&(v[t][:,:,0].min(1)>0)&(v[t][:,:,1].min(1)>-.5)]
    P=v[tt]; rng=np.random.default_rng(0)
    w=rng.dirichlet((1,1,1),size=12); Q=np.einsum("kj,ijl->ikl",w,P).reshape(-1,3)
    H=np.full((280,240),9.); 
    i=((Q[:,1]+0.5)/g).astype(int); j=(Q[:,0]/g).astype(int); ok=(i>=0)&(i<280)&(j>=0)&(j<240)
    np.minimum.at(H,(i[ok],j[ok]),Q[ok,2]); np.save(n+"_h.npy",H)
    rows.append(np.hstack([np.where(H[::-1]<z,40,220).astype(np.uint8) for z in (.05,.08,.11,.14,.18,.24)]))
Image.fromarray(np.vstack(rows)).save("slice.png")
