import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/tools')
import lip_even, lip_beak
lip_even.inside=lip_beak.inside
from fv import *
import fv,io,contextlib
D=load('l1_pipo.pkl'); b=D['body']; R=[]
for i,(k,r,s,pt) in enumerate(((100,60,0,0),(150,90,20,0),(150,120,60,0),(300,200,0,0))):
    lip_even.KEYS,lip_even.REST,lip_even.SKIN=k,r,s
    with contextlib.redirect_stdout(io.StringIO()): K2,c2,f=lip_even.even({k:v.copy() for k,v in b['keys'].items()},b['edges'],b['cols']['Col'][2].copy())
    q=dict(b,keys=K2); fv._c[str(i)]={'body':q}; fv._c['p%d'%i]={'body':dict(q,cols={'Col':(0,0,c2)})}
    pickle.dump((K2,c2),open('l2v%d.pkl'%i,'wb'))
ims=[face(('%d' if pt else 'p%d')%i,f,c,.17,yaw=y,px=400,shift=(.06 if y else 0,-.05)) for i in range(4) for pt in (0,) for f,y,c in (('joy_open',-42,(0.06,1.25,2.6)),('joy',0,(0,1.25,2.6)))]
row(ims[:4],'v1.png'); row(ims[4:],'v2.png'); a=Image.open('v1.png');o=Image.new('RGB',(1600,800));o.paste(a,(0,0));o.paste(Image.open('v2.png'),(0,400));o.save('v.png')
