import os, sys, json, math
R='/tmp/claude-0/s/391583893702/scratchpad/hills_wt'; C='/tmp/claude-0/s/391583893702/scratchpad/hl/clip_hold'
sys.path[:0]=[R+'/bounce/tools',R+'/bounce/core',R+'/bounce/camera',R+'/bounce']
os.chdir(R)
import plan_story, anim, shots
FPS, segs, frames_of, build = plan_story.load(C)
d=build(0).bake(FPS); out='/tmp/claude-0/s/391583893702/scratchpad/hl/bk/hold.json'; anim.save(d,out)
d=json.load(open(out)); print(len(d['frames']), d.get('held'), d['set'])
f=d['frames'][min(20,len(d['frames'])-1)]
a=f['actors']['nubi']; x,y,z=a['loc']; print('nubi at',a['loc'],math.degrees(a['yaw']), a['joints'].get('Right Arm'))
tiles=[('Hf_front',0,4,9.0),('Hs_side',-82,4,9.0),('Hq_34',-40,8,8.0)]
fr=[]
for i,(id,az,el,hh) in enumerate(tiles):
    g=json.loads(json.dumps(f)); u=shots._u(az+math.degrees(a['yaw']),el); c=(x,y,z+2.9); dd=hh/(2*math.tan(math.radians(20)))
    g['cam']=dict(pos=[c[q]+u[q]*dd for q in range(3)],target=list(c),roll=0,fov=40,sx=0,sy=0); g['cut']=i; g['t']=f['t']+i/FPS
    fr.append(g)
# the held item is attached by time: keep every tile at the same time
d['frames']=fr; d['captions']=[]; d['effects']=[]
json.dump(d,open(out,'w')); json.dump([t[0] for t in tiles],open('/tmp/claude-0/s/391583893702/scratchpad/hl/bk/hold.ids','w'))
