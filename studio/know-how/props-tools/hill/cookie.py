"""cookie.py: stills of the giant cookie on kids_hill -> bk/cookie.json (one tile per frame)"""
import sys, json, math
import cams
from cams import H, A, T, on
sys.path[:0]=[cams.W+'core',cams.W+'camera']
import shots, propinfo
R=3.3; TH=0.86; FPS=24
def P(prop,name,x,y,yaw,z=None,**kw):
    return dict(kind='lib',prop=prop,name=name,pos=(x,y,H.ground_z(x,y) if z is None else z),yaw=yaw,size=propinfo.size(prop),**kw)
def face(phi): return math.degrees(math.atan2(math.cos(math.radians(phi)),-math.sin(math.radians(phi))))
def bake(name,tl,props):
    who=sorted({a[0] for t in tl for a in t['actors']}); frames=[]
    for i,t in enumerate(tl):
        u=shots._u(t['az'],t['el']); c=t['tgt']; pos=[c[q]+u[q]*t['d'] for q in range(3)]; acts={}
        for w in who:
            v=[a for a in t['actors'] if a[0]==w]
            J={k:[0,0,0] for k in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')}
            if v: _,x,y,yaw,z=v[0]
            else: x,y,yaw,z=3000.0,3000.0,0,0
            acts[w]=dict(loc=[x,y,z],yaw=math.radians(yaw),joints=J,face=None,vis=bool(v))
        frames.append(dict(t=i/FPS,cut=i,cam=dict(pos=pos,target=list(c),roll=0,fov=t['fov'],sx=0,sy=0),actors=acts,heads={}))
    d=dict(fps=FPS,frames=frames,set='kids_hill',look='toon3d',props=props,actors={w:w for w in who},joint_order={},abs0=3.0)
    json.dump(d,open('bk/%s.json'%name,'w')); json.dump([t['id'] for t in tl],open('bk/%s.ids'%name,'w')); print(name,[t['id'] for t in tl])

# ---- A: whole (front, three-quarter, edge), rolling, leaning ----
tl=[]; props=[P('giant_cookie','c_whole',6,-6,0)]
fr=[A('nubi',11.6,-5.6,0),A('tali',0.4,-5.6,0)]
tl.append(T('K1_whole_front',(6,-6,3.5),0,4,13.5,fr)); tl.append(T('K2_whole_34',(6,-6,3.4),55,10,14,fr)); tl.append(T('K3_whole_edge',(6,-6,3.4),-88,3,12,[A('nubi',6,-2.2,-90)]))
us=[0.47,0.54,0.61,0.80,0.80]
rollp=[]
def roll_tile(u,hh,az,el,id):
    c=H.line_xy('slope',u-0.07 if hh>20 else u); ch=[on('slope',u-d,o) for d,o in ((0.10,0.0),(0.17,1.6),(0.24,-1.2))]
    return T(id,(c[0],c[1],4.0),az,el,hh,[A('nubi',*ch[0]),A('tali',*ch[1]),A('moko',*ch[2])])
tr=[roll_tile(0.47,30,-18,-3,'K4_roll_a'),roll_tile(0.54,30,-18,-3,'K5_roll_b'),roll_tile(0.61,13,-28,2,'K6_roll_close')]
r=[on('slope',t,o) for t,o in ((0.72,0.0),(0.64,1.6),(0.56,-1.2))]
tr.append(T('K7_line9_wide',(30,-2,4.5),-62,11,44,[A('nubi',*r[0]),A('tali',*r[1]),A('moko',*r[2]),A('mellow',-6.0,-4.5,-60)]))
keys=[]
for i,u in enumerate(us):
    p=H.line_xy('slope',u); px,py,pz=H.wheel_pos(p[0],p[1],R); keys.append((i/FPS,px,py,180,pz))
rollp=[P('giant_cookie','c_roll',keys[0][1],keys[0][2],180,keys[0][4],roll='slope',path=keys)]
for nm,x,y,th in (('c_lean',-7,5.5,28),('c_low',-7,-3,72)):
    a=math.radians(th); z=H.ground_z(x,y)+R*math.cos(a)+TH/2*math.sin(a)-R
    props.append(P('giant_cookie',nm,x,y,0,z,path=[(0.0,x,y,0,z,th)]))
tl.append(T('K8_lean_and_low',(-7,1.5,2.6),-90,8,26,[A('moko',-7,9.6,-90),A('tali',-7,-7.6,-90)]))
bake('cookieA',tl,props)
bake('cookieD',tr,rollp)
# ---- B: bitten, upright, the bite at Mellow's mouth ----
props=[P('giant_cookie_bitten','c_bit',-1.6,-4.5,180)]
fb=[A('mellow',-6.5,-4.5,-90),A('nubi',4.6,-3.4,90)]
tl=[T('K9_bitten_side',(-2.6,-4.5,3.3),0,4,11,fb),T('K10_bite_close',(-4.9,-4.5,3.0),18,6,5.5,fb),T('K11_bitten_34',(-2.6,-4.5,3.3),-140,10,12,fb)]
bake('cookieB',tl,props)
# ---- C: shared, lying, four friends at the four bites; pieces on the grass ----
cx,cy,ps=3.0,0.0,45.0
props=[P('giant_cookie_shared','c_sh',cx,cy,ps),P('giant_cookie_piece','c_p1',9.2,3.4,20),P('giant_cookie_piece','c_p2',-2.6,-4.6,110)]
fr=[A(w,cx+4.9*math.cos(math.radians(ps+b)),cy+4.9*math.sin(math.radians(ps+b)),face(ps+b)) for w,b in (('mellow',0),('nubi',100),('tali',182),('moko',265))]
tl=[T('K12_line18_wide',(6,0,5.5),78,7,30,fr),T('K13_shared_high',(cx,cy,1.5),20,38,15,fr),T('K14_shared_low',(cx,cy,2.2),-60,8,13,fr),T('K15_piece_close',(9.2,3.4,0.5),10,25,3.2,fr)]
bake('cookieC',tl,props)
# ---- R: the 3 s rolling clip (grey, 12 fps): the cookie rolls down the slope, turn counted along the ground ----
N=36; FPS=12
keys=H.roll_keys('slope',0.0,3.0,0.30,0.62,R,36,180)
pr=[P('giant_cookie','c_roll',keys[0][1],keys[0][2],180,keys[0][4],roll='slope',path=keys)]
c=H.line_xy('slope',0.47)
tile=T('r',(c[0],c[1],5.0),-18,-3,36,[A('nubi',*on('slope',0.40,3.0))])
bake('cookieR',[dict(tile,id='r%02d'%i) for i in range(N)],pr)
d=json.load(open('bk/cookieR.json')); d['fps']=12
for i,f in enumerate(d['frames']): f['t']=i/12; f['cut']=0
json.dump(d,open('bk/cookieR.json','w'))
# ---- M: measuring pictures (telephoto, level): Mellow's face from the front; Mellow and the bitten cookie from the side ----
FPS=24
props=[P('giant_cookie_bitten','c_bit',-1.6,-4.5,180)]
fb=[A('mellow',-6.5,-4.5,-90)]
tl=[T('M_front',(-6.5,-4.5,3.0),-90,0,8.0,fb,fov=8.0),T('M_side',(-4.0,-4.5,3.2),0,0,9.0,fb,fov=8.0)]
bake('biteM',tl,props)
print('ground z at mellow',H.ground_z(-6.5,-4.5),'at cookie',H.ground_z(-1.6,-4.5))
