import sys, math, numpy as np, cams; H=cams.H
def u(az,el):
    a,e=math.radians(az),math.radians(el); return np.array((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
def ndc(t,p):
    pos=np.array(t['tgt'])+u(t['az'],t['el'])*t['d']; f=-u(t['az'],t['el']); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); up=np.cross(r,f); tf=math.tan(math.radians(t['fov']/2))
    q=np.asarray(p,float)-pos; z=q@f; return round((q@r)/(z*tf*9/16),2), round((q@up)/(z*tf),2), round(5.0/(2*z*tf),3), pos
for t in cams.tiles():
    if len(sys.argv)>1 and not t['id'].startswith(sys.argv[1]): continue
    print(t['id'])
    for a in t['actors']:
        x,y,s,pos=ndc(t,(a[1],a[2],a[4]+2.5)); print('   %-7s x %5.2f y %5.2f  height %.3f'%(a[0],x,y,s))
    x,y,s,pos=ndc(t,(-9,-10,10)); print('   rest tree x %.2f y %.2f ; cam'%(x,y),[round(v,1) for v in pos],'ground',round(H.ground_z(pos[0],pos[1]),1))
