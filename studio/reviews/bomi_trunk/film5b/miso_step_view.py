import sys; sys.path.insert(0,'/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/tools')
from fv import *; import smooth_step
from collections import Counter
D=load('l1_miso.pkl'); b=D['body']; B0=b['co']; B=B0.copy(); c0=b['cols']['Col'][2]
for sd in 'LR': B=smooth_step.smooth(B,b['edges'],b['vn'],D['lidframe_'+sd]['mw'][:3,3])
T=tris_of(b['polys']); dl=posed(b,close=1,smile=1.1)-B0; s=D['cap_skin_L']; ST=tris_of(s['polys'])
m=(np.abs(B[:,0])<1.2)&(B[:,2]>2.7)&(B[:,2]<4.4)&(B[:,1]>.3); T=T[m[T].all(1)]; ims=[]
for X in (B0,B):
    for A in (dict(yaw=0,center=(-.5,1.2,3.25),half=.25,px=480),dict(yaw=42,center=(-.45,1.1,3.4),half=.6,px=480)): ims.append(view([(X+dl,T,c0,(1,1,1)),(s['co'],ST,s['cols']['Col'][2],(1,1,1))],**A))
row(ims,'v.png')
