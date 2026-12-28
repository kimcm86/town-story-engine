import sys,glob,itertools,warnings,numpy as np,timbre as t
warnings.filterwarnings('ignore'); names=sys.argv[1].split(','); skip=set(sys.argv[2:])
from concurrent.futures import ProcessPoolExecutor
def safe(f):
    try: return t.feat(f)
    except Exception: return None
F=[f for n in names for f in sorted(glob.glob(f'div/{n}_*.wav')) if f[4:-4] not in skip]
with ProcessPoolExecutor(3) as p: A={a[0]:a for a in p.map(safe,F) if a is not None and np.isfinite(a[2])}
sd=np.std([a[1] for a in A.values()],0)
for n in names:
    M=[f for f in A if f.startswith(f'div/{n}_')]; K=[f for f in M if '_k' in f]; C=[f for f in M if '_c' in f]; R=[]
    G={(a,b):t.dist(A[a],A[b],sd) for a in M for b in M}
    for a in itertools.combinations(K,3):
        for b in itertools.combinations(C,3): l=[G[p] for p in itertools.combinations(a+b,2)]; R.append((min(l)+.5*np.mean(l),min(l),np.mean(l),[f[4:-4].split('_')[1] for f in a+b]))
    for r in sorted(R,key=lambda x:-x[0])[:2]: print(n,'closest %.2f mean %.2f'%r[1:3],r[3])
    print('   Hz',{f[4:-4].split('_')[1]:int(A[f][5]) for f in M})
