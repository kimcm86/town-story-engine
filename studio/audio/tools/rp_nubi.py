# film 7, line 6: more readings straight from Nubi's chosen voice (3), and from our own good take of line 15 joined to it (4). python rp_nubi.py <seeds...>
import sys,copy,torch,numpy as np,librosa,soundfile as sf
sys.argv,K=sys.argv[:1],[int(k) for k in sys.argv[1:]]
import rp_act as A
from qwen_tts import Qwen3TTSModel
m=Qwen3TTSModel.from_pretrained(A.H+'base',device_map='cpu',dtype=torch.bfloat16); f=A.V+'nubi.wav'; v,_=librosa.load(f,sr=24000); g,_=librosa.load(A.O+'mix/15_nubi_32.wav',sr=24000)
P=m.create_voice_clone_prompt(ref_audio=f,ref_text=A.RT['nubi'])[0]
Q=m.create_voice_clone_prompt(ref_audio=(np.concatenate([v,np.zeros(6000,'f'),g*abs(v).max()/abs(g).max()]).astype('f'),24000),ref_text=A.RT['nubi']+" Wait... who has the food?")[0]; Q=copy.copy(Q); Q.ref_spk_embedding=P.ref_spk_embedding
for k in K:
    for s,p in ((3,P),(4,Q)):
        torch.manual_seed(1960+k); y,r=m.generate_voice_clone(text="Um... I saved the blanket!",language='English',voice_clone_prompt=[p],max_new_tokens=75); sf.write(A.O+f'mix/06_nubi_{k}{s}.wav',y[0],r)
