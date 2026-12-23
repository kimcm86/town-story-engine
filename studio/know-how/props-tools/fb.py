"""fb.py <root> <tag>: film frames of mellow_race2 with the film's own cameras + close tiles at the contacts -> bk/<tag>NN.json"""
import sys,os,json,math
W=sys.argv[1].rstrip('/')+'/'; TAG=sys.argv[2]
sys.path[:0]=[W+'bounce/core',W+'bounce/moves',W+'bounce/camera',W+'bounce/tools']
import plan_story, shots
d=W+'bounce/clips/mellow_race2'
FPS,SEGS,frames_of,build=plan_story.load(d)
plan=json.load(open(d+'/plan.json'))
def C(nm,tgt,az,el,w,at=0.5): return ('c',nm,tgt,az,el,w,at)
u55=shots._u(-55,0)
PICK={0:[(1,.1),(1,.6),C('startflag_west',(-12.2,0.0,1.6),180,8,6.5)],
 1:[(1,.5),(2,.3),(2,.7)], 2:[(2,.5)], 3:[(1,.5)],
 5:[(1,.2),(1,.8),C('puddle_rim_near',(18+u55[0]*1.5,22+u55[1]*1.5,0.05),-55,7,2.6),C('puddle_rim_side',(18.0,20.4,0.05),-150,5,3.0)],
 6:[(1,.3),(1,.8)], 7:[(1,.5)], 8:[(1,.5)], 9:[(1,.5)], 10:[(1,.6)], 12:[(1,.5)], 13:[(1,.1),(1,.4)],
 15:[(1,.5),(1,.95),(2,.5),C('post_east',(12.6,64.0,1.0),180,7,6.0),C('post_west',(-12.6,64.0,1.0),180,7,6.0),
     C('finish_east_above',(12.6,66.0,0.3),180,50,9.0),C('arch_pot_east',(13.2,68.0,1.0),180,7,6.5)],
 17:[(1,.5),(2,.5)], 18:[(1,.6)], 20:[(2,.5)]}
jobs=[]
for i,picks in PICK.items():
    os.environ['SEG']=str(i); B=build(i).bake(FPS); fr=B['frames']; names=[s['name'] for s in plan['beats'][i]['shots']]
    out=[];ids=[];src=[]
    for p in picks:
        if p[0]=='c':
            _,nm,tgt,az,el,w,at=p; k=int((len(fr)-1)*at); g=json.loads(json.dumps(fr[k])); uu=shots._u(az,el); dd=w/(2*math.tan(math.radians(15)))
            g['cam']=dict(pos=[tgt[q]+uu[q]*dd for q in range(3)],target=list(tgt),roll=0,fov=30,sx=0,sy=0); ids.append(nm)
        else:
            cut,u=p; ks=[k for k,f in enumerate(fr) if f['cut']==cut]; k=ks[int((len(ks)-1)*u)]; g=fr[k]; ids.append('%s_%02d'%(names[cut-1],int(u*100)))
        g=dict(g); g['cut']=1000+len(out); out.append(g); src.append(k)
    B['frames']=out
    for p in B['props']:
        if p.get('path'):
            pa=p['path']; p['path']=[[j/FPS]+list(pa[min(k,len(pa)-1)][1:]) for j,k in enumerate(src)]
        if p.get('vis') and len(p['vis'])>1: print('vis',i,p.get('name'),p['vis'])
    B['effects']=[]
    nm='%s%02d'%(TAG,i); json.dump(B,open('bk/%s.json'%nm,'w')); json.dump(ids,open('bk/%s.ids'%nm,'w')); jobs.append(nm); print(nm,ids)
open('jobs_%s.txt'%TAG,'w').write(' '.join(jobs))
