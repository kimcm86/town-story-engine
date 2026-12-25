"""setpass.py: the VP's list of 2026-12-25 for kids_hill -> bk/setA.json, setB.json, clipW2.json, clipW6.json"""
import sys, json, math
import cams
from cams import H, A, T
sys.path[:0]=[cams.W+'core',cams.W+'camera']
import shots
def bake(name,set_,tl,fps=24,times=None):
    who=sorted({a[0] for t in tl for a in t['actors']}); frames=[]
    for i,t in enumerate(tl):
        u=shots._u(t['az'],t['el']); c=t['tgt']; pos=[c[q]+u[q]*t['d'] for q in range(3)]; acts={}
        for w in who:
            v=[a for a in t['actors'] if a[0]==w]
            J={k:[0,0,0] for k in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')}
            if v: _,x,y,yaw,z=v[0]
            else: x,y,yaw,z=3000.0,3000.0,0,0
            acts[w]=dict(loc=[x,y,z],yaw=math.radians(yaw),joints=J,face=None,vis=bool(v))
        frames.append(dict(t=(times[i] if times else 0.0),cut=(0 if times else i),cam=dict(pos=pos,target=list(c),roll=0,fov=t['fov'],sx=0,sy=0),actors=acts,heads={}))
    d=dict(fps=fps,frames=frames,set=set_,look='toon3d',props=[],actors={w:w for w in who},joint_order={},abs0=3.0)
    json.dump(d,open('bk/%s.json'%name,'w')); json.dump([t['id'] for t in tl],open('bk/%s.ids'%name,'w')); print(name,len(tl))
def sub(t):   # pipo is not in the film-1 avatar folder: lolo stands in
    return dict(t,actors=[(('lolo',)+a[1:]) if a[0]=='pipo' else a for a in t['actors']])
def hh(t,h): return dict(t,d=h/(2*math.tan(math.radians(t['fov']/2))))
B={t['id']:sub(t) for t in cams.tiles()}
w1,w1b,w2,w3,w4,w6=(B[k] for k in ('W1_cookie9_slope_side','W1b_cookie9_pure_side','W2_cookie18_foot_up','W3_rock14_ridge_side','W4_rock19_path_front','W6_cloud18_top_sea'))
top=[A('lolo',180,-14,0)]
def high(id,az,el,h): return T(id,(120,-10,0),az,el,h,[])
A_=[w1,w1b,dict(hh(w4,26),id='W4_h26'),high('H1_high_az20',20,32,260),high('H2_high_az200',200,32,260)]
bake('setA','kids_hill',A_)
B_=[dict(hh(w6,32),id='W6_h32'),
    T('W5b_bright_az40',(180,-14,6.5),40,-5,26,[A('lolo',180,-14,220)]),T('W5c_bright_az-38',(180,-14,6.5),-38,-5,26,[A('lolo',180,-14,142)])]
for az in range(0,360,45): B_.append(T('D%03d'%az,(180,-14,5.0),az,7,44,top))
B_+= [dict(w2,id='S_W2_sea'),dict(w3,id='S_W3_sea'),dict(hh(w4,26),id='S_W4_sea'),dict(w1,id='S_W1_sea'),high('H3_sea_high_az20',20,32,260)]
bake('setB','kids_hill_sea',B_)
N=36
bake('clipW2','kids_hill',[dict(w2,id='c%02d'%i) for i in range(N)],fps=12,times=[i/12 for i in range(N)])
bake('clipW6','kids_hill_sea',[dict(hh(w6,32),id='c%02d'%i) for i in range(N)],fps=12,times=[i/12 for i in range(N)])
