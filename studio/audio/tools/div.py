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
duru=dict(k1="A very young boy of six, small, soft and mumbly, a little lisp.",k2="A boy of ten with a stuffy blocked nose, nasal, dry and funny.",k3="A boy of thirteen whose voice is breaking, cracked and husky.",k4="A chubby boy of eleven, thick, dark, full chest voice, slow.",
 c1="A very old grandfather, deep, creaky and shaky, kind.",c2="A huge gentle man, extremely deep rumbling bass, slow.",c3="A gravelly raspy middle-aged man, rough like sandpaper, warm laugh.",c4="A soft-spoken British gentleman, velvety baritone, British accent.",c5="A lazy Southern cowboy, drawling twangy tenor, Southern American accent.",c6="A goofy man with a thick hollow throaty voice, tongue-heavy, silly."),
lolo=dict(k1="A tiny girl of four, thin, high and babyish, soft.",k2="A girl of nine, airy whispery voice, almost all breath.",k3="A girl of eleven, dark velvety low voice, calm.",k4="A girl of seven, bright, ringing and clear like a bell.",
 c1="A young woman, squeaky and bubbly, giggling, bouncy.",c2="A woman with a dreamy smoky low voice, slow and mysterious.",c3="A young Irish woman, light singing lilt, Irish accent.",c4="A woman with a pinched nasal comic voice, quirky.",c5="A young woman with a delicate trembling glassy voice, wonderstruck.",c6="A woman with a crackly raspy voice, playful and mischievous."),
tali=dict(k1="A girl of twelve, sporty, husky and direct.",k2="A girl of thirteen, clear, smooth and elegant.",k3="A girl of ten, deep for a girl, round and warm.",k4="A girl of eleven, nasal, chatty and quick.",
 c1="A motherly woman, rich warm alto, full chest voice.",c2="A refined British lady, crisp and bright, British accent.",c3="A tall cool woman, very low husky contralto, relaxed.",c4="A Southern woman, honeyed drawl, Southern American accent.",c5="A cheerful woman, bright brassy theatre voice, big and projecting.",c6="A gentle woman, feather-light breathy soprano."),
somi=dict(k1="A small girl of five, round, sleepy, mumbly.",k2="A girl of nine, plain, warm, slightly hoarse as if with a cold.",k3="A girl of seven, very soft, shy and breathy.",k4="A girl of twelve, low, mellow and steady.",
 c1="A cosy grandmother, elderly, soft and quavering.",c2="A plump jolly woman, big round belly voice, chuckling.",c3="A Scottish woman, warm and earthy, Scottish accent.",c4="A woman with a wobbly bleating vibrato, comic and sweet.",c5="A young woman, hushed, silky, lullaby voice, low.",c6="A young woman, bright, sugary, high and cheerful."),
miso=dict(k1="A girl of six, sharp, clear and bossy.",k2="A girl of twelve, cool, low, dry and sarcastic.",k3="A girl of nine, nasal and brainy.",k4="A girl of eight, soft, raspy and shy.",
 c1="A sleek woman, purring, low, velvety and sly.",c2="A posh British woman, clipped, haughty, British accent.",c3="A French woman, elegant and airy, French accent.",c4="A young woman, tiny high squeaky voice, very fast.",c5="A woman with a dry gravelly husky voice, amused.",c6="A dramatic woman, theatrical, operatic, swooping."))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=100
    for n in M:
        for k,v in M[n].items():
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n=='duru' else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
