import pickle,numpy as np
from scipy.spatial import cKDTree
def load(p): return pickle.load(open(p,'rb'))
def posed(d,**w):
    K=d['keys']; P=K['Basis'].copy()
    for k,v in w.items():
        if k in K: P+=v*(K[k]-K['Basis'])
    return P
def vnormals(P,polys):
    N=np.zeros_like(P)
    for p in polys:
        a=np.array(p); n=np.zeros(3)
        for i in range(1,len(a)-1): n+=np.cross(P[a[i]]-P[a[0]],P[a[i+1]]-P[a[0]])
        N[a]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]

def tris_of(polys):
    T=[]
    for p in polys:
        for i in range(1,len(p)-1): T.append((p[0],p[i],p[i+1]))
    return np.array(T)
def view(meshes, yaw, center, half, px=700, el=3.0, light=(0.3,0.5,0.8), out=None, shift=(0,0)):
    """meshes: list of (P, tris, col(n,3) or (3,), tint). orthographic picture from the film camera's side: character turned by yaw deg"""
    from PIL import Image
    a=np.radians(yaw); e=np.radians(el)
    Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    # camera in front (+y side) looking toward -y, slightly from above
    right=np.array([-1.0,0,0]); fwd=np.array([0,-np.cos(e),-np.sin(e)]); up=np.cross(fwd,right); up/=np.linalg.norm(up)
    if up[2]<0: up=-up
    img=np.zeros((px,px,3)); zb=np.full((px,px),1e9)
    c=Rz@np.asarray(center,float)+right*shift[0]+up*shift[1]
    lg=np.asarray(light,float); lg/=np.linalg.norm(lg)
    for P,T,col,tint in meshes:
        Q=P@Rz.T
        sx=((Q-c)@right/half*0.5+0.5)*px; sy=(0.5-(Q-c)@up/half*0.5)*px; sz=(Q-c)@fwd
        m=(sx>-px*0.3)&(sx<px*1.3)&(sy>-px*0.3)&(sy<px*1.3)
        T=T[m[T].all(1)]
        col=np.broadcast_to(np.asarray(col,float)[...,:3],(len(P),3))
        N=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
        for k,t in enumerate(T):
            x,y,z=sx[t],sy[t],sz[t]
            x0,x1=int(max(0,np.floor(x.min()))),int(min(px-1,np.ceil(x.max()))); y0,y1=int(max(0,np.floor(y.min()))),int(min(px-1,np.ceil(y.max())))
            if x0>x1 or y0>y1: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
            d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-12: continue
            w0=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d; w1=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d; w2=1-w0-w1
            ins=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
            Z=w0*z[0]+w1*z[1]+w2*z[2]
            ok=ins&(Z<zb[y0:y1+1,x0:x1+1])
            if not ok.any(): continue
            C=w0[...,None]*col[t[0]]+w1[...,None]*col[t[1]]+w2[...,None]*col[t[2]]
            sh=0.55+0.45*abs(N[k]@lg)
            if N[k]@fwd>0: sh*=0.5   # back face: darker
            C=np.clip(C,0,None)**0.4545*sh*np.asarray(tint)
            zb[y0:y1+1,x0:x1+1][ok]=Z[ok]; img[y0:y1+1,x0:x1+1][ok]=C[ok]
    im=Image.fromarray((np.clip(img,0,1)*255).astype('uint8'))
    if out: im.save(out)
    return im

def closest_on_tris(Q, P, T, k=12):
    """for points Q: closest point on triangle mesh (P,T) -> (points, signed height along the triangle's normal, tri index)"""
    cen=P[T].mean(1); tr=cKDTree(cen)
    _,idx=tr.query(Q,k=min(k,len(T)))
    best=np.full(len(Q),1e9); bp=np.zeros((len(Q),3)); bh=np.zeros(len(Q)); bt=np.zeros(len(Q),int)
    for j in range(idx.shape[1]):
        t=T[idx[:,j]]; a,b,c=P[t[:,0]],P[t[:,1]],P[t[:,2]]
        cp=_cpt(Q,a,b,c); d=np.linalg.norm(Q-cp,axis=1)
        n=np.cross(b-a,c-a); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
        m=d<best
        best[m]=d[m]; bp[m]=cp[m]; bh[m]=((Q-a)*n).sum(1)[m]; bt[m]=idx[:,j][m]
    return bp,bh,bt,best
def _cpt(p,a,b,c):
    ab,ac,ap=b-a,c-a,p-a
    d1=(ab*ap).sum(1); d2=(ac*ap).sum(1)
    bp_=p-b; d3=(ab*bp_).sum(1); d4=(ac*bp_).sum(1)
    cp_=p-c; d5=(ab*cp_).sum(1); d6=(ac*cp_).sum(1)
    va=d3*d6-d5*d4; vb=d5*d2-d1*d6; vc=d1*d4-d3*d2
    den=np.maximum(va+vb+vc,1e-20); v=vb/den; w=vc/den
    r=a+ab*v[:,None]+ac*w[:,None]
    def setm(m,val): r[m]=val[m]
    setm((d1<=0)&(d2<=0),a); setm((d3>=0)&(d4<=d3),b); setm((d6>=0)&(d5<=d6),c)
    m=(vc<=0)&(d1>=0)&(d3<=0); t=d1/np.maximum(d1-d3,1e-20); setm(m,a+ab*t[:,None])
    m=(vb<=0)&(d2>=0)&(d6<=0); t=d2/np.maximum(d2-d6,1e-20); setm(m,a+ac*t[:,None])
    m=(va<=0)&((d4-d3)>=0)&((d5-d6)>=0); t=(d4-d3)/np.maximum((d4-d3)+(d5-d6),1e-20); setm(m,b+(c-b)*t[:,None])
    return r
