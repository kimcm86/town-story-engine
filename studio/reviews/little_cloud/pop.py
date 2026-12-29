"""One-picture jumps without Blender: a foot that moves over 0.22 stud, or hips that go over 0.07 up or down, in one picture but not in the
pictures beside it. Finds the start of a walk that swaps the feet.   python3 studio/reviews/little_cloud/pop.py <clip> [shots]"""
import os,sys,numpy as np
W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))+'/'
sys.path[:0]=[W+'bounce/'+p for p in("core","moves","camera","tools","scenes","render")]+[W]
import plan_story
P=plan_story.Plan(W+'bounce/clips/'+sys.argv[1])
for b in [int(x)-1 for x in sys.argv[2:]] or range(len(P.p['beats'])):
    F=plan_story.build_beat(P,b).bake(24)['frames']
    for w in F[0]['actors']:
        A=[f['actors'].get(w) for f in F]
        if None in A or not A[0].get('feet'): continue
        X=np.array([[f[:2]+[f[4]] for f in a['feet']] for a in A],float); L=np.array([a['loc'] for a in A])
        d=np.linalg.norm(np.diff(X,axis=0),axis=2); z=np.abs(np.diff(L[:,2]))
        for i in range(len(d)):
            nb=np.vstack([d[max(0,i-1):i],d[i+1:i+2]]).max(0)
            nz=max(list(z[max(0,i-1):i])+list(z[i+1:i+2]))
            if ((d[i]>.22)&(d[i]>2*nb+.05)).any() or (z[i]>.07 and z[i]>2.5*nz): print('shot',b+1,w,'picture',i,'->',i+1,round((i+1)/24,2),'feet',d[i].round(2),'hips z',z[i].round(3))
