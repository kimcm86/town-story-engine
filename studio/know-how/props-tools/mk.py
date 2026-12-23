"""synthetic bakes: one tile per frame (prop-fix harness; after the audit's aud/mk.py)"""
import sys,json,math,os
W='/tmp/claude-0/s/391583893702/scratchpad/fix_wt/bounce/'
sys.path[:0]=[W+'core',W+'moves',W+'camera']
import propinfo, shots, anim, sit as SI
FPS=24; FAR=(3000.0,3000.0)
_SIT={}
def seated(who, h):
    """actor state (joints, loc z) of `who` sitting on a seat h high"""
    if (who,h) not in _SIT:
        S=anim.Scene("t",duration=2/24,set_name="kids_meadow")
        a=S.actor(who,avatar=who,x=0,y=0,yaw=0)
        pose={"torso.pitch": SI.P["sit_pitch"], "legs.swing": 90 + SI.P["sit_pitch"],"legs.twist": -SI.P["leg_splay"], "arms.raise": SI.P["sit_arms_raise"],"arms.swing": SI.P["sit_arms_swing"], "head.nod": SI.P["head_rest"]}
        for c,v in anim._expand(pose).items(): a.ch[c].default=v
        a.ch["root.z"].default=h
        shots.shot(S,0,a,size="medium",move="hold")
        _SIT[(who,h)]=S.bake(24)["frames"][0]["actors"][who]
    return _SIT[(who,h)]
_POSE={}
def posed(who, pose):
    key=(who,tuple(sorted(pose.items())))
    if key not in _POSE:
        S=anim.Scene("t",duration=2/24,set_name="kids_meadow")
        a=S.actor(who,avatar=who,x=0,y=0,yaw=0)
        for c,v in anim._expand(pose).items(): a.ch[c].default=v
        shots.shot(S,0,a,size="medium",move="hold")
        _POSE[key]=S.bake(24)["frames"][0]["actors"][who]
    return _POSE[key]
def bake(name,set_name,tiles,look='kids_golden',held=None,effects=None):
    """tile: dict(id, tgt, az, el, d, fov=30, props=[(prop,x,y,z,yaw)], actors=[(who,x,y,yaw[,state|z])])"""
    n=len(tiles); P={}; A={}
    for i,t in enumerate(tiles):
        for j,p in enumerate(t.get('props',[])): P.setdefault((p[0],sum(1 for q in t['props'][:j] if q[0]==p[0])),{})[i]=p[1:]
        for a in t.get('actors',[]): A.setdefault(a[0],{})[i]=a[1:]
    props=[]
    for (k,dup),at in P.items():
        path=[]
        for i in range(n):
            x,y,z,yaw=at.get(i,(FAR[0],FAR[1],0,0)); path.append((i/FPS,x,y,yaw,z))
        props.append(dict(kind='lib',prop=k,name='%s%d'%(k,dup),pos=(FAR[0],FAR[1],0),yaw=0,size=propinfo.size(k),path=path,vis=[[0,True]]))
    frames=[]
    for i,t in enumerate(tiles):
        u=shots._u(t['az'],t['el']); c=t['tgt']
        pos=[c[q]+u[q]*t['d'] for q in range(3)]
        acts={}
        for w,at in A.items():
            v=at.get(i); J={k:[0,0,0] for k in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')}; z=0.0
            if v:
                x,y,yaw=v[0],v[1],v[2]
                if len(v)>3 and isinstance(v[3],dict): J=v[3]['joints']; z=v[3]['loc'][2]
                elif len(v)>3: z=v[3]
            else: x,y,yaw=FAR[0],FAR[1],0
            acts[w]=dict(loc=[x,y,z],yaw=math.radians(yaw),joints=J,face=None,vis=v is not None)
        frames.append(dict(t=t.get('t',i/FPS) if effects else 0.0,cut=i,cam=dict(pos=pos,target=list(c),roll=0,fov=t.get('fov',30),sx=0,sy=0),actors=acts,heads={}))
    d=dict(fps=FPS,frames=frames,set=set_name,look=look,props=props,actors={w:w for w in A},joint_order={},abs0=0.0)
    if held: d['held']=held
    if effects: d['effects']=effects
    json.dump(d,open('bk/%s.json'%name,'w'));json.dump([t['id'] for t in tiles],open('bk/%s.ids'%name,'w'));print(name,n)
def P(id,props,h,w,az,el=12,tz=None,**k):
    d=max(h,w)*1.15/(2*math.tan(math.radians(15)));return dict(id=id,tgt=(0,0,tz if tz is not None else h/2),az=az,el=el,d=d,props=props,**k)
L=lambda id,x,y,z,az,el,w,**k:dict(id=id,tgt=(x,y,z),az=az,el=el,d=w/(2*math.tan(math.radians(15))),**k)
