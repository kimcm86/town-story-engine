import sys,os,json,math
W='/tmp/claude-0/s/391583893702/scratchpad/fix_wt/'
sys.path[:0]=[W+'bounce/core',W+'bounce/moves',W+'bounce/camera',W+'bounce/tools']
import plan_story, shots
d=W+'bounce/clips/mellow_race2'
FPS,SEGS,frames_of,build=plan_story.load(d)
plan=json.load(open(d+'/plan.json'))
idx=[i for i,b in enumerate(plan['beats']) if any(x.get('do')=='swing' for x in b.get('do',[]))]
print('swing beats',idx,[SEGS[i][:4] for i in idx])
i=idx[0]; os.environ['SEG']=str(i)
S=build(i); B=S.bake(FPS)
print(list(B.keys()), len(B['frames']), [ (p.get('prop'),p.get('name')) for p in B['props']])
fr=B['frames']; n=len(fr)
pick=[int(n*u) for u in (0.3,0.4,0.5,0.6,0.7,0.8)]
out=[]; ids=[]; src=[]
for k in pick:
    f=fr[k]; out.append(f); ids.append('sw_real_%d'%k); src.append(k)
    a=f['actors']['moko']; x,y,z=a['loc']
    for nm,az,el,dd in (('front',math.degrees(a['yaw'])+90+0,4,11),('side',math.degrees(a['yaw'])+90+80,4,11)):
        if k not in (pick[1],pick[4]): continue
        g=json.loads(json.dumps(f)); u=shots._u(az,el); c=(x,y,z+2.6)
        g['cam']=dict(pos=[c[q]+u[q]*dd for q in range(3)],target=list(c),roll=0,fov=30,sx=0,sy=0); g['cut']=1000+len(out)
        out.append(g); ids.append('sw_%s_%d'%(nm,k)); src.append(k)
        print(k,'moko loc',[round(v,2) for v in a['loc']],'yaw',round(math.degrees(a['yaw'])), 't',f.get('t'))
B['frames']=out
for p in B['props']:
    if p.get('path'):
        pa=p['path']; p['path']=[[j/FPS]+list(pa[min(k,len(pa)-1)][1:]) for j,k in enumerate(src)]
B['effects']=[]
json.dump(B,open('bk/k4.json','w')); json.dump(ids,open('bk/k4.ids','w')); print(len(out))
