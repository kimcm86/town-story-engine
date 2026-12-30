"""second part of the beak corner: skin and patch near each end of the cut are laid on ONE smooth surface (fitted to the skin round it),
so the patch's border sinks into the skin along a clean curve: before, the skin under it was pushed down farther than the border and left a step"""
from fv import *
import pipo_fix, pickle, copy, sys
def ss(p,q,x):
    t=np.clip((x-p)/(q-p),0,1); return t*t*(3-2*t)
def corner2(D,p,R0=0.045,R1=0.075,LIFT=0.004,DIVE=0.008,ZONE=0.03,DEEP=0.02,off=0.03,deg=3,say=print):
    b=D['body']; KB=b['keys']; B=KB['Basis']; c=p['body']['col']['Col'][:,:3]; tk=p['body']['keys']['tuck']-B
    Pb=posed(b,close=1,smile=1.0); ck=p['mouthcap']['keys']; C=ck['smile'].copy(); cap=D['mouthcap']; ln=p['mouthline']['keys']
    c0=b['cols']['Col'][2][:,:3]; reg=(np.abs(Pb[:,0])<0.4)&(Pb[:,2]>2.3)&(Pb[:,2]<3.0)&(Pb[:,1]>0.9)
    skin=(c0[:,0]>0.9)&(c0[:,1]>0.27)&(c0[:,2]-np.interp(c0[:,1],[.31,.4,.5,.6,.9],[.04,.066,.113,.215,.262])<0.03)
    from collections import Counter
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    cnt=Counter(tuple(sorted((q[i],q[(i+1)%len(q)]))) for q in cap['polys'] for i in range(len(q)))
    bd=np.array(sorted({v for e,k in cnt.items() if k==1 for v in e})); ce=cap['edges']; n=len(C)
    Lc=np.linalg.norm(C[ce[:,0]]-C[ce[:,1]],axis=1); db=dijkstra(coo_matrix((np.r_[Lc,Lc],(np.r_[ce[:,0],ce[:,1]],np.r_[ce[:,1],ce[:,0]])),shape=(n,n)).tocsr(),indices=bd,min_only=True)
    bt=tris_of(b['polys']); bt=bt[reg[bt].all(1)]; Nb=np.zeros_like(Pb); fn=np.cross(Pb[bt[:,1]]-Pb[bt[:,0]],Pb[bt[:,2]]-Pb[bt[:,0]])
    for k in range(3): np.add.at(Nb,bt[:,k],fn)
    Nb/=np.maximum(np.linalg.norm(Nb,axis=1),1e-12)[:,None]
    Pn=Pb+tk; dC=np.zeros_like(C); dN=p['mouthcap']['normals'].copy(); Cc=p['mouthcap']['col']['Col']
    for sgn in (-1,1):
        xs=Pb[:,0]*sgn; dk=reg&(c0.sum(1)<2.0)&(c0[:,0]<0.92)&(Pb[:,2]>2.6)&(Pb[:,2]<2.8)
        cor=Pb[dk&(xs>xs[dk].max()-0.006)].mean(0); t=cor-Pb[dk&(xs>0.10)&(xs<0.14)].mean(0); t/=np.linalg.norm(t)
        o=cor+t*0.01; r=np.linalg.norm(Pb-o,axis=1); fit=reg&skin&(r>off)&(r<0.12)
        nn=Nb[fit].mean(0); nn/=np.linalg.norm(nn); fit&=(Nb@nn>0.2)
        u=t-nn*(t@nn); u/=np.linalg.norm(u); v=np.cross(nn,u)
        co=lambda X: ((X-o)@u/0.1,(X-o)@v/0.1,(X-o)@nn)
        mono=lambda a,b_: np.stack([a**i*b_**j for i in range(deg+1) for j in range(deg+1-i)],1)
        a,b_,h=co(Pb[fit]); A=mono(a,b_); w=np.ones(len(h))
        for _ in range(12):
            q=np.linalg.lstsq(A*w[:,None],h*w,rcond=None)[0]; e=h-A@q; w=1/np.sqrt(1+(e/0.006)**2)
        say('corner %+d: %d skin points, surface within %.4f (median), 90%% %.4f'%(sgn,fit.sum(),np.median(abs(e)),np.percentile(abs(e),90)))
        S=lambda X: X+nn*((mono(*co(X)[:2])@q)-co(X)[2])[:,None]
        z=np.where(reg&(r<R1)&(np.abs((Pb-o)@nn)<0.07))[0]; g=1-ss(R0,R1,r[z]); dd,ii=cKDTree(np.c_[co(C)[0],co(C)[1]]*0.1).query(np.c_[co(Pb[z])[0],co(Pb[z])[1]]*0.1); under=ss(0.010,0.022,db[ii])*(dd<0.012); s=S(Pb[z])-nn*np.maximum(np.where(skin[z],0.0,0.0015),DEEP*under)[:,None]
        Pn[z]=Pn[z]*(1-g[:,None])+s*g[:,None]
        rc=np.linalg.norm(C-o,axis=1); zc=np.where(rc<R1)[0]; gc=1-ss(R0,R1,rc[zc]); want=LIFT-(LIFT+DIVE)*(1-ss(0,ZONE,db[zc]))
        dC[zc]=(S(C[zc])+nn*want[:,None]-C[zc])*gc[:,None]
        # direction of the surface there
        X=C[zc]; ee=1e-3; du=(S(X+u*ee)-S(X-u*ee)); dv=(S(X+v*ee)-S(X-v*ee)); m=np.cross(du,dv); m/=np.linalg.norm(m,axis=1)[:,None]; m*=np.sign(m@nn)[:,None]
        dN[zc]=dN[zc]*(1-gc[:,None])+m*gc[:,None]; dN[zc]/=np.linalg.norm(dN[zc],axis=1)[:,None]
    out=copy.deepcopy(p); out['body']['keys']['tuck']=B+(Pn-Pb)
    for k in ck: out['mouthcap']['keys'][k]=ck[k]+dC
    out['mouthcap']['normals']=dN
    # the line goes along with the patch, ring by ring
    ct=cKDTree(C); L=ln['smile'].reshape(49,8,3); cen=L.mean(1); d,i=ct.query(cen,k=4); wt=1/(d**2+1e-6); mv=(dC[i]*wt[...,None]).sum(1)/wt.sum(1)[:,None]
    for k in ln: out['mouthline']['keys'][k]=(ln[k].reshape(49,8,3)+mv[:,None]).reshape(-1,3)
    return out
def show(D,p,ws=(dict(close=1,smile=1),),views=((-42,.16),(0,.2)),half=0.1,out='v.png',px=480):
    D2={k:dict(D[k]) for k in ('body','mouthcap','mouthline')}; B=D['body']['keys']['Basis']
    for nm in ('mouthcap','mouthline'): D2[nm]['keys']=p[nm]['keys']
    K=dict(D['body']['keys']); K['close']=K['close']+p['body']['keys']['tuck']-B; D2['body']['keys']=K
    D2['body']['cols']={'Col':('P','x',p['body']['col']['Col'])}; D2['mouthcap']['cols']={'Col':('P','x',p['mouthcap']['col']['Col'])}
    import fv; fv._c['x']=D2
    row([face('x',w,(0.06 if y else 0,1.25,2.68),half,yaw=y,px=px,shift=(s,0.03),extra=e) for w in ws for y,s in views for e in (('mouthcap',),('mouthcap','mouthline'))],out)
if __name__=='__main__':
    D=load('l1_pipo.pkl'); p=pickle.load(open('pipo_patch.pkl','rb')); q=corner2(D,p); pickle.dump(q,open('pipo_patch3.pkl','wb')); show(D,q)
