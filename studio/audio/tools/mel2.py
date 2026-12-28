import sys,os,time,torch,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
H='/tmp/claude-0/s/391583893702/scratchpad/qtts/'
T=dict(duru="Good morning! Is it breakfast? Oh! You are playing music on me?")
src=open('cast2.py').read(); ns={}
import re
i=src.index('L='); exec(src[i:src.index(')\n',i)+2],ns); T={**ns['L'],**T}
E=" Lively, natural acting with real feeling, clear words, never robotic."
A=" Speaks in a high pitch the whole time, but bored, blunt and matter-of-fact, unimpressed little grown-up, flat melody, short dry pauses. Adorable and funny because so serious."
M=dict(
mellow=dict(h1="A tiny boy of four, high-pitched small voice."+A,h2="A boy of five, high-pitched, nasal stuffy voice."+A,h3="A boy of six, high-pitched, slightly croaky voice."+A,h4="A boy of five, high-pitched, soft breathy voice."+A,h5="A boy of seven, high-pitched, clear bright voice."+A,h6="A chubby boy of six, high-pitched, round, mouth full of food."+A,
 q1="A tiny cartoon creature, male, high-pitched squeaky small voice."+A,q2="A small cartoon animal boy, high-pitched, pinched nasal voice."+A,q3="A small cartoon animal boy, high-pitched, dry raspy voice."+A,q4="A small cartoon animal boy, high-pitched, hollow round voice."+A,q5="A small cartoon animal boy, high-pitched, squishy lisping voice."+A,q6="A small cartoon animal boy, high-pitched, whiny drawling voice, sighing."+A))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=1800+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            if k[0]!=sys.argv[2]: s+=1; continue
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n not in ('pipo','tori') else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
