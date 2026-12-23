import sys,os,json,math,pickle
W=sys.argv[1].rstrip('/')+'/'
sys.path[:0]=[W+'bounce/core',W+'bounce/moves',W+'bounce/camera',W+'bounce/tools']
import plan_story, shots
d=W+'bounce/clips/mellow_race2'
FPS,SEGS,frames_of,build=plan_story.load(d)
plan=json.load(open(d+'/plan.json'))
ALL={}
for i in range(len(SEGS)):
    os.environ['SEG']=str(i); B=build(i).bake(FPS); ALL[i]=B
pickle.dump(ALL,open('all.pkl','wb'))
things={'mk%d'%k:p for k,p in enumerate([(-12.9,24.0),(-12.9,40.0),(-12.9,52.0),(12.9,20.0),(12.9,32.0),(12.9,48.0)])}
things.update({'sf0':(-13.0,0.0),'sf1':(-13.8,-5.0),'sf2':(20.8,-2.0),'sf3':(18.6,-7.6),'rpW':(-12,64),'rpE':(12,64),'rpW2':(-13.6,64),'rpE2':(13.6,64),'potW':(-13.2,68),'potE':(13.2,68),'potW2':(-14.3,68),'potE2':(14.3,68)})
for i,B in ALL.items():
    names=[s['name'] for s in plan['beats'][i]['shots']]
    fr=B['frames']; cuts=sorted(set(f['cut'] for f in fr))
    print('b%02d'%i,len(fr),'cuts',[(c,sum(1 for f in fr if f['cut']==c)) for c in cuts],names,
          'fx',[(e['kind'],round(e['t'],2),[round(v,1) for v in e.get('pos',[])][:3],e.get('n')) for e in B.get('effects',[])][:8])
    for nm,(tx,ty) in things.items():
        best=(9,None)
        for w in B['actors']:
            for f in fr:
                a=f['actors'][w]
                if a.get('vis',True) is False: continue
                dd=math.hypot(a['loc'][0]-tx,a['loc'][1]-ty)
                if dd<best[0]: best=(dd,w)
        cd=min(math.hypot(f['cam']['pos'][0]-tx,f['cam']['pos'][1]-ty) for f in fr)
        if best[0]<1.6 or cd<1.2: print('    ',nm,'actor',round(best[0],2),best[1],'cam',round(cd,2))
