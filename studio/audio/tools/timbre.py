# how different two voices are, from the sound itself: resonance (mel envelope), pitch, breath/roughness
import glob,sys,itertools,numpy as np,librosa
from concurrent.futures import ProcessPoolExecutor
def feat(f):
    y,r=librosa.load(f,sr=16000); f0,v,p=librosa.pyin(y,fmin=65,fmax=800,sr=r,frame_length=1024,hop_length=256)
    e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; n=min(len(f0),len(e)); ok=(e[:n]>e.max()*.12)&v[:n]
    M=librosa.feature.mfcc(y=y,sr=r,n_mfcc=20,n_fft=1024,hop_length=256)[1:,:n][:,ok]
    h,q=librosa.effects.hpss(y); fl=librosa.feature.spectral_flatness(y=y,n_fft=1024,hop_length=256)[0][:n][ok]
    return f,M.mean(1),12*np.log2(np.median(f0[:n][ok])/200),np.log10(np.median(fl)+1e-9),p[:n][ok].mean(),np.median(f0[:n][ok])
def load(fs):
    with ProcessPoolExecutor(3) as p: return {a[0]:a for a in p.map(feat,fs)}
def dist(a,b,sd): return float(np.sqrt((((a[1]-b[1])/sd)**2).mean()+((a[2]-b[2])/5)**2*.5+((a[3]-b[3])/.5)**2*.25))
if __name__=='__main__':
    new=sorted(glob.glob('div/*.wav')); names=sorted({f[4:].split('_')[0] for f in new})
    old=dict(duru=['out/duru14','out/duru11','out/duru13','cast/duru7','cast/duru8','cast/duru9'],**{n:[f'cast/{n}{i}' for i in range(1,7)] for n in names if n!='duru'})
    same=['f4/02_sori_1','f4/02_sori_2','f4/05a_sori_1','f4/17_sori_1','f4/18a_sori_1','f4/17_sori_2']
    A=load(new+[f+'.wav' for l in old.values() for f in l]+[f+'.wav' for f in same]); sd=np.std([A[f][1] for f in new],0)
    d=lambda a,b:dist(A[a],A[b],sd); st=lambda l:'mean %.2f  closest %.2f'%(np.mean(l),min(l))
    print('one and the same voice:',st([d(a+'.wav',b+'.wav') for a,b in itertools.combinations(same,2)]))
    for n in names:
        print(n,'OLD',st([d(a+'.wav',b+'.wav') for a,b in itertools.combinations(old[n],2)]))
        K=[f for f in new if f.startswith(f'div/{n}_k')]; C=[f for f in new if f.startswith(f'div/{n}_c')]; R=[]
        for a in itertools.combinations(K,3):
            for b in itertools.combinations(C,3): l=[d(*p) for p in itertools.combinations(a+b,2)]; R.append((min(l)+.5*np.mean(l),st(l),[f[4:-4].split('_')[1] for f in a+b]))
        for q in sorted(R,key=lambda x:-x[0])[:2]: print('   NEW',q[1],q[2])
        print('   Hz',{f[4:-4].split('_')[1]:int(A[f][5]) for f in K+C})
