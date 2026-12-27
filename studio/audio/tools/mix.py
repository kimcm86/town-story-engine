# acted performance + the CEO's chosen voice
import os,time,copy,torch,soundfile as sf,torch.nn.functional as F
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
from act import L,H
V='/home/user/town-story-engine/studio/audio/voices/'
m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'mix',exist_ok=True)
E=lambda f,t=None:m.create_voice_clone_prompt(ref_audio=f,ref_text=t,x_vector_only_mode=t is None)[0]
R=dict(sori=E(V+'sori13.wav'),pado=E(V+'pado10.wav'))
sim=lambda f,w:F.cosine_similarity(E(f).ref_spk_embedding.float().flatten(),R[w].ref_spk_embedding.float().flatten(),dim=0).item()
for n,w,t,a in L:
    for k in (1,2,3):
        f=H+f'act/{n}_{w}_{k}.wav'; tt=t.replace('Pado','Pahdoh')
        o=H+f'mix/{n}_{w}_{k}.wav'
        if not os.path.exists(o):
            p=copy.copy(E(f,tt)); p.ref_spk_embedding=R[w].ref_spk_embedding; torch.manual_seed(40+k)
            x,r=m.generate_voice_clone(text=tt,language='English',voice_clone_prompt=[p],max_new_tokens=120); sf.write(o,x[0],r)
        c=H+f'f4/{n}_{w}_{min(k,2)}.wav'
        print(n,w,k,'acted %.3f  mixed %.3f  plain-clone %.3f'%(sim(f,w),sim(o,w),sim(c,w)),flush=True)
