"""Pipo's beak corners: a small smooth skin piece over each end of the cut, laid on what is seen there (pits closed, evened out), its border under the skin"""
from pipo2 import *
from scipy.ndimage import grey_closing, gaussian_filter, map_coordinates
def disc(D,p,A0=-0.13,A1=0.06,BR=0.088,LIFT=0.0025,DIVE=0.006,EDGE=0.30,NR=24,NA=72,SIG=1.6,SM=1.12,say=print,real=None):
    """the pieces are made for each shape of the shut mouth by itself (still, smiling SM, sad, round), so they lie on the beak in all of them"""
    b=D['body']; KB=b['keys']; B=KB['Basis']; c=p['body']['col']['Col'][:,:3]; tk=p['body']['keys']['tuck']-B; cap=D['mouthcap']; ck=p['mouthcap']['keys']
    P0=posed(b,close=1,smile=1.0); c0=b['cols']['Col'][2][:,:3]
    reg=(np.abs(P0[:,0])<0.4)&(P0[:,2]>2.3)&(P0[:,2]<3.0)&(P0[:,1]>0.9)
    skin=(c0[:,0]>0.9)&(c0[:,1]>0.27)&(c0[:,2]-np.interp(c0[:,1],[.31,.4,.5,.6,.9],[.04,.066,.113,.215,.262])<0.03)
    bt=tris_of(b['polys']); bt=bt[reg[bt].all(1)]; ct=tris_of(cap['polys'])
    rr=np.linspace(0,1,NR+1)[1:]; th=2*np.pi*np.arange(NA)/NA; mid=(A0+A1)/2; ar=(A1-A0)/2
    uu=np.r_[mid,(mid+ar*rr[:,None]*np.cos(th)).ravel()]; vv=np.r_[0,(BR*rr[:,None]*np.sin(th)).ravel()]; UP=0.008; R=np.r_[0,np.repeat(rr,NA)]
    px=0.0025; m=64; g0=-m*px; size=2*m+1
    def top(P,T,o,u,v,nn,H):
        x=((P-o)@u-g0)/px; y=((P-o)@v-g0)/px; z=(P-o)@nn; T=T[((x[T]>-5)&(x[T]<size+5)&(y[T]>-5)&(y[T]<size+5)&(z[T]>-0.12)).all(1)]
        for tt in T:
            a,b_,h=x[tt],y[tt],z[tt]; x0,x1=max(0,int(np.ceil(a.min()))),min(size-1,int(a.max())); y0,y1=max(0,int(np.ceil(b_.min()))),min(size-1,int(b_.max()))
            if x0>x1 or y0>y1: continue
            d=(b_[1]-b_[2])*(a[0]-a[2])+(a[2]-a[1])*(b_[0]-b_[2])
            if abs(d)<1e-12: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w0=((b_[1]-b_[2])*(X-a[2])+(a[2]-a[1])*(Y-b_[2]))/d; w1=((b_[2]-b_[0])*(X-a[2])+(a[0]-a[2])*(Y-b_[2]))/d; w2=1-w0-w1
            q=np.where((w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6),w0*h[0]+w1*h[1]+w2*h[2],-1.0); s=(slice(y0,y1+1),slice(x0,x1+1)); H[s]=np.maximum(H[s],q)
        return H
    s=lambda G,a,b_: map_coordinates(G,[(b_-g0)/px,(a-g0)/px],order=1,mode='nearest')
    def frame(sgn,W):
        Pb=posed(b,close=1,**W); xs=P0[:,0]*sgn; dk=reg&(c0.sum(1)<2.0)&(c0[:,0]<0.92)&(P0[:,2]>2.6)&(P0[:,2]<2.8)
        end=dk&(xs>xs[dk].max()-0.006); o=Pb[end].mean(0); t=o-Pb[dk&(xs>0.10)&(xs<0.14)].mean(0); t/=np.linalg.norm(t)
        r=np.linalg.norm(P0-P0[end].mean(0),axis=1); Nb=np.zeros_like(Pb); fn=np.cross(Pb[bt[:,1]]-Pb[bt[:,0]],Pb[bt[:,2]]-Pb[bt[:,0]])
        for k in range(3): np.add.at(Nb,bt[:,k],fn)
        Nb/=np.maximum(np.linalg.norm(Nb,axis=1),1e-12)[:,None]
        nn=Nb[reg&skin&(r>0.03)&(r<0.09)].mean(0); nn/=np.linalg.norm(nn); u=t-nn*(t@nn); u/=np.linalg.norm(u); v=np.cross(nn,u); o=o+v*np.sign(v[2])*UP
        return (Pb+tk if real is None else posed(dict(keys=real),close=1,tuck=1,**W)),ck['Basis']+sum(w*(ck[k]-ck['Basis']) for k,w in W.items()),o,u,np.cross(nn,u),nn,r
    def surf(sgn,W):
        Pt,C,o,u,v,nn,r=frame(sgn,W); H=top(C,ct,o,u,v,nn,top(Pt,bt,o,u,v,nn,np.full((size,size),-1.0)))
        Hc=grey_closing(H,footprint=np.hypot(*np.mgrid[-9:10,-9:10])<=9.5); Z=gaussian_filter(Hc,SIG*2)
        for _ in range(25): Z=gaussian_filter(np.maximum(Z,H+0.0008),SIG)
        e=ss(1-EDGE,1.0,R); hz=s(Z,uu,vv)+LIFT; h=hz*(1-e)+(np.minimum(hz,s(gaussian_filter(Hc,1.0),uu,vv))-DIVE)*e
        Zn=gaussian_filter(Z,5.0); ee=0.004; gx=(s(Zn,uu+ee,vv)-s(Zn,uu-ee,vv))/(2*ee); gy=(s(Zn,uu,vv+ee)-s(Zn,uu,vv-ee))/(2*ee); N=nn-u*gx[:,None]-v*gy[:,None]
        return o+u*uu[:,None]+v*vv[:,None]+nn*h[:,None],N/np.linalg.norm(N,axis=1)[:,None]
    f0=[(0,1+j,1+(j+1)%NA) for j in range(NA)]+[(1+q*NA+j,1+(q+1)*NA+j,1+(q+1)*NA+(j+1)%NA,1+q*NA+(j+1)%NA) for q in range(NR-1) for j in range(NA)]
    F=[];Nn=[];Co=[];K={k:[] for k in ('Basis','smile','sad','o')}; n1=len(uu)
    for i,sgn in enumerate((-1,1)):
        X0,_=surf(sgn,{}); X1,N=surf(sgn,dict(smile=SM)); K['Basis'].append(X0); K['smile'].append(X0+(X1-X0)/SM)
        for k in ('sad','o'): K[k].append(surf(sgn,{k:1.0})[0])
        P1=posed(b,close=1,smile=SM); r=frame(sgn,dict(smile=SM))[6]; fs=np.where(reg&skin&(r>0.03)&(r<0.2))[0]; d,j=cKDTree(P1[fs]).query(X1,k=8); w=1/(d**2+2e-5); w/=w.sum(1)[:,None]
        Co.append(np.c_[(c[fs[j]]*w[...,None]).sum(1),np.ones(n1)]); Nn.append(N); a=X1[list(f0[60])]
        f=f0 if np.cross(a[1]-a[0],a[2]-a[0])@N[60]>0 else [q[::-1] for q in f0]; F+=[tuple(k+i*n1 for k in q) for q in f]
    K={k:np.vstack(v) for k,v in K.items()}; x=dict(keys=K,polys=F,col=np.vstack(Co),normals=np.vstack(Nn))
    out=copy.deepcopy(p); ln=out['mouthline']['keys']
    # where the beak still comes through the pieces, and the smile line laid on them, shape by shape
    inn=R<0.75; ln0={k:v.copy() for k,v in ln.items()}
    for nm,W in (('Basis',{}),('smile',dict(smile=SM)),('sad',dict(sad=1.0)),('o',dict(o=1.0)),(None,dict(smile=.5)),(None,dict(smile=1.0)),(None,dict(smile=1.3)),(None,dict(smile=.3,sad=.4))):
        L=ln0['Basis']+sum(w*(ln0[k]-ln0['Basis']) for k,w in W.items()); L=L.reshape(49,8,3); mv=np.zeros((49,3)); X=K['Basis']+sum(w*(K[k]-K['Basis']) for k,w in W.items()); bad=[]
        for i,sgn in enumerate((-1,1)):
            Pt,C,o,u,v,nn,r=frame(sgn,W); H=top(C,ct,o,u,v,nn,top(Pt,bt,o,u,v,nn,np.full((size,size),-1.0))); Y=X[i*n1:(i+1)*n1]-o
            bad.append((s(H,Y@u,Y@v)-Y@nn)[inn].max()); cen=L.mean(1)-o; a,b_=cen@u,cen@v; ins=((a-mid)/ar)**2+(b_/BR)**2<1.0
            dd,j=cKDTree(np.c_[Y@u,Y@v]).query(np.c_[a,b_],k=3); w=1/(dd+1e-4); t_=((Y@nn)[j]*w).sum(1)/w.sum(1); mv+=nn*np.where(ins,np.maximum(t_-cen@nn,0),0)[:,None]
        say('  %-22s beak through the pieces by %.4f / %.4f'%(W,*bad))
        if nm:
            for _ in range(6): mv[1:-1]=.25*mv[:-2]+.5*mv[1:-1]+.25*mv[2:]
            Ln=(L+mv[:,None]).reshape(-1,3); ln[nm]=Ln if nm!='smile' else ln['Basis']+(Ln-ln['Basis'])/SM
    ln['hide']=ln['Basis']+(ln0['hide']-ln0['Basis'])
    return out,x
def merged(D,p,x):
    D2=dict(D); cap=dict(D['mouthcap']); n=len(cap['co']); cap['polys']=list(cap['polys'])+[tuple(i+n for i in q) for q in x['polys']]; D2['mouthcap']=cap
    p=copy.deepcopy(p); m=p['mouthcap']; m['keys']={k:np.vstack([m['keys'][k],x['keys'][k]]) for k in m['keys']}; m['col']={'Col':np.vstack([m['col']['Col'],x['col']])}
    return D2,p
if __name__=='__main__':
    D=load('l1_pipo.pkl'); p=pickle.load(open('pipo_patch.pkl','rb')); K2,c2=pickle.load(open('l2v1.pkl','rb')); K1=D['body']['keys']; c1=D['body']['cols']['Col'][2]
    for k in ('smile','sad','o'): K2[k]=0.5*K2[k]+0.5*(K2['Basis']+K1[k]-K1['Basis'])
    sh=lambda K: K['close']+1.12*(K['smile']-K['Basis']); K=dict(K2); K['tuck']=K2['Basis']+(p['body']['keys']['tuck']-K1['Basis'])+(sh(K1)-sh(K2))
    q,x=disc(D,p,real=K); pc=p['body']['col']['Col']; c=np.where(((np.abs(pc-c1).max(1)>.01)&(np.abs(K1['Basis'][:,0])<.09))[:,None],pc,c2)
    pickle.dump({'body':{'keys':K,'col':{'Col':c}},'mouthcap':{**q['mouthcap'],'extra':x},'mouthline':q['mouthline']},open('pipo_final.pkl','wb'))
    D['body']['keys']=K2; D['body']['cols']['Col']=('P','x',c); q['body']={'keys':{'tuck':K['tuck']},'col':{'Col':c}}; D2,q2=merged(D,q,x)
    show(D2,q2,ws=(dict(close=1,smile=1.12),dict(close=1,smile=.4)),half=.12,px=400)
