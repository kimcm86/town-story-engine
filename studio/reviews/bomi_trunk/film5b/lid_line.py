"""lid_line.py: the ring's line on the face with the eye widest open, for tools/clear_lid_line.py -> line_<friend>.pkl"""
import pickle
from ring import *
E={'pipo':1.0,'miso':1.0,'tali':1.05}
for n,s in E.items():
    D=load('l1_%s.pkl'%n); o={}
    for sd in 'LR':
        P=pose(D,sd,68,-68,s)['rim'][0].reshape(11,96,3); L=P[6]+(P[7]-P[6])*.1
        k=D['cap_skin_'+sd]; M=np.linalg.inv(k['mw']); f=lambda X: X
        print(n,sd,'patch frame',np.abs(k['mw']-np.eye(4)).max(), k.keys() if sd=='L' and n=='pipo' else '')
        o['cap_skin_'+sd]=(L,P[0].mean(0))
    pickle.dump(o,open('line_%s.pkl'%n,'wb'))
