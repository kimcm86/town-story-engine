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
pipo=dict(k1="A tiny girl of four, high, chirpy and lisping.",k2="A girl of seven, scratchy, tough little tomboy voice.",k3="A girl of ten, clear, bold and ringing.",k4="A girl of eight, low, hoarse and serious.",
 c1="A young woman, super squeaky, peeping, very fast.",c2="A woman, brassy and booming, a brave little general.",c3="An Australian young woman, sunny and twangy, Australian accent.",c4="A woman, breathy, wobbly and nervous, then proud.",c5="A woman, nasal, honking, comic voice.",c6="A woman, gravelly raspy low voice, tough and funny."),
tori=dict(k1="A girl of six, crackly and giggly, out of breath.",k2="A girl of eleven, smooth, low and calm.",k3="A girl of eight, nasal and very chatty.",k4="A girl of five, soft babyish round voice.",
 c1="A warm Italian woman, passionate cook, Italian accent.",c2="An old baker grandmother, creaky, floury dry voice, kind.",c3="A jolly British woman, plummy, fruity voice, British accent.",c4="A young woman, tiny silvery high voice, polite.",c5="A big woman with a rich deep belly laugh voice.",c6="A husky smoky-voiced woman, busy and warm."),
nubi=dict(k1="A small boy of five, bright and breathless.",k2="A boy of nine, hoarse from shouting all day, sporty.",k3="A boy of thirteen, cracking, dark and warm.",k4="A boy of eleven, stuffy nose, goofy.",
 c1="A young man, bright tenor, sports announcer energy.",c2="A big gruff man, barking deep raspy voice, joyful.",c3="A Scottish man, rough and jolly, Scottish accent.",c4="A goofy man, wobbly, dopey, slack-jawed voice.",c5="A smooth warm man, soft baritone, sincere.",c6="An Australian man, twangy, cheerful, Australian accent."),
mellow=dict(k1="A boy of ten, deep for his age, slow and sleepy.",k2="A boy of seven, soft, humming, mumbly.",k3="A boy of thirteen, relaxed surfer, breathy.",k4="A boy of nine, nasal, dreamy.",
 c1="A huge man, velvet bass, extremely slow.",c2="An elderly wise man, thin, papery, gentle.",c3="A Jamaican man, relaxed, musical, Jamaican accent.",c4="A chubby man, warm round throaty voice, always hungry, chuckling.",c5="A calm British man, dry, posh, British accent.",c6="A laid-back Southern man, deep drawl, Southern American accent."),
moko=dict(k1="A small boy of four, loud, squeaky and wild.",k2="A boy of ten, rough, growly play voice.",k3="A boy of thirteen, voice breaking, over the top.",k4="A boy of eight, clear, bright and proud.",
 c1="A huge monster-like man, growling rumbling bass, friendly.",c2="A heroic man, big polished chest voice, dramatic.",c3="A crazy excited man, high cackling raspy tenor.",c4="A clumsy big man, thick dull hollow voice.",c5="An Irish man, lively and musical, Irish accent.",c6="A man with a nasal wise-guy New York voice, New York accent."),
tavi=dict(k1="A boy of eight, sly, whispery, giggling.",k2="A boy of twelve, smooth, cool and confident.",k3="A boy of ten, nasal, fast-talking salesman.",k4="A boy of thirteen, husky and cracked.",
 c1="A charming French man, smooth, French accent.",c2="A slick low velvety man, purring with charm.",c3="A quick British rascal, Cockney accent.",c4="A theatrical man, grand, rolling, showman tenor.",c5="A scratchy wiry man, thin, sneaky, raspy.",c6="A Spanish swordsman, warm, dashing, Spanish accent."),
wobi=dict(k1="A boy of seven, prim, precise, tiny voice.",k2="A boy of eleven, very nasal, nerdy, stuffy nose.",k3="A boy of nine, soft, breathy, thoughtful.",k4="A boy of thirteen, low, flat and dry.",
 c1="An old British professor, crisp, plummy, British accent.",c2="A hollow hooting man, round, woody, ghostly soft.",c3="A German scientist, excited, German accent.",c4="A thin reedy nervous man, high, fussy tenor.",c5="A deep wise narrator-like man, slow, resonant bass.",c6="A wheezy elderly man, whistling breath, curious."),
bomi=dict(k1="A boy of six, tiny shy voice in a big body, whispery.",k2="A boy of eleven, thick, dark, clumsy and slow.",k3="A boy of nine, stuffed trunk, very nasal.",k4="A boy of thirteen, deep, broken, bashful.",
 c1="A gigantic man, booming cavernous bass, gentle.",c2="A soft bashful man, breathy light tenor.",c3="A big Russian man, thick deep voice, Russian accent.",c4="A trumpeting nasal man, honking, comic.",c5="A warm fatherly man, round smooth baritone.",c6="A trembling old man, creaky, sweet."))
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'div',exist_ok=True)
    s=300+10*len(sys.argv[1])
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
        for k,v in M[n].items():
            s+=1; o=H+f'div/{n}_{k}.wav'
            if os.path.exists(o): continue
            who='Male voice. ' if n not in ('pipo','tori') else 'Female voice. '
            z=time.time(); torch.manual_seed(s); x,r=m.generate_voice_design(text=T[n],language='English',instruct=who+v+E); sf.write(o,x[0],r); print(n,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
