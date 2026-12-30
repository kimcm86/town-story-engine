import sys,pickle,os; sys.path.insert(0,'/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/tools')
os.environ['TONGUE']='soft'
import lip_even, lip_beak, plain_tongue, io, contextlib
from fv import *
import fv
orig=lip_even.inside
D=load('l1_miso.pkl'); b=D['body']; ims=[]
P=b['keys']['Basis']; m=np.linalg.norm(b['keys']['close']-P,axis=1)>.02; z=(P[m][:,2].min()+P[m][:,2].max())/2; y=P[m][:,1].max()
for i,(k,r,s) in enumerate(((100,60,0),(150,90,20),(300,30,30))):
    lip_even.KEYS,lip_even.REST,lip_even.SKIN=k,r,s
    with contextlib.redirect_stdout(io.StringIO()): K2,c2,f=lip_even.even({k:v.copy() for k,v in b['keys'].items()},b['edges'],b['cols']['Col'][2].copy())
    c3=plain_tongue.plain(K2,b['edges'],c2); fv._c['m']={'body':dict(b,keys=K2,cols={'Col':(0,0,c3)})}; pickle.dump((K2,c3),open('m_v%d.pkl'%i,'wb'))
    for f,yw in (('joy',0),('joy_open',-42)): ims.append(face('m',f,(0,y,z-.05),.3,yaw=yw,px=330,shift=(.05 if yw else 0,0)))
row(ims,'v_ml.png'); ims=[]
D=load('l1_pipo.pkl'); pb=D['body']; fv._c['p0']={'body':pb}
for i in (0,1):
    K2,c2=pickle.load(open('l2v%d.pkl'%i,'rb')); fv._c['p%d'%(i+1)]={'body':dict(pb,keys=K2,cols={'Col':(0,0,c2)})}
for k in ('p0','p1','p2'):
    for yw in (-42,0): ims.append(face(k,dict(close=1,smile=1),(.06 if yw else 0,1.25,2.7),.13,yaw=yw,px=330,shift=(.13 if yw else .18,0.03)))
row(ims,'v1.png'); o=Image.new('RGB',(1980,660)); o.paste(Image.open('v_ml.png'),(0,0)); o.paste(Image.open('v1.png'),(0,330)); o.save('v.png')
