import sys,os,time,torch,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
H='/tmp/claude-0/s/391583893702/scratchpad/qtts/'
T=dict(duru="Good morning! Is it breakfast? Oh! You are playing music on me?")
src=open('cast2.py').read(); ns={}
import re
i=src.index('L='); exec(src[i:src.index(')\n',i)+2],ns); T={**ns['L'],**T}
E=" Lively, natural acting with real feeling, clear words, never robotic."
A=" High, light, childish pitch from the first word to the last. Grumpy-cute and bored: blunt, matter-of-fact, unimpressed, flat melody, never excited."
M=dict(
mellow=dict(r1="Voice of a little child, a small boy of four, very high and squeaky small."+A,r2="Voice of a little child, a boy of six, high nasal pinched voice."+A,r3="Voice of a little child, a boy of five, high raspy croaky voice."+A,
 s1="Voice of a little child, a boy of seven, high clear ringing voice."+A,s2="Voice of a little child, a boy of five, high round chubby-cheeked voice."+A,s3="Voice of a little child, a boy of six, high breathy lisping voice."+A))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=2100+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            if k[0]!=sys.argv[2]: s+=1; continue
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who=''
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
