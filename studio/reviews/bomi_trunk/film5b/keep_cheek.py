"""keep_cheek.py: the round and the sad mouth pulled the cheek in under the still face patch round the eye (its border showed on the muzzle).
Under the patch the face now keeps its height in "sad" and "o"; from the border the pull comes back over FADE. Sideways moves stay.
-> cheek_<friend>.pkl for apply.py (after the friend's other patch)"""
import pickle, sys
from geo import *
from scipy.spatial import cKDTree
FADE=.18
def cheek(D,K):
    B=K['Basis']; out={}
    for key in ('sad','o'):
        X=K[key].copy()
        for sd in 'LR':
            V=D['cap_skin_'+sd]['co']; d=cKDTree(V).query(B)[0]; near=np.where(d<FADE+.3)[0]
            N=D['cap_skin_'+sd]['vn'].mean(0); N/=np.linalg.norm(N)          # one direction for the whole patch: no ribs
            t=np.clip((d-.03)/FADE,0,1); g=np.minimum((K[key]-B)@N,0)*(1-t*t*(3-2*t))*(d<FADE+.03)
            E=D['body']['edges']; E=E[(d[E]<FADE+.3).all(1)]; dg=np.maximum(np.bincount(E.ravel(),minlength=len(B)),1)
            for _ in range(80): g=.5*g+.5*(np.bincount(E[:,0],g[E[:,1]],len(B))+np.bincount(E[:,1],g[E[:,0]],len(B)))/dg
            X-=N*g[:,None]
        out[key]=X
    return out
if __name__=='__main__':
    from fv import *
    ims=[]
    for n,p,z in (('miso','miso_final.pkl',3.15),('tali','tali_e1t_patch.pkl',4.35)):
        D=load('l1_%s.pkl'%n); q=pickle.load(open(p,'rb')).get('body',{}); K=dict(D['body']['keys']); K.update(q.get('keys',{})); N=cheek(D,K)
        pickle.dump({'body':{'keys':N}},open('cheek_%s.pkl'%n,'wb')); B=K['Basis']; T=tris_of(D['body']['polys']); c=q.get('col',{}).get('Col',D['body']['cols']['Col'][2]); s=[D['cap_skin_'+x] for x in 'LR']
        m=(np.abs(B[:,0])<1.2)&(np.abs(B[:,2]-z)<.9)&(B[:,1]>.3); T=T[m[T].all(1)]
        for w in ({'o':.9,'wide':.15,'smile':.1},{'sad':1.}):
            for KK in (K,{**K,**N}):
                P=B+sum(v*(KK[k]-B) for k,v in w.items() if k in KK)
                ims.append(view([(P,T,c,(1,1,1))]+[(x['co'],tris_of(x['polys']),x['cols']['Col'][2],(1,1,1)) for x in s],yaw=0,center=(0,1.2,z),half=.8,px=450))
    row(ims[:4],'t1.png'); row(ims[4:],'t2.png'); from PIL import Image
    a,b=Image.open('t1.png'),Image.open('t2.png'); o=Image.new('RGB',(a.width,a.height*2)); o.paste(a,(0,0)); o.paste(b,(0,a.height)); o.save('v.png')
