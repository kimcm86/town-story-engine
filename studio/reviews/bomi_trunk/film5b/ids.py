from ring import *
def idview(ms,yaw,c,half,px=360,el=3.0):
    """object and face number in front, and whether seen from behind"""
    a=np.radians(yaw); e=np.radians(el); Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    right=np.array([-1.,0,0]); fwd=np.array([0,-np.cos(e),-np.sin(e)]); up=np.cross(fwd,right); up=up if up[2]>0 else -up
    zb=np.full((px,px),1e9); ob=np.full((px,px),-1); fi=np.zeros((px,px),int); bk=np.zeros((px,px),bool); c=Rz@np.asarray(c,float)
    for oi,(P,T) in enumerate(ms):
        Q=P@Rz.T-c; X=(Q@right/half*.5+.5)*px; Y=(.5-Q@up/half*.5)*px; Z=Q@fwd
        n=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]])@fwd
        for k,t in enumerate(T):
            x,y,z=X[t],Y[t],Z[t]
            x0,x1=int(max(0,np.floor(x.min()))),int(min(px-1,np.ceil(x.max()))); y0,y1=int(max(0,np.floor(y.min()))),int(min(px-1,np.ceil(y.max())))
            if x0>x1 or y0>y1: continue
            d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-12: continue
            GX,GY=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            w0=((y[1]-y[2])*(GX-x[2])+(x[2]-x[1])*(GY-y[2]))/d; w1=((y[2]-y[0])*(GX-x[2])+(x[0]-x[2])*(GY-y[2]))/d; w2=1-w0-w1
            zz=w0*z[0]+w1*z[1]+w2*z[2]; s=(slice(y0,y1+1),slice(x0,x1+1)); ok=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(zz<zb[s])
            if ok.any(): zb[s][ok]=zz[ok]; ob[s][ok]=oi; fi[s][ok]=k; bk[s][ok]=n[k]>0
    return ob,fi,bk
def parts(D,sd,up,lo,drop=None):
    o=pose(D,sd,up,lo); rp=[p for i,p in enumerate(D['rim_'+sd]['polys']) if drop is None or i not in drop]
    b=D['body']; P=b['co']
    if '_bt' not in D:
        m=(np.abs(P[:,0])<1.3)&(P[:,2]>D['lidframe_R']['loc'][2]-.7)&(P[:,2]<D['lidframe_R']['loc'][2]+.7)&(P[:,1]>0.2); t=tris_of(b['polys']); D['_bt']=t[m[t].all(1)]
    ms=[(P,D['_bt']),(o['rim'][0],tris_of(rp)),(o['lidD_'][0],tris_of(D['lidD_'+sd]['polys'])),(o['lidU_'][0],tris_of(D['lidU_'+sd]['polys'])),(o['eye'][0],tris_of(D['eye_'+sd]['polys']))]
    for nm in ('cap_skin_'+sd,):
        if nm in D: ms.append((D[nm]['co'],tris_of(D[nm]['polys'])))
    return ms
if __name__=='__main__':
    from collections import Counter
    for f in sys.argv[1:]:
        D=load(f)
        for sd in 'LR':
            c=np.array(D['lidframe_'+sd]['loc'])+[0,.25,0]; back=Counter(); front=Counter()
            tp=np.repeat(np.arange(len(D['rim_'+sd]['polys'])),2)
            for up,lo in ((55,-40),(35.5,-31.25),(28,-27),(21,-22.5),(13,-18),(6.5,-13.75),(1,-10)):
                ms=parts(D,sd,up,lo); s=''
                for yaw in (0,-42,42):
                    ob,fi,bk=idview(ms,yaw,c,.62,px=300); r=ob==1; back.update(tp[fi[r&bk]].tolist()); front.update(tp[fi[r&~bk]].tolist()); s+=' %d'%(r&bk).sum()
                print(f,sd,lo,'ring seen from behind, px:',s)
            p=D['rim_'+sd]['polys']; print({(min(v//96 for v in p[k]),sorted(v%96 for v in p[k])[0]):(n,front[k]) for k,n in back.items() if n>2})
