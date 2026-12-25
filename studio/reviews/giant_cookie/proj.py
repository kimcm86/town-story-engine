"""quick screen boxes without Blender: proj.py beat:frames ..."""
import sys,math; sys.dont_write_bytecode=True
A=sys.argv[1:]; import os; W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0,W+'/studio/reviews/giant_cookie'); sys.argv=['x']
import cuts as C, hillmap as H
R0=dict(nubi=(2.0,5.6),somi=(1.9,6.0),tori=(2.0,6.0),mellow=(2.25,5.7))
def view(c,p):
    P,T=c['pos'],c['target']; f=[T[i]-P[i] for i in range(3)]; l=math.sqrt(sum(v*v for v in f)); f=[v/l for v in f]
    r=(f[1],-f[0],0); l=math.hypot(*r[:2]); r=(r[0]/l,r[1]/l,0); u=(r[1]*f[2]-0*f[1],0*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0])
    d=[p[i]-P[i] for i in range(3)]; z=sum(d[i]*f[i] for i in range(3))
    if z<.2: return None
    k=.5/math.tan(math.radians(c['fov'])/2)
    return 50+100*k*sum(d[i]*r[i] for i in range(3))/z*16/9+ (c.get('sx')or 0)*100, 50-100*k*sum(d[i]*u[i] for i in range(3))/z
def box(c,P):
    q=[view(c,p) for p in P]; q=[v for v in q if v]
    return (min(v[0] for v in q),max(v[0] for v in q),min(v[1] for v in q),max(v[1] for v in q)) if q else None
for a in A:
    b,fr=a.split(':'); d=C.st.build(int(b)).bake(24)
    for f in map(int,fr.split(',')):
        f=min(f,len(d['frames'])); F=d['frames'][f-1]; o='B%s f%-3d'%(b,f)
        for n,s in F['actors'].items():
            if n.startswith('_'): continue
            x,y,z=s['loc']; r,h=R0[n]; g=H.ground_z(x,y)
            if n=='mellow' and s.get('seat'): h-=.8
            B=box(F['cam'],[(x+r*math.cos(k*.785),y+r*math.sin(k*.785),g+zz) for k in range(8) for zz in (0,h)])
            o+=' | %s %.0f..%.0f h%.0f y%.0f'%((n[:4],B[0],B[1],B[3]-B[2],B[2]) if B else (n,0,0,0,0))
        for p in d['props']:
            if p.get('name')=='cookie' and p.get('path') and 'giant' in p['prop'] and 'shared' not in p['prop']:
                K=p['path']; t=(f-1)/24
                q=K[-1]
                for u,v in zip(K,K[1:]):
                    if u[0]<=t<=v[0]:
                        w=(t-u[0])/max(1e-9,v[0]-u[0]); q=[u[i]+(v[i]-u[i])*w for i in range(5)]; break
                yw=math.radians(q[3]); B=box(F['cam'],[(q[1]+3.3*math.cos(k*.39)*math.cos(yw)-e*math.sin(yw),q[2]+3.3*math.cos(k*.39)*math.sin(yw)+e*math.cos(yw),q[4]+3.3+3.3*math.sin(k*.39)) for k in range(16) for e in(-.45,.45)])
                if B:o+=' | COOKIE %.0f..%.0f w/h %.2f'%(B[0],B[1],(B[1]-B[0])*.5625/(B[3]-B[2]))
        print(o)
