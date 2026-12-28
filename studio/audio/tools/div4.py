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
pipo=dict(k5="A girl of twelve with a deep, husky, tomboyish low voice, brave.",k6="A girl of six, very nasal, stuffy nose, honking and funny.",k7="A girl of nine, breathy, only a hush of a voice, shy but brave.",
 c7="An elderly tiny woman, thin, quavering, creaky, spirited.",c8="A woman with a very deep, dark, booming heroic chest voice.",c9="A woman with a round hollow hooting voice, echoing, silly."),
tori=dict(k5="A girl of thirteen, deep, thick, smoky teenage voice, friendly.",k6="A girl of seven, hoarse, scratchy, sore throat, eager.",k7="A girl of nine, bright, hard, brassy and loud.",
 c7="A very old tiny woman, high, thin, shaky.",c8="A woman with a sharp nasal New York voice, New York accent, fast.",c9="A woman, very deep slow dark contralto, humming."),
mellow=dict(k5="A boy of six, high, tiny, clear and sleepy.",k6="A boy of twelve, raspy, hoarse, gravelly, slow.",k7="A boy of ten, very stuffy blocked nose, dull and sweet.",
 c7="A man with a high soft airy tenor, gentle, dreamy.",c8="A man with a rough sandpaper growl, warm, slow.",c9="A goofy man, hollow, dopey, wobbly throaty voice."))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=900+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n not in ('pipo','tori') else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
