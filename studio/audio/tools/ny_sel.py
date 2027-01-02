# New Year special: every take in numbers (columns: rp_sel.py), for all 15 friends. python ny_sel.py <hear.txt> 'mix/*.wav' ...   (folders under scratchpad/nyv; other = nearest of the other 14)
import sys,os,glob,re,numpy as np
import rp_sel as P
S=P.S; O=S+'nyv/'; VF={q[:-4].rstrip('0123456789'):q[:-4] for q in sorted(os.listdir(P.V))}
if __name__=='__main__':
    H={}
    for b in open(O+sys.argv[1]).read().split('== ')[1:]: a,c=(b.split('\n',1)+[''])[:2]; H[os.path.basename(a.strip())]=' '.join(re.sub(r'-?\d+\.\d ',' ',c).split())
    new=sorted(glob.glob(S+'qtts/div/*.wav'))[::5]; F=sorted({f for a in sys.argv[2:] for f in glob.glob(O+a)})
    with P.ProcessPoolExecutor(2) as p: A={a[0]:a for a in p.map(P.safe,new+F+[P.V+w+'.wav' for w in VF.values()]) if a is not None and np.isfinite(a[2])}; Q=dict(zip(F,p.map(P.shape,F))); N=dict(zip(F,p.map(P.tn,F)))
    sd=np.std([A[f][1] for f in new if f in A],0)
    for f in F:
        b=os.path.basename(f); w=b.split('_')[1]; d={u:P.t.dist(A[f],A[P.V+u2+'.wav'],sd) for u,u2 in VF.items()} if f in A else None; n=N[f]; q=Q[f]
        o=min((v,u) for u,v in d.items() if u!=w) if d else None; c=H.get(b,'?')
        print('%-14s own %s oth %s|%4.2fs %3.1fw/s %3dHz spr%5.1f end%5.1f tilt%5.1f|tail%4d head%4d clk%3d|%-30s|%s'%(b[:-4],'%.2f'%d[w] if d else '--','%.2f %s'%o if d else '--',q[1],len(c.split())/q[1],n[1],n[5],n[4],n[3],q[2],q[3],q[4],q[5],c),flush=True)
