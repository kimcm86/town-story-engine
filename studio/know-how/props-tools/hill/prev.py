"""prev.py: the stills drawn from the height grid alone (no Blender): where is the horizon, how big are the friends."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
import cams; H=cams.H
sys.path.insert(0, cams.W+'render/setlib')
def u(az,el):
    a,e=math.radians(az),math.radians(el); return np.array((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
xs,ys,Z=H.grid(); X,Y=np.meshgrid(xs,ys,indexing='ij')
gx,gy=np.gradient(Z); shade=np.clip(0.75+0.9*(gx*0.4-gy*0.5),0.45,1.1)
P=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); SH=shade.ravel()
fx,fy=np.meshgrid(np.arange(-700,900,8.0),np.arange(-900,700,8.0),indexing='ij'); FP=np.stack([fx.ravel(),fy.ravel(),np.zeros(fx.size)],1)
TREES=[(-9,-10,17)]+[(8,-30,10),(-26,-24,10),(-34,2,10),(30,-27,10),(52,-31,12),(74,-27,10),(93,-30,11),(114,-33,10),(139,-36,12),(158,-41,10),(197,-40,11),(207,-8,10),(28,42,11),(66,48,10),(104,44,12),(150,40,10),(192,30,11),(-22,30,10),(-48,-18,12),(102,-70,10),(139,-72,11),(120,-62,11)]
def draw(t,w=270,h=480):
    pos=np.array(t['tgt'])+u(t['az'],t['el'])*t['d']; f=-u(t['az'],t['el']); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); up=np.cross(r,f)
    tf=math.tan(math.radians(t['fov']/2))
    def proj(p):
        q=np.asarray(p,float)-pos; z=q@f; return 0.5*w+(q@r)/(z*tf*9/16)*0.5*w, 0.5*h-(q@up)/(z*tf)*0.5*h, z
    im=Image.new('RGB',(w,h),(150,205,250)); d=ImageDraw.Draw(im)
    items=[]
    sx,sy,sz=proj(FP); ok=(sz>1)
    for x_,y_,z_ in zip(sx[ok],sy[ok],sz[ok]): items.append((z_,x_,y_,max(1,8*h/(2*z_*tf)),(120,200,120) ))
    if t['set'].endswith('sea'):
        s2=FP[FP[:,1]<-300].copy(); s2[:,2]=0.3; sx,sy,sz=proj(s2); ok=sz>1
        for x_,y_,z_ in zip(sx[ok],sy[ok],sz[ok]): items.append((z_-1,x_,y_,max(1,8*h/(2*z_*tf)),(90,150,240)))
    sx,sy,sz=proj(P); ok=(sz>1)&(P[:,2]>0.012)
    for x_,y_,z_,s_ in zip(sx[ok],sy[ok],sz[ok],SH[ok]): items.append((z_,x_,y_,max(1,1.3*h/(2*z_*tf)),(int(110*s_),int(205*s_),int(115*s_))))
    for tx,ty,th in TREES:
        g=H.ground_z(tx,ty)
        for k in range(8):
            x_,y_,z_=proj((tx,ty,g+th*k/8));
            if z_>1: items.append((z_,x_,y_,max(1,(0.8 if k<5 else 5.0)*h/(2*z_*tf)),(150,110,80) if k<5 else (90,170,150)))
    for a in t['actors']:
        for k in range(6):
            x_,y_,z_=proj((a[1],a[2],a[4]+5.0*k/5))
            if z_>1: items.append((z_,x_,y_,max(1,(1.2 if k<5 else 1.6)*h/(2*z_*tf)),(240,60,60) if k<5 else (255,200,60)))
    items.sort(key=lambda i:-i[0])
    for z_,x_,y_,s_,c in items:
        if -50<x_<w+50 and -50<y_<h+50: d.rectangle((x_-s_/2,y_-s_/2,x_+s_/2,y_+s_/2),fill=c)
    gz=H.ground_z(pos[0],pos[1]); d.text((3,3),'%s\ncam z %.1f (ground %.1f)'%(t['id'],pos[2],gz),fill='black')
    return im
T=cams.tiles(); S=Image.new('RGB',(4*272,2*482),'white')
for i,t in enumerate(T): S.paste(draw(t),(i%4*272,i//4*482))
S.save(sys.argv[1] if len(sys.argv)>1 else 'prev.jpg',quality=88)
