# New Year special (new_year): acted takes, then the chosen voice laid on them (as rp_act.py). python ny_act.py act | mix [line or friend,...]   TAKES=1,2,3  PLAIN=1: every take also straight from the chosen voice
# The crowd: each of the 15 friends says cnt "Three! Two! One!", who "Whoaaa?" and hny "Happy New Year!" alone in the own voice; ny_crowd.py cuts and lays them together.
import os,sys,time,copy,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(int(os.environ.get('THREADS','2')))
from qwen_tts import Qwen3TTSModel
S='/tmp/claude-0/s/391583893702/scratchpad/'; H=S+'qtts/'; O=S+'nyv/'; V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','voices','')
E=" Natural conversational acting with real feeling, like real friends together on a snowy night, clear English words, never robotic. Acting for this line: "
W=" Warm and friendly throughout, never annoyed, never sharp, no sighing."
VF=dict(pado='pado10',sori='sori13')
D=dict(tori="Female voice. A jolly British woman, plummy, fruity voice, British accent, kind and quick.",pado="Male voice. A young teenage boy, light and raspy, bouncy, comic, friendly, low-medium pitch.",
nubi="Male voice. A goofy young man, wobbly, dopey, slack-jawed voice, sweet and completely serious.",mellow="Male voice. A boy of six, high small voice, round soft cheeks full of food, unhurried, gently deadpan and kind.",
tavi="Male voice. A quick British rascal boy, cheeky, Cockney accent.",moko="Male voice. An excited, giggly, playful boy, high cackling raspy voice.",
lolo="Female voice. A little girl of six, bright but husky and breathy, relaxed and dreamy.",wobi="Male voice. A little old British professor, crisp, plummy, British accent, kind.",
pipo="Female voice. A girl of twelve with a deep, husky, tomboyish low voice, brave.",bomi="Male voice. A boy of thirteen, deep, broken, bashful.",
tali="Female voice. A giant woman, booming, hollow, very deep voice.",miso="Female voice. A girl of twelve, cool, low, soft and calm, friendly.",
somi="Female voice. A girl of five, soft, a little sleepy and mumbling, cosy and kind.",sori="Female voice, a girl of about eight, cheerful and a bit cheeky, warm, slightly nasal cute tone.",
duru="Male voice. A very old grandfather, deep, creaky and shaky, kind.")
RT=dict(tori="My cookie! I baked it all morning. Do you want some? It's for all of us!",nubi="Hey, wait! My ball! Come on, let's go, let's go! This is so much fun!",
mellow="Mmm, what smells so good? No hurry, friend. Let's sit down and rest.",pado="No! Was that you? Then who was it? Come back, rock! That's our drum!",
moko="One, two, three, go! Whee! Did you see that? Let's do it again!",tavi="Follow me! I know a shortcut. Oops! Maybe it was the other way.",
lolo="Look, look! I found a sparkly puddle! Can we splash in it together?",wobi="Actually, I read about this. Look up! Those stars make a big spoon!",
pipo="Wait for me! I'm small, but I'm very, very brave! Yay! I did it!",bomi="Oops! Sorry! My feet are so big. Here, let me help you. I'm strong!",
tali="Up here! I can see the whole hill! Don't worry, I will show you the way.",miso="Hmm, wait! I have a clever idea. Watch this! Ta-da! It works!",
somi="Oh, it's so fluffy and warm. Come here, you can share my blanket.",sori="Music time! Best stage ever. Did you move? No, not me.",
duru="Good morning! Is it breakfast? Oh! You are playing music on me?")
L=[('02','pado',"Huh? The clock stopped!","Pure surprise. A short high 'huh?', a tiny pause, then wide-eyed and amazed, like seeing something very strange and funny. Big stress on 'stopped'. Not upset at all."),
('03','miso',"Will New Year still come?","Soft, quiet wondering, looking up at the clock, slow and curious, hopeful. Stress on 'still', gently rising at the end."),
('4a','wobi',"Don't worry! I'll pull it!","Answers a worried friend at once, kind and cheerful, sure he can help, already on his way. 'Don't worry' is warm and quick, 'I'll pull it' is eager. In his normal pitch."),
('4b','wobi',"Oof! It's stuck!","After pulling with all his might: a short squeezed 'oof!', out of breath, then laughing at himself, amused and astonished. Stress on 'stuck'. Playful, not cross."),
('5n','bomi',"Let's try together! Ready? Push!","A shy kind boy comforts his friend. 'Let's try together' is soft and warm, 'ready?' small and rising, a breath, then 'push!' is big, brave and cheerful."),
('6n','moko',"Hmm... maybe it wants to dance!","Thinks aloud among friends: a curious rising 'hmm', a little stop, then the funny idea hits him and he giggles through it, bouncy. Big stress on 'dance'."),
('7n','somi',"Wait... look! It's frozen!","Softly stops her friends, she has just seen something. A small hushed 'wait', a breath, a brighter 'look!', then amazed wonder. Stress on 'frozen'."),
('8a','tavi',"Poor clock, you're cold!","Very tender and low, close to a friend who is shivering, comforting, slow and soft. Stress on 'cold'. In his normal pitch."),
('8b','tavi',"Hey! It's melting!","A surprised little 'hey!', a breath, then delighted wonder, the voice opens up into a big smile. Stress on 'melting'."),
('9n','somi',"It likes hugs! Let's all hug it! We can make New Year come!","Answers him, delighted. 'It likes hugs!' is a happy giggling discovery, then she calls all her friends with open arms, 'let's all hug it!', a breath, then 'we can make New Year come!' grows, sure and full of hope. Stress on 'we'."),
('10','tali',"I'll get the top!","Cheerful, eager and proud, a big kind friend calling as she stretches up high. Stress on 'top', lifting."),
('11n','mellow',"Hm? It's moving!","Calm, dry and high, but truly amazed. A small sleepy puzzled 'hm?', a breath while he feels it with his cheek, then quiet wide-eyed wonder, slow. Stress on 'moving', soft."),
('cnt','*',"Three! Two! One!","Counting down to midnight out loud with many friends, excited and happy, one clear short word at a time, a pause after each, each one more excited than the last."),
('who','*',"Whoaaa?","One long surprised 'whoa' that starts excited and high, then wobbles and falls apart into a puzzled question, funny, not scared."),
('hny','*',"Happy New Year!","The warmest, biggest, happiest moment of the year, calling it out with arms wide open to a dear friend, big smile, joyful. Clear, steady words, stress on 'new', 'year' is long and glowing.")]
# takes 3 and up (CEO: "더 자연스럽게 대화하게"): talking to a friend right beside, answering, not reciting
TALK={'02':"Half laughing in surprise, blurts it out to the friend beside him. 'Huh?' is a quick rising hiccup of a sound, a small breath, then 'the clock stopped!' tumbles out, amazed. In his normal pitch.",
'03':"Answers her friend, quietly, more to herself than to him. A small breath first, unhurried, a soft little worry that is really hope, 'still' is long, the end floats up. In her normal low pitch.",
'10':"Jumps in on her friend's words, a happy quick offer, already stretching up, a smile in the voice. Stress on 'top'. In her normal deep pitch."}
SAY={'cnt':"Three! ... Two! ... One!"}
# "Whoaaa?" alone comes out as "who" or "huh": from take 2 on a second word follows, ny_crowd.py cuts it off; the friends say "Whoa" only
WHO={2:"Whoa... hey, look!",3:"Whoaa? ... Hey, look!",4:"Woah! ... Hey, look!",5:"Whoa... oh! Look!"}
# takes 5 and up: straight from the chosen voice, the dots only steer the pace
STEER={'03':"Will New Year... still come?",'10':"I'll... get the top!",'6n':"Hmm... maybe... it wants to dance!"}
if __name__=='__main__':
    only=sys.argv[2].split(',') if len(sys.argv)>2 else None; J=[(n,u,t,a) for n,w,t,a in L for u in (sorted(D) if w=='*' else [w])]
    pick=[q for q in J if not only or q[0] in only or q[1] in only or q[0]+'_'+q[1] in only]
    KS=[int(k) for k in os.environ.get('TAKES','1,2').split(',')]; os.makedirs(O+'act',exist_ok=True); os.makedirs(O+'mix',exist_ok=True)
    if sys.argv[1]=='act':
        m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16)
        for k in KS:
            for n,w,t,a in pick:
                if k>2: a=TALK.get(n,a)
                o=O+f'act/{n}_{w}_{k}.wav'
                if os.path.exists(o): continue
                z=time.time(); torch.manual_seed(2700+k); x,r=m.generate_voice_design(text=SAY.get(n,t),language='English',instruct=D[w]+E+a+W,max_new_tokens=100); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
    else:                                                    # 1 = after the acted take, 2 = acted take then the chosen voice, 3 = straight from the chosen voice
        m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); R={}
        for k in KS:
            for n,w,t,a in pick:
                vf=V+VF.get(w,w)+'.wav'; v,_=librosa.load(vf,sr=24000); t=WHO.get(k,t) if n=='who' else STEER.get(n,t) if k>4 else SAY.get(n,t)
                if w not in R: R[w]=m.create_voice_clone_prompt(ref_audio=vf,ref_text=RT[w])[0]
                f=O+f'act/{n}_{w}_{k}.wav'; J={}
                if os.path.exists(f):
                    x,_=librosa.load(f,sr=24000); J={1:(f,t),2:((np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f'),24000),t+' '+RT[w])}
                if n.isalpha(): J.pop(1,None)
                if k==1 or os.environ.get('PLAIN') or not J: J[3]=None
                for s,j in J.items():
                    o=O+f'mix/{n}_{w}_{k}{s}.wav'
                    if os.path.exists(o): continue
                    if j: p=copy.copy(m.create_voice_clone_prompt(ref_audio=j[0],ref_text=j[1])[0]); p.ref_spk_embedding=R[w].ref_spk_embedding
                    else: p=R[w]
                    z=time.time(); torch.manual_seed(2760+k); y,r=m.generate_voice_clone(text=t,language='English',voice_clone_prompt=[p],max_new_tokens=100); sf.write(o,y[0],r); print(n,w,k,s,round(len(y[0])/r,1),'in',round(time.time()-z),flush=True)
