import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/tools')
from fv import *
import lip_line, fv
D=load('l1_tali.pkl'); e=pickle.load(open('even_tali_d_patch.pkl','rb'))['body']; b=dict(D['body']); b['keys']=dict(b['keys']); b['keys'].update(e['keys']); c0=e['col']['Col']
c1=lip_line.line(b['keys'],b['edges'],c0,F=tris_of(b['polys']))
fv._c['a']={'body':dict(b,cols={'Col':(0,0,c0)})}; fv._c['b']={'body':dict(b,cols={'Col':(0,0,c1)})}
pickle.dump({'body':{'keys':e['keys'],'col':{'Col':c1}}},open('tali_e1t_patch.pkl','wb'))
row([face(k,'joy',(0,1.45,z),.17,px=560) for k in 'ab' for z in (3.76,)]+[face(k,'joy_open',(.1,1.4,3.85),.3,yaw=-42,px=560) for k in 'ab'],'v_ta.png')
