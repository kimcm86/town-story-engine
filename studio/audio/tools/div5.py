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
wobi=dict(k5="A boy of ten, raspy, hoarse, excited.",k6="A boy of twelve, deep, thick, full chest voice, proud.",c7="A man, pure airy high whispery tenor, dreamy stargazer.",c8="A gravelly growling old man, rough like sandpaper."),
bomi=dict(k5="A boy of eight, high, clear and bright, sweet.",k6="A boy of ten, raspy, hoarse, gravelly.",c7="A man with a rough sandpaper growl, embarrassed and kind.",c8="A goofy hollow dopey man, wobbly throaty voice."))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=1200+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n not in ('pipo','tori') else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
