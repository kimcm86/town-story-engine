# one conversation: take, loudness by feeling (dB), pause before the line in seconds (negative = talks over the friend)
import numpy as np,librosa,soundfile as sf
T=[('02_sori_1',-18,.2),('03_pado_3',-19,.15),('05a_sori_2',-22,.9),('05b_pado_2',-19,.12),('06_pado_2',-17,.35),('08a_pado_3',-24,1.0),('08b_sori_1',-19,.06),('09_sori_3',-27,.7),('10_pado_2',-24,1.0),('12_pado_3',-17,.9),('13a_sori_1',-16,.35),('13b_pado_2',-17,-.18),('17_sori_2',-18,1.1),('18a_sori_2',-23,.55)]
R=24000; out=np.zeros(R*60); t=0
for n,db,gap in T:
    y,_=librosa.load(f'mix/{n}.wav',sr=R); y,_=librosa.effects.trim(y,top_db=38,frame_length=1024,hop_length=256)
    e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; q=e[e>e.max()*.1]
    y=y*10**(db/20)/np.sqrt((q**2).mean()); f=int(.012*R); y[:f]*=np.linspace(0,1,f); y[-3*f:]*=np.linspace(1,0,3*f)
    t+=gap; a=int(t*R); out[a:a+len(y)]+=y; print(n,'%.2f-%.2f'%(t,t+len(y)/R),'peak %.2f'%abs(y).max()); t+=len(y)/R
out=out[:int((t+.4)*R)]; sf.write('talk.wav',out*min(1,.9/abs(out).max()),R)
