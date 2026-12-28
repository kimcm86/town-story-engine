import sys,glob,warnings,timbre as t,numpy as np
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings('ignore')
V='/home/user/town-story-engine/studio/audio/voices/'; R=dict(sori=V+'sori13.wav',pado=V+'pado10.wav',duru=V+'duru.wav')
def safe(f):
    try: return t.feat(f)
    except Exception: return None
new=sorted(glob.glob('div/*.wav'))[::5]; F=sorted(f for a in sys.argv[1:] for f in glob.glob(a))
with ProcessPoolExecutor(2) as p: A={a[0]:a for a in p.map(safe,new+F+list(R.values())) if a is not None and np.isfinite(a[2])}
sd=np.std([A[f][1] for f in new],0)
for f in F:
    if f in A: print(f[:-4],' '.join('%s %.2f'%(k,t.dist(A[f],A[v],sd)) for k,v in R.items()),'%d Hz'%A[f][5])
    else: print(f[:-4],'whisper or no pitch')
