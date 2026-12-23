import sys,os,json,math
W='/tmp/claude-0/s/391583893702/scratchpad/fix_wt/'
sys.path[:0]=[W+'bounce/core',W+'bounce/moves',W+'bounce/camera',W+'bounce/tools']
import plan_story, shots
d='/tmp/claude-0/s/391583893702/scratchpad/pf/clipt'
plan=json.load(open(W+'bounce/clips/mellow_race2/plan.json'))
b=plan['beats'][0]
b['place']['nubi']=[18.0,30.0,90]; b['place']['moko']=[18.0,44.0,90]; b['place']['lolo']=[18.0,52.0,90]
b['do']=[x for x in b['do'] if x.get('who') not in ('nubi','moko','lolo')]
b['do']+=[{"who":"nubi","do":"jump","at":0.3,"height":1.3},
          {"who":"lolo","do":"jump","at":0.3,"height":1.3},
          {"who":"moko","do":"climb","on":"stones3","dur":0,"at":0},{"who":"moko","do":"hop","at":0.4}]
b['props']=b.get('props',[])+[{"prop":"stepping_stones","name":"stones","pos":[18.0,43.65,0]}]
json.dump(plan,open(d+'/plan.json','w'))
FPS,SEGS,frames_of,build=plan_story.load(d)
os.environ['SEG']='0'
S=build(0); B=S.bake(FPS); fr=B['frames']
z=[f['actors']['nubi']['loc'][2] for f in fr]
print('nubi z',[round(v,2) for v in z[:40]])
print('moko z',[round(f['actors']['moko']['loc'][2],2) for f in fr[:30:2]])
print('dust',[(e['kind'],round(e['t'],3),e.get('pos'),e.get('n')) for e in B['effects'] if e['kind']=='dust'])
apex=max(range(40),key=lambda i:z[i]); land=next(i for i in range(apex,60) if z[i]<=z[0]+0.02)
print('apex',apex,'land',land,'stand z',z[0], 'settled z', z[min(land+16,len(z)-1)])
def cam(f,who,az,el,dd,tz=1.3,dx=0):
    g=json.loads(json.dumps(f)); a=f['actors'][who]; c=(a['loc'][0]+dx,a['loc'][1],tz); u=shots._u(az,el)
    g['cam']=dict(pos=[c[q]+u[q]*dd for q in range(3)],target=list(c),roll=0,fov=30,sx=0,sy=0); return g
# contiguous frames 0..land+9 keep timing (effects are keyed by frame number); camera per frame
out=[];ids=[]
last=land+9
def tcam(f,nm,az,el,dd,tz,dx=0.0): return cam(f,'tali',az,el,dd,tz=tz,dx=dx)
for k in range(0,last+1):
    f=fr[k]; r=k-land
    if k==0: g=cam(f,'moko',90,8,7,tz=1.0); ids.append('stone_plan_stand')
    elif k==1: g=cam(f,'moko',90,4,3.6,tz=0.6); ids.append('stone_plan_feet')
    elif k==2: g=cam(f,'moko',20,10,4.2,tz=0.6); ids.append('stone_plan_feet_side')
    elif k==3: g=tcam(f,'t',15,4,9,3.2,1.0); ids.append('plan_pop_front')
    elif k==4: g=tcam(f,'t',15+180,5,9,3.2,1.0); ids.append('plan_pop_back')
    elif k==5: g=tcam(f,'t',15-10,0,4.2,4.0,1.4); ids.append('plan_pop_hand')
    elif k==6: g=cam(f,'moko',90,8,7,tz=1.0); ids.append('stone_plan_hop')
    elif k==7: g=tcam(f,'t',15+180,5,4.2,4.0,1.4); ids.append('plan_pop_hand_back')
    elif k<apex-1: g=cam(f,'moko',90,8,7,tz=1.0); ids.append('stone_plan_%d'%k)
    elif r in (1,3,5): g=cam(f,'lolo',90,8,20,tz=1.5); ids.append('jump_wide_%+d'%r)
    elif r<=6: g=cam(f,'nubi',90,6,10); ids.append('jump_%+d'%r)
    else: g=cam(f,'nubi',90,2,4.5,tz=0.5); ids.append('feet_%+d'%r)
    g['cut']=k; out.append(g)
B['frames']=out
json.dump(B,open('bk/m1.json','w')); json.dump(ids,open('bk/m1.ids','w')); print(len(out), ids)
