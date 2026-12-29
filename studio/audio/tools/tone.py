# numbers that may tell a cross voice from a warm one. python tone.py <wavs>
import sys,os,warnings,numpy as np,librosa; warnings.filterwarnings('ignore')
from concurrent.futures import ProcessPoolExecutor
def tone(f):
    y,r=librosa.load(f,sr=24000); y,_=librosa.effects.trim(y,top_db=35,frame_length=1024,hop_length=256); y=y/abs(y).max()
    e=librosa.feature.rms(y=y,frame_length=480,hop_length=120)[0]; d=20*np.log10(e/e.max()+1e-6)
    on=np.diff(d)[None]; rise=np.max([d[i+4]-d[i] for i in range(len(d)-4) if d[i+4]>-12] or [0])                    # dB in 20 ms into a loud part
    P=abs(librosa.stft(y,n_fft=1024,hop_length=256))**2; fr=librosa.fft_frequencies(sr=r,n_fft=1024); lo=e>e.max()*.2
    q=P[:,P.sum(0)>P.sum(0).max()*.03].sum(1); tilt=10*np.log10(q[(fr>1500)&(fr<5000)].sum()/q[(fr>80)&(fr<1500)].sum())      # pressed voice: more edge
    f0,_,_=librosa.pyin(y,fmin=65,fmax=700,sr=r,frame_length=1024,hop_length=256); ok=~np.isnan(f0); s=12*np.log2(f0[ok]/np.median(f0[ok])) if ok.sum()>5 else np.zeros(6)
    k=max(3,len(s)//5); end=np.median(s[-k:])-np.median(s[:-k] if len(s)>k else s); jit=np.median(abs(np.diff(s))); 
    return f,len(y)/r,np.median(f0[ok]) if ok.any() else 0,rise,tilt,end,np.percentile(s,90)-np.percentile(s,10),100*(d>-8).mean()
if __name__=='__main__':
    print('%-22s len  Hz  rise tilt  end spread loud%%'%'')
    with ProcessPoolExecutor(2) as p:
        for a in p.map(tone,sys.argv[1:]): print('%-22s %.2f %3.0f %5.1f %5.1f %5.1f %5.1f %4.0f'%(os.path.basename(a[0])[:-4],*a[1:]),flush=True)
