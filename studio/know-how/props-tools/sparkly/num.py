import sys,os
sys.path[:0]=["bounce/core","bounce/moves","bounce/scenes"]
import sparkly_layout as L
for sh in L.LIST:
    print("==",sh["shot"],"print/org at",[round(v*100) for v in L.project(L.cam_dict(L.camera(sh)),(*sh["org"],0))])
    for n,b in sorted(L.measure(sh).items(),key=lambda q:q[1]["left"]): print("  %-5s face %4.0f..%4.0f ears %4.0f..%4.0f top %3.0f chin %3.0f feet %3.0f seen %3.0f"%(n,*[100*b[k] for k in("left","right","ear_left","ear_right","top","chin","feet","seen")]))
