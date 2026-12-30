"""Pipo's beak corner (shut mouth). Cause: the cut of the mouth runs 0.015 further back along the beak than the shut-mouth patch covers
(the patch dives under the skin over its last part), so the end of the cut lay open as a dark pit; the smile line's end stood beside it.
The patch is drawn 0.05 further back at the two corners and lies over the lips up to near its new border; the line lies on it to its end."""
from geo import *
import pickle, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def ss(p,q,x):
    t=np.clip((x-p)/(q-p),0,1); return t*t*(3-2*t)
def fix(D, LINE=0.2, SH=0.05, LIFT=0.006, TUCK=0.008, PAINT=0.03, DIVE=0.010, ZONE=0.035, say=print):
    b=D['body']; cap=D['mouthcap']; ln=D['mouthline']
    c=b['cols']['Col'][2][:,:3]; KB=b['keys']; B=KB['Basis']
    H=dict(smile=1.0)
    Pb=posed(b,close=1,**H); C0=posed(cap,**H); Lh=posed(ln,**H).reshape(49,8,3)
    ct=tris_of(cap['polys']); n=len(C0)
    exc=c[:,2]-np.interp(c[:,1],[.31,.4,.5,.6,.9],[.04,.066,.113,.215,.262])   # blue beyond what beak orange to head yellow have: tongue pink mixed in
    skin=(c[:,0]>0.9)&(c[:,1]>0.27)&(exc<0.03)
    reg=(np.abs(Pb[:,0])<0.4)&(Pb[:,2]>2.3)&(Pb[:,2]<3.0)&(Pb[:,1]>0.9)
    # (by distance, not by rings of the mesh: the lips may be cut finer)
    ns=np.where(reg&~skin)[0]; dns=np.full(len(B),9.0); ri=np.where(reg)[0]
    dns[ri]=cKDTree(Pb[ns]).query(Pb[ri])[0]
    nearint=reg&(dns<0.012)
    far_skin=np.where(reg&skin&(dns>0.02))[0]; all_skin=np.where(reg&skin)[0]
    # smooth body normals (far from the cut)
    bt=tris_of(b['polys']); bt=bt[reg[bt].all(1)]
    Nb=np.zeros_like(Pb); fn=np.cross(Pb[bt[:,1]]-Pb[bt[:,0]],Pb[bt[:,2]]-Pb[bt[:,0]])
    for k in range(3): np.add.at(Nb,bt[:,k],fn)
    Nb/=np.maximum(np.linalg.norm(Nb,axis=1),1e-12)[:,None]
    tf=cKDTree(Pb[far_skin]); ta=cKDTree(Pb[all_skin])
    def idw(tree,idx,Q,A,k=6):
        d,i=tree.query(Q,k=k); w=1/(d**2+1e-6); return (A[idx[i]]*w[...,None]).sum(1)/w.sum(1)[:,None]
    Cn=cap['vn'].copy(); cc=cap['cols']['Col'][2].copy()
    Cnew=C0.copy(); U=np.zeros(n)
    ce=cap['edges']
    for sgn in (-1,1):
        dk=reg&(c.sum(1)<2.0)&(c[:,0]<0.92)&(Pb[:,2]>2.6)&(Pb[:,2]<2.8)       # the cut's dark inside
        xs=Pb[:,0]*sgn
        corner=Pb[dk&(xs>xs[dk].max()-0.006)].mean(0); t=corner-Pb[dk&(xs>0.10)&(xs<0.14)].mean(0); t/=np.linalg.norm(t)
        say('cut ends at',corner.round(3),'runs',t.round(2))
        q=(C0-corner)@t; side=C0[:,0]*sgn>0.05
        perp=np.linalg.norm((C0-corner)-q[:,None]*t,axis=1)
        u=ss(-0.09,0.0,q)*(1-ss(0.035,0.085,perp))*side
        # the shift lies in the surface: t without its part along the patch's normal
        tt=t-Cn*(Cn@t)[:,None]; tt/=np.maximum(np.linalg.norm(tt,axis=1),1e-9)[:,None]
        Cnew+=tt*(u*SH)[:,None]; U=np.maximum(U,u)
    mv=U>1e-3
    bc=b['cols']['Col'][2].copy(); npaint=0
    for sgn in (-1,1):
        xs=Pb[:,0]*sgn; dk=reg&(c.sum(1)<2.0)&(c[:,0]<0.92)&(Pb[:,2]>2.6)&(Pb[:,2]<2.8)
        corner=Pb[dk&(xs>xs[dk].max()-0.006)].mean(0); t=corner-Pb[dk&(xs>0.10)&(xs<0.14)].mean(0); t/=np.linalg.norm(t)
        q=(Pb-corner)@t; g=ss(-PAINT-0.02,-PAINT+0.005,q)*(xs>0.1)*reg*(np.linalg.norm(Pb-corner,axis=1)<0.09)*(~skin)
        tgt=idw(tf,far_skin,Pb,c)
        bc[:,:3]=bc[:,:3]*(1-g[:,None])+tgt*g[:,None]; npaint+=int((g>0.02).sum())
    xcut=np.abs(corner[0])
    say('the cut\'s last %.3f painted as the beak: %d points'%(PAINT,npaint))
    # distance to the patch's border along the patch (new places)
    from collections import Counter
    cnt=Counter()
    for p in cap['polys']:
        for i in range(len(p)): cnt[tuple(sorted((p[i],p[(i+1)%len(p)])))]+=1
    bd=np.array(sorted({v for e,k in cnt.items() if k==1 for v in e}))
    Lc=np.linalg.norm(Cnew[ce[:,0]]-Cnew[ce[:,1]],axis=1)
    G=coo_matrix((np.r_[Lc,Lc],(np.r_[ce[:,0],ce[:,1]],np.r_[ce[:,1],ce[:,0]])),shape=(n,n)).tocsr()
    db=dijkstra(G,indices=bd,min_only=True)
    # height over the lips: the highest skin point near by, measured along the smooth normal
    nn=idw(tf,far_skin,Cnew,Nb); nn/=np.linalg.norm(nn,axis=1)[:,None]
    want=LIFT-(LIFT+DIVE)*(1-ss(0.0,ZONE,db))
    hnew=np.zeros(n)
    for j in np.where(mv)[0]:
        ii=all_skin[ta.query_ball_point(Cnew[j],0.03)]
        if len(ii)==0: continue
        d=Pb[ii]-Cnew[j]; h=d@nn[j]; lat=np.linalg.norm(d-h[:,None]*nn[j],axis=1)
        near=lat<0.014
        hnew[j]=(np.percentile(h[near],85) if near.any() else h[np.argmin(lat)])+want[j]
    # evened out over the patch (the lips are rough), then on
    ci,cj=np.r_[ce[:,0],ce[:,1]],np.r_[ce[:,1],ce[:,0]]; deg=np.maximum(np.bincount(ci,minlength=n),1)
    def mean(X):
        s=np.zeros_like(X); np.add.at(s,ci,X[cj]); return s/(deg[:,None] if X.ndim>1 else deg)
    Cn2=Cn*(1-U[:,None])+nn*U[:,None]; Cn2/=np.linalg.norm(Cn2,axis=1)[:,None]
    Ch=Cnew+nn*(hnew*U)[:,None]
    for _ in range(60):
        dd=(mean(Ch)-Ch)[mv]; Ch[mv]+=0.5*nn[mv]*((dd*nn[mv]).sum(1)*np.minimum(1,2*U[mv]))[:,None]
    # never under the lips where it should lie over them
    for _ in range(2):
        for j in np.where(mv&(want>0.002))[0]:
            ii=all_skin[ta.query_ball_point(Ch[j],0.03)]
            if len(ii)==0: continue
            d=Pb[ii]-Ch[j]; h=d@nn[j]; lat=np.linalg.norm(d-h[:,None]*nn[j],axis=1); near=lat<0.012
            if near.any() and h[near].max()>-0.0015: Ch[j]+=nn[j]*(h[near].max()+0.0015)*U[j]
    say("patch: %d points moved, shift up to %.3f, border %d points"%(mv.sum(),np.linalg.norm(Ch-C0,axis=1).max(),len(bd)))
    # paint and keys of the moved points: as the skin there
    col=idw(tf,far_skin,Ch,c); cc[:,:3]=cc[:,:3]*(1-U[:,None])+col*U[:,None]
    CK={}
    for k in ('smile','sad','o'):
        d0=cap['keys'][k]-cap['keys']['Basis']; dbody=idw(ta,all_skin,Ch,KB[k]-B)
        CK[k]=d0*(1-U[:,None])+dbody*U[:,None]
    CB=Ch-CK['smile']*H['smile']
    capkeys={'Basis':CB}; capkeys.update({k:CB+v for k,v in CK.items()})
    # the smile line: on the patch to its end
    lk=ln['keys']; LB=lk['Basis']; newl={}
    def fit(Lp,Cp):
        R=Lp.reshape(49,8,3).copy(); cen=R.mean(1); rad=np.linalg.norm(R-cen[:,None],axis=2).max(1)
        cp,h,ti,d=closest_on_tris(cen,Cp,ct,k=24)
        tn=np.cross(Cp[ct[ti,1]]-Cp[ct[ti,0]],Cp[ct[ti,2]]-Cp[ct[ti,0]]); tn/=np.linalg.norm(tn,axis=1)[:,None]
        g=ss(0.05,0.10,np.abs(cen[:,0]))
        # over the patch's bumps: the highest patch point near by counts
        tc=cKDTree(Cp); hb=h.copy()
        for i in range(49):
            jj=tc.query_ball_point(cen[i],0.03)
            if jj:
                d=Cp[jj]-cen[i]; hh=d@tn[i]; lat=np.linalg.norm(d-hh[:,None]*tn[i],axis=1); nr=lat<max(rad[i],0.006)
                if nr.any(): hb[i]=min(h[i],-hh[nr].max())
        tgt=np.where(g>0,(1-g)*hb+g*(LINE*rad),hb)
        mvv=(tn*(tgt-hb)[:,None])
        for _ in range(3): mvv[1:-1]=0.25*mvv[:-2]+0.5*mvv[1:-1]+0.25*mvv[2:]
        R+=mvv[:,None,:]
        return R.reshape(-1,3)
    capB=capkeys['Basis']
    newl['Basis']=fit(LB,capB)
    for k in ('smile','sad','o'):
        newl[k]=fit(lk[k],capkeys[k])
    newl['hide']=newl['Basis']+(lk['hide']-LB)
    # the body's own "tuck" (on only while the patch shows): lining and lip paint that stood through the patch go under it
    tk=np.zeros_like(B); need=np.zeros(len(B))
    off=~skin
    cand=np.where(reg&(nearint|~skin|off))[0]
    tcap=cKDTree(Ch)
    for w in (dict(smile=1.0),dict(smile=0.3),dict(smile=1.2),dict(),dict(sad=1.0),dict(o=1.0),dict(smile=.5,o=.5)):
        Pw=posed(b,close=1,**w)[cand]; Cw=capkeys['Basis']+sum(v*(capkeys[k]-capkeys['Basis']) for k,v in w.items())
        cp,h,ti,d=closest_on_tris(Pw,Cw,ct,k=16); lat=np.sqrt(np.maximum(d*d-h*h,0))
        dbb=db[ct[ti]].min(1)
        bad=(lat<1e-4)&(h>-TUCK)&(dbb>np.where(skin[cand],np.where(nearint[cand],0.006,0.03),-1.0))
        need[cand[bad]]=np.maximum(need[cand[bad]],h[bad]+TUCK+0.004)
        if w==dict(smile=1.0):                                       # paint that shows beside the patch (the lip tool carried the tongue's pink out over the lower beak's rim)
            out=off[cand]&~bad&(d<0.015)&(h>-TUCK)&(np.abs(Pw[:,0])<xcut-PAINT)
            g=np.zeros(len(B)); g[cand[out]]=1.0
            tgt=idw(tf,far_skin,Pb,c); bc[:,:3]=bc[:,:3]*(1-g[:,None])+tgt*g[:,None]
            say("beside the patch: %d points painted as the beak"%out.sum())
    E=b['edges']; cm=np.zeros(len(B),bool); cm[cand]=True
    for _ in range(2):                                               # the points next to them go along: no face stands through
        nd=need.copy()
        np.maximum.at(nd,E[:,0],need[E[:,1]]); np.maximum.at(nd,E[:,1],need[E[:,0]])
        need=np.where(cm,nd,need)
    _,i1=tcap.query(Pb); tk=-Cn2[i1]*need[:,None]
    say("tuck: %d body points go under the patch, by up to %.3f"%((need>0).sum(),need.max()))
    return {'body':{'keys':{'tuck':B+tk},'col':{'Col':bc}},'mouthcap':{'keys':capkeys,'col':{'Col':cc},'normals':Cn2},'mouthline':{'keys':newl}}, U
if __name__=='__main__':
    D=load(sys.argv[1]); p,U=fix(D); pickle.dump(p,open(sys.argv[2],'wb'))
