# film 7: every take in numbers, to choose by. python rp_sel.py <hear.txt> 'mix/*.wav' ...   (folders under scratchpad/rpv)
#  own = distance to the friend's own chosen voice, other = to the nearest of the other three (own must be the smaller one; one and the same voice: about 1.1)
#  Hz = middle pitch, spr = pitch movement in semitones (10..90 %), end = last fifth against the rest, w/s = words a second
#  tail / head = level of the last / first 15 ms against the loudest (dB): above -25 the sound is cut. clk = sharpest jump against its own neighbourhood: above 12 listen for a click
#  islands = spoken stretches, length@start
import sys,os,glob,re,warnings,numpy as np; warnings.filterwarnings('ignore'); S='/tmp/claude-0/s/391583893702/scratchpad/'; sys.path[:0]=[S+'qtts',os.path.dirname(os.path.abspath(__file__))]
os.environ.setdefault('OMP_NUM_THREADS','1'); import timbre as t,librosa,tone
from concurrent.futures import ProcessPoolExecutor
O=S+'rpv/'; V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','voices',''); VF=dict(tori='tori',pado='pado10',nubi='nubi',mellow='mellow')
def safe(f):
    try: return t.feat(f)
    except Exception: return None
def shape(f):
    y,r=librosa.load(f,sr=24000); pk=abs(y).max(); e=librosa.feature.rms(y=y,frame_length=480,hop_length=240)[0]; q=np.append(e<e.max()*10**(-32/20),False); P=[];s=None
    for i,v in enumerate(q):
        if v and s is None: s=i
        elif not v and s is not None: P.append((s,i)); s=None
    on=np.nonzero(~q[:-1])[0]; gaps=[(a,b) for a,b in P if a>on[0] and b<on[-1] and b-a>7]; I=[];a=on[0]
    for g,h in gaps: I.append('%.2f@%.2f'%((g-a)/100,a/100)); a=h
    I.append('%.2f@%.2f'%((on[-1]+1-a)/100,a/100)); lev=lambda x:20*np.log10(np.sqrt((x**2).mean())/e.max()+1e-6)
    d=abs(np.diff(y,2)); k=np.ones(481)/481; clk=(d/(np.sqrt(np.convolve(d**2,k,'same'))+.003)).max()
    return pk,(on[-1]+1-on[0])/100,lev(y[-360:]),lev(y[:360]),clk,' '.join(I)
def tn(f):
    try: return tone.tone(f)[1:]
    except Exception: return (0,)*7
if __name__=='__main__':
    H={}
    for b in open(O+sys.argv[1]).read().split('== ')[1:]: a,c=(b.split('\n',1)+[''])[:2]; H[os.path.basename(a.strip())]=' '.join(re.sub(r'-?\d+\.\d ',' ',c).split())
    new=sorted(glob.glob(S+'qtts/div/*.wav'))[::5]; F=sorted({f for a in sys.argv[2:] for f in glob.glob(O+a)})
    with ProcessPoolExecutor(2) as p: A={a[0]:a for a in p.map(safe,new+F+[V+w+'.wav' for w in VF.values()]) if a is not None and np.isfinite(a[2])}; Q=dict(zip(F,p.map(shape,F))); N=dict(zip(F,p.map(tn,F)))
    sd=np.std([A[f][1] for f in new if f in A],0)
    for f in F:
        b=os.path.basename(f); w=b.split('_')[1]; d={u:t.dist(A[f],A[V+u2+'.wav'],sd) for u,u2 in VF.items()} if f in A and w in VF else None; n=N[f]; q=Q[f]
        o=min((v,u) for u,v in d.items() if u!=w) if d else None; c=H.get(b,'?')
        print('%-13s own %s oth %s|%4.2fs %3.1fw/s %3dHz spr%5.1f end%5.1f|tail%4d head%4d clk%3d|%-30s|%s'%(b[:-4],'%.2f'%d[w] if d else '--','%.2f%s'%(o[0],o[1][0]) if d else '--',q[1],len(c.split())/q[1],n[1],n[5],n[4],q[2],q[3],q[4],q[5],c),flush=True)
