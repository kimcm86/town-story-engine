# film 7, line 14, the narrator: Kokoro af_heart, spoken, several readings of the same words. python3 rp_narrator.py <folder>
import os,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','audio_tools'))
import lips
k=lips.model()
for i,t in enumerate(["Sail home, little boats!","Sail home... little boats!","Sail home, little boats.","Sail HOME, little boats!","Sail home! Little boats!"]):
    for s in (.9,1.0): sf.write(os.path.join(sys.argv[1],'14_narrator_%d%d.wav'%(i+1,10*s%10)),np.asarray(k.create(t,voice='af_heart',speed=s,lang='en-us')[0],float),24000)
