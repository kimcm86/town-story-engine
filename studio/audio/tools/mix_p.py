# acting first, then the chosen voice as the last thing the program hears before it speaks
import os,sys,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
from act import L,H
V='/home/user/town-story-engine/studio/audio/voices/pado10.wav'; VT="No! Was that you? Then who was it? Come back, rock! That's our drum!"
m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'mixp',exist_ok=True)
v,_=librosa.load(V,sr=24000); pick={'03':(1,3),'05b':(1,2),'06':(2,),'08a':(2,3),'10':(1,3),'12':(1,3),'13b':(1,3)}
only=m.create_voice_clone_prompt(ref_audio=V,ref_text=VT)[0]
for n,w,t,a in L:
    if w!='pado': continue
    for k in pick[n]:
        x,_=librosa.load(H+f'act/{n}_{w}_{k}.wav',sr=24000); j=np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f')
        p=m.create_voice_clone_prompt(ref_audio=(j,24000),ref_text=t+' '+VT)[0]; p.ref_spk_embedding=only.ref_spk_embedding
        for s in (1,2):
            torch.manual_seed(60+s); y,r=m.generate_voice_clone(text=t,language='English',voice_clone_prompt=[p],max_new_tokens=100); sf.write(H+f'mixp/{n}_{w}_{k}{s}.wav',y[0],r)
        print(n,k,flush=True)
