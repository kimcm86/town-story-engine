"""outlines of the four friends' soles from the model (height slices), written to bounce/core/sparkly_feet.json"""
import numpy as np, json
from scipy import ndimage as ND
import cv2
SZ=dict(wobi=.95,moko=1.03,lolo=.97,tavi=1.03)
Z=dict(wobi=.050,moko=.075,lolo=.13,tavi=.13)
g=.005; out={}
for n in SZ:
    H=np.load(n+"_h.npy"); H=ND.minimum_filter(H,3); H=np.minimum(H,1.); H=ND.gaussian_filter(H,1.5)
    full=H<.30; lab,k=ND.label(full); i0=int((.25+.5)/g); j0=int({"wobi":.5,"moko":.55,"lolo":.34,"tavi":.39}[n]/g); full=lab==lab[i0,j0]
    ys=np.where(full.any(1))[0]; xs=np.where(full.any(0))[0]; L=np.ptp(ys)*g; Wd=np.ptp(xs)*g
    m=(H<Z[n]); lab,k=ND.label((m if n=="wobi" else ND.binary_closing(m,iterations=2))); m=(lab==lab[i0,j0])
    c=max(cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float); c=ND.gaussian_filter1d(c,2.2,axis=0,mode="wrap")*g; c=np.r_[c,c[:1]]
    l=np.ptp(c[:,1]); k_=L/l; cen=(c.max(0)+c.min(0))/2; c=(c-cen)*k_*SZ[n]
    # equal steps
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; N=128; u=np.linspace(0,d[-1],N+1)[:-1]
    p=np.c_[np.interp(u,d,c[:,0]),np.interp(u,d,c[:,1])]
    fc=((xs[0]+xs[-1])/2*g, (ys[0]+ys[-1])/2*g-.5)
    out[n]=dict(size=SZ[n],foot_length=round(L*SZ[n],3),foot_width=round(Wd*SZ[n],3),slice=Z[n],slice_scale=round(k_,3),print_length=round(float(np.ptp(p[:,1])),3),print_width=round(float(np.ptp(p[:,0])),3),foot_centre=[round(q*SZ[n],3) for q in fc],outline=[[round(float(a),4) for a in q] for q in p])
    print(n,{a:b for a,b in out[n].items() if a!="outline"})
json.dump(out,open("bounce/core/sparkly_feet.json","w"))
im=np.full((420,1680,3),235,np.uint8)
for k,n in enumerate(out):
    q=np.array(out[n]["outline"]); cv2.fillPoly(im,[np.int32(np.c_[210+420*k+q[:,0]*330,210-q[:,1]*330])],(150,60,20)); cv2.putText(im,n,(420*k+10,30),0,.8,(0,0,0))
cv2.imwrite("outl.png",im)
# the riddle print: the same foot, set down lightly: heel pad and three toe pads apart (each inside the real sole's outline)
def ell(cx,cy,a,b,rot=0,n=64):
    t=np.linspace(0,2*np.pi,n,endpoint=False); r=np.radians(rot); x,y=a*np.cos(t),b*np.sin(t)
    return [[round(float(cx+x_*np.cos(r)-y_*np.sin(r)),4),round(float(cy+x_*np.sin(r)+y_*np.cos(r)),4)] for x_,y_ in zip(x,y)]
out["wobi"]["parts"]=[ell(-.025,-.140,.245,.283,-5),ell(.005,.307,.088,.116),ell(-.205,.232,.086,.108,24),ell(.212,.232,.086,.108,-24)]
json.dump(out,open("bounce/core/sparkly_feet.json","w"))
q=np.array([p for o in out["wobi"]["parts"] for p in o]); print("parts",np.ptp(q,0))
