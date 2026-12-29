"""Film 5 without Blender: is the little cloud or a breath in front of a face, and where is the cloud in the picture? KIDS_AVATARS=<models> python3 studio/reviews/little_cloud/cover.py"""
import sys
import os
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0]=[W+'/bounce/'+p for p in('core','moves','camera','tools','scenes','render')]+[W]
import numpy as np, plan_story,cloudplay as C, little_cloud_layout as L, cloudshape as CS
D,_=CS.ball(14); SH={k:CS.shape(D,k) for k in CS.SHAPES}; SH['tiptoe']=CS.tiptoe(SH['normal'])
P=plan_story.Plan(W+'/bounce/clips/little_cloud'); EZ=dict(pipo=3.45,bomi=3.9,miso=3.6,tali=4.9)
for n in range(1,25):
    S=plan_story.build_beat(P,n-1); d=S.bake(24); A={a.name:a for a in S.actors if a.name in P.p['beats'][n-1]['place']}; hit={}; row=[]
    for k,f in enumerate(d['frames']):
        c=f['cam']; cam=dict(pos=c['pos'],target=c['target'],fov=c['fov']) if 'pos' in c else L.cam_dict(c); cp=np.array(cam['pos'])-np.array([*L.TOP,L.TOP_Z])
        pj=lambda p:np.array(L.project(cam,(p[0]+L.TOP[0],p[1]+L.TOP[1],p[2]+L.TOP_Z)))
        E={}
        for a in A.values():
            h=C.head(a,k/24)[1]
            for q in (h((-.55,1.1,EZ[a.name])),h((.55,1.1,EZ[a.name]))): E.setdefault(a.name,[]).append((pj(q),np.linalg.norm(q-cp)))
        cf=d['cloud5']['frames'][k]
        if 'small' in cf:
            s=cf['small']; V=SH['normal']+sum(v*(SH[m]-SH['normal']) for m,v in zip(C.KINDS,s['w']))
            V=(C.turn_of(s['q'])@(V*np.array(s['sc'])).T).T+np.array(s['at']); Q=np.array([pj(v) for v in V]); lo,hi=Q.min(0),Q.max(0); dist=np.linalg.norm(np.array(s['mid'])-cp)
            if k%8==0 or k==len(d['frames'])-1: row.append('%.2f-%.2f/%.2f-%.2f'%(lo[0],hi[0],lo[1],hi[1]))
            for m,es in E.items():
                if any(((e-(lo+hi)/2)/((hi-lo)/2)@((e-(lo+hi)/2)/((hi-lo)/2)))<.9 and dist<z for e,z in es): hit.setdefault('cloud over '+m,[]).append(k)
        for mt,x,y,z,r in cf['puffs']:
            p=np.array([x,y,z]); q=pj(p); rr=abs(pj(p+np.array([0,0,r]))[1]-q[1])
            for m,es in E.items():
                if any(np.hypot((e-q)[0]*9/16,(e-q)[1])<rr and np.linalg.norm(p-cp)<zz for e,zz in es): hit.setdefault(mt+' over '+m,[]).append(k)
    print(n,'cloud',' '.join(row)); 
    for h,v in hit.items(): print('     **',h,'frames',v[0],'to',v[-1],'(%d)'%len(set(v)),flush=True)
