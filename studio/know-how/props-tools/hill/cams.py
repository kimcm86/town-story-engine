"""The eight stills of kids_hill: six wides (camera-plan.md) and two close shots. One place for preview and bake."""
import sys, math
W='/tmp/claude-0/s/391583893702/scratchpad/hills_wt/bounce/'
sys.path[:0]=[W+'core',W+'moves',W+'camera']
import hillmap as H
FOV=40.0
def A(who,x,y,yaw,dz=0.0): return (who,x,y,yaw,H.ground_z(x,y)+dz)
def T(id,tgt,az,el,hh,actors,fov=FOV,set_='kids_hill',note=''):
    """tgt (x, y, height above the ground there), hh = picture height in studs at the target"""
    x,y,up=tgt; z=H.ground_z(x,y)+up
    return dict(id=id,tgt=(x,y,z),az=az,el=el,d=hh/(2*math.tan(math.radians(fov/2))),fov=fov,actors=actors,set=set_,note=note)
def on(line,t,off=0.0):
    x,y,z=H.line_xy(line,t); x2,y2,_=H.line_xy(line,min(1,t+0.01)); x1,y1,_=H.line_xy(line,max(0,t-0.01))
    tx,ty=x2-x1,y2-y1; l=math.hypot(tx,ty); return x-ty/l*off, y+tx/l*off, math.degrees(math.atan2(-tx,ty))   # yaw: facing along the line
def tiles():
    out=[]
    # W1 cookie line 9: three run down the long slope after the cookie; Mellow small under the tree at the foot
    r=[on('slope',t,o) for t,o in ((0.72,0.0),(0.64,1.6),(0.56,-1.2))]
    out.append(T('W1_cookie9_slope_side',(30,-2,4.5),-62,11,44,[A('nubi',*r[0]),A('tali',*r[1]),A('moko',*r[2]),A('mellow',-6.0,-4.5,-60)]))
    r=[on('slope',t,0.0) for t in (0.54,0.47,0.40)]; c=H.line_xy('slope',0.47)
    out.append(T('W1b_cookie9_pure_side',(c[0],c[1],4.5),-18,-4,40,[A('nubi',*r[0]),A('tali',*r[1]),A('moko',*r[2])]))
    # W2 cookie line 18: at the foot, four round the cookie, the slope they came down behind them
    out.append(T('W2_cookie18_foot_up',(6,0,5.5),78,7,30,[A('mellow',-3.5,-2.5,70),A('nubi',2.5,2.6,150),A('tali',4.5,-3.6,60),A('moko',7.6,0.4,95)]))
    # W3 rock line 14: low from the side, far: the ridge path against the sky
    r=[on('ridge',t,0.0) for t in (0.40,0.52,0.62)]
    c=H.line_xy('ridge',0.51)
    out.append(T('W3_rock14_ridge_side',(c[0],c[1],4.5),6,-13,36,[A('mellow',*r[0]),A('nubi',*r[1]),A('moko',*r[2])]))
    # W4 rock line 19: front side, a little high, the flower path; house and hills in layers behind
    r=[on('ridge',t,0.0) for t in (0.50,0.58)]
    c=H.line_xy('ridge',0.56)
    out.append(T('W4_rock19_path_front',(c[0],c[1],3.0),-62,10,32,[A('mellow',*r[0]),A('nubi',*r[1])]))
    # W5 cloud line 4: on the hilltop, from low behind Pipo: big sky, hills in layers below
    out.append(T('W5_cloud4_top_behind',(180,-14,7.0),150,-6,26,[A('pipo',180,-14,-25)]))
    # W6 cloud line 18: the widest: four on the hilltop, the far sea beyond
    out.append(T('W6_cloud18_top_sea',(180,-16,5.0),14,6,40,[A('pipo',176,-12,5),A('tali',181.5,-15.5,-10),A('moko',186,-11.5,-15),A('nubi',171.5,-17,20,2.0)],set_='kids_hill_sea'))
    # C1 close to the ground on the slope: feet in the grass
    x,y,yaw=on('slope',0.55,0.0)
    out.append(T('C1_slope_ground',(x+1.5,y,1.7),25,1.5,9.5,[A('nubi',x,y,yaw),A('tali',*on('slope',0.49,1.5))]))
    # C2 close under the resting tree
    out.append(T('C2_rest_tree',(-4.6,-4.0,2.6),-20,5,12,[A('mellow',-6.0,-4.5,-20),A('nubi',-2.6,-2.6,35)]))
    return out
