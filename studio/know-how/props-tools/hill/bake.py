"""bake.py [job ...]: the stills as synthetic bakes (one tile per frame), one bake per set -> bk/<set>.json"""
import sys, json, math
import cams
sys.path[:0]=[cams.W+'core',cams.W+'camera']
import shots
FPS=24; FAR=(3000.0,3000.0)
T=cams.tiles()
extra=[dict(t,id='W6b_top_no_sea',set='kids_hill') for t in T if t['id'].startswith('W6')]
T=T+extra
sets={}
for t in T: sets.setdefault(t['set'],[]).append(t)
for name,tl in sets.items():
    who=sorted({a[0] for t in tl for a in t['actors']}); frames=[]
    for i,t in enumerate(tl):
        u=shots._u(t['az'],t['el']); c=t['tgt']; pos=[c[q]+u[q]*t['d'] for q in range(3)]
        acts={}
        for w in who:
            v=[a for a in t['actors'] if a[0]==w]
            J={k:[0,0,0] for k in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')}
            if v: _,x,y,yaw,z=v[0]
            else: x,y,yaw,z=FAR[0],FAR[1],0,0
            acts[w]=dict(loc=[x,y,z],yaw=math.radians(yaw),joints=J,face=None,vis=bool(v))
        frames.append(dict(t=0.0,cut=i,cam=dict(pos=pos,target=list(c),roll=0,fov=t['fov'],sx=0,sy=0),actors=acts,heads={}))
    d=dict(fps=FPS,frames=frames,set=name,look='toon3d',props=[],actors={w:w for w in who},joint_order={},abs0=3.0)
    json.dump(d,open('bk/%s.json'%name,'w')); json.dump([t['id'] for t in tl],open('bk/%s.ids'%name,'w')); print(name,[t['id'] for t in tl])
