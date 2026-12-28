import sys,os,time,torch,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
H='/tmp/claude-0/s/391583893702/scratchpad/qtts/'
T=dict(duru="Good morning! Is it breakfast? Oh! You are playing music on me?")
src=open('cast2.py').read(); ns={}
import re
i=src.index('L='); exec(src[i:src.index(')\n',i)+2],ns); T={**ns['L'],**T}
E=" Lively, natural acting with real feeling, clear words, never robotic."
A=" Deadpan and bored: flat, blunt, unbothered delivery, almost no melody, short dry pauses, a tiny sigh, unintentionally adorable and funny."
M=dict(
mellow=dict(n1="A boy of six, high small voice, round soft cheeks full of food."+A,n2="A boy of eight, high, clear and thin voice."+A,n3="A boy of seven, high, stuffy-nosed nasal voice."+A,n4="A boy of nine, high, slightly raspy voice."+A,n5="A boy of five, high, breathy, sleepy voice."+A,
 m1="A man with a high, light, nasal cartoon tenor."+A,m2="A man with a high, soft, squishy round cartoon voice, chubby."+A,m3="A man with a high, croaky, dry cartoon voice."+A,m4="A man with a high, hollow, dopey cartoon voice."+A,m5="A young man with a high, smooth, gentle, airy cartoon voice."+A))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=1500+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            if k[0]!=sys.argv[2]: s+=1; continue
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n not in ('pipo','tori') else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
