import sys,os,time,torch,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
H='/tmp/claude-0/s/391583893702/scratchpad/qtts/'
T=dict(duru="Good morning! Is it breakfast? Oh! You are playing music on me?")
src=open('cast2.py').read(); ns={}
import re
i=src.index('L='); exec(src[i:src.index(')\n',i)+2],ns); T={**ns['L'],**T}
E=" Lively, natural acting with real feeling, clear words, never robotic."
M=dict(
lolo=dict(k5="A girl of twelve with a deep, husky, almost boyish low voice, relaxed.",k6="A girl of five, very nasal, stuffy nose, honking and funny.",k7="A girl of eight, croaky, scratchy, sore-throat voice.",
 c7="An elderly tiny woman, thin, quavering, creaky, delighted.",c8="A woman with a very deep dark contralto chest voice, warm, slow.",c9="A woman with a pure hollow flute-like voice, round and echoing."),
miso=dict(k5="A girl of thirteen, deep, thick, throaty, unimpressed.",k6="A girl of four, tiny, babyish, lisping.",k7="A girl of ten, bright, hard, brassy and loud.",
 c7="An elderly clever woman, creaky, cackling, sly.",c8="A woman whispering everything, only breath, secretive.",c9="A large woman, very deep booming contralto, grand."),
somi=dict(k5="A girl of eleven, thick stuffy-nosed voice, dull and sweet.",k6="A girl of four, very high, thin and squeaky.",k7="A girl of thirteen, deep smoky teenage voice, gentle.",
 c7="A woman with a very deep, slow, dark, humming contralto.",c8="A small old woman, high, thin, shaky, cracked.",c9="A woman, sharp bright nasal comic voice, fast."),
tali=dict(k5="A girl of nine, rough, scratchy, hoarse tomboy.",k6="A girl of thirteen, breathy, sleepy, very low.",k7="A girl of eight, thin, tiny, high and polite.",
 c7="A very old wise woman, dry, creaky, slow.",c8="A giant woman, booming, hollow, very deep voice.",c9="A woman, sharp nasal New York voice, New York accent."))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=700+len(sys.argv[1])
    for n in sys.argv[1].split(','):
        for k,v in M[n].items():
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n=='duru' else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
