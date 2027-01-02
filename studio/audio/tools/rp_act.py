# film 7 (rainy_picnic): acted takes, then the chosen voice laid on them (as sf_act.py). python rp_act.py act | mix [line or friend,...]   TAKES=1,2,3  PLAIN=1: every take also straight from the chosen voice
import os,sys,time,copy,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(int(os.environ.get('THREADS','2')))
from qwen_tts import Qwen3TTSModel
S='/tmp/claude-0/s/391583893702/scratchpad/'; H=S+'qtts/'; O=S+'rpv/'; V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','voices','')
E=" Natural conversational acting with real feeling, like real friends talking and playing, clear English words, never robotic. Acting for this line: "
W=" Warm and friendly throughout, never annoyed, never sharp, no sighing."
D=dict(tori="Female voice. A jolly British woman, plummy, fruity voice, British accent, kind and quick.",pado="Male voice. A young teenage boy, light and raspy, bouncy, comic, friendly, low-medium pitch.",
nubi="Male voice. A goofy young man, wobbly, dopey, slack-jawed voice, sweet and completely serious.",mellow="Male voice. A boy of six, high small voice, round soft cheeks full of food, unhurried, gently deadpan and kind.")
VF=dict(pado='pado10')
RT=dict(tori="My cookie! I baked it all morning. Do you want some? It's for all of us!",nubi="Hey, wait! My ball! Come on, let's go, let's go! This is so much fun!",
mellow="Mmm, what smells so good? No hurry, friend. Let's sit down and rest.",pado="No! Was that you? Then who was it? Come back, rock! That's our drum!")
L=[('01','tori',"Picnic time!","Bright and quick, proud of her plan, presenting it to her friends with open arms and a big smile. Stress on 'picnic', a happy lift."),
('02','mellow',"My nose is wet.","He simply tells us, mildly surprised and content, slow and kind, a small smile. Even, soft end."),
('03','tori',"Rain! Under the roof!","Surprised and quick, half laughing, like the start of a game. 'Rain!' jumps up high, a tiny stop, then a merry 'under the roof', stress on 'roof'."),
('04','pado',"Hooray! Rain!","Pure joy, a raspy happy shout with his face up to the sky. 'Rain' is longer and even happier than 'hooray'."),
('05','tori',"Where's the basket?","A little out of breath from running, curious and kind, no blame at all. Light, rising at the end."),
('06','nubi',"Um... I saved the blanket!","Starts small and unsure, a slow 'um', a little pause, then 'I saved the blanket!' bursts out very, very proud. Big stress on 'blanket'."),
('07','tori',"No picnic today...","Small, soft and slow, a little sad, looking out at the rain. Quiet, gently falling, fading at the end, no crying."),
('08','mellow',"Tori. That strawberry has a boat.","Calmly tells a friend, slow and matter-of-fact, as if it were the most normal thing. A pause after her name. Gentle stress on 'boat'."),
('09','tori',"Who sent it?","Amazed, close to a whisper, wide-eyed wonder, breathy, slow. Stress on 'who', curious rise at the end."),
('10','pado',"Me! The basket's too heavy. The rain helps!","Calling happily to friends far away, laughing. 'Me!' is a proud, joyful call, a pause, then he chuckles through 'the basket's too heavy', a pause, then delighted with his helper: big stress on 'rain'."),
('11','tori',"Pado, can I send one?","A new idea lights her up. Calls his name softly, a small pause, then eager and hopeful, every word brighter than the last. Stress on 'I', rising to the end."),
('12','tori',"Coming, Mellow?","A warm happy invitation called over to a friend. Sing out 'coming', voice rises on the name."),
('13','mellow',"I'll wait here.","Comfortable and cosy, kind, in no hurry, smiling. Relaxed and soft on 'here'."),
('15','nubi',"Wait... who has the food?","Slow thinking: a long low 'wait', a big pause while he thinks, then a wide-eyed curious discovery. Stress on 'who', rising."),
('16t','tori',"Mellow!","One surprised, laughing, joyful call to a dear friend, as if finding out a lovely surprise."),
('16n','nubi',"Mellow!","One surprised, laughing, joyful call to a dear friend, goofy and happy."),
('16p','pado',"Mellow!","One surprised, laughing, joyful call to a dear friend, raspy and happy."),
('17','mellow',"The picnic is ready.","Calm and very kind, quietly pleased to give his friends a present. A small smile on 'ready'."),
('18','tori',"You saved some for us!","Deeply touched, from the heart, softer than usual, a little breath of wonder first, then warm and tender. Stress on 'us'."),
('19','mellow',"I only ate one.","Honest and a little shy, soft and small, almost a secret, sweet. A tiny wait before 'one'."),
('20','tori',"I hope it rains next time!","Overflowing with happiness, hugging the thought, laughing a little. Big warm stress on 'rains', a small breath, then a bright 'next time'.")]
say=lambda t:t.replace('Pado','Pahdoh')
# second round (takes 3 and up): slower, calmer and nearer to the friend's own voice; the dots only steer the pace, the words stay
SLOW={'01':"Warm and proud, a hostess showing her lovely plan, low comfortable pitch, happy lift on 'picnic'.",'02':"Very slow and unhurried, mildly surprised, content, every word has room. 'Wet' is soft and a little amused.",
'06':"High-pitched, wobbly and goofy. A slow unsure 'um', a pause, then bursting with pride, laughing with joy, big swoop up on 'blanket'.",'07':"Very slow, small and soft, a little sad, every word has room, looking out at the rain. Gently falling and fading. No crying.",'20':"Overflowing with happiness, hugging herself. 'I hope it rains' swells up with a big warm stress on 'rains', then she takes a little breath, then a bright laughing 'next time'.",'09':"Hushed, breathy wonder, slow, in her normal low pitch. Long 'who', curious rise at the end.",
'11':"Calls his name warmly, waits a moment, then a shy new idea grows into happy eagerness, every word brighter. In her normal pitch, unhurried. Stress on 'I'.",
'13':"Very slow and cosy, like sinking into a cushion, every word long and soft, a contented smile, relaxed end on 'here'.",
'15':"A long dopey 'wait', a big pause while he thinks slowly, then wide-eyed curious wonder, wobbly. Stress on 'who', rising at the end.",
'17':"Slow, soft and very kind, like giving a present. Every word has room, a warm little smile and lift on 'ready'."}
STEER={'06':"Um... I saved the blanket!",'11':"Pado... can I send one?",'13':"I'll... wait... here.",'07':"No picnic... today...",'09':"Who... sent it?",'20':"I hope it rains... next time!"}
if __name__=='__main__':
    only=sys.argv[2].split(',') if len(sys.argv)>2 else None; pick=[q for q in L if not only or q[0] in only or q[1] in only]
    KS=[int(k) for k in os.environ.get('TAKES','1,2').split(',')]; os.makedirs(O+'act',exist_ok=True); os.makedirs(O+'mix',exist_ok=True)
    if sys.argv[1]=='act':
        m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16)
        for k in KS:
            for n,w,t,a in pick:
                if k>2: a,t=SLOW.get(n,a),STEER.get(n,t)
                o=O+f'act/{n}_{w}_{k}.wav'
                if os.path.exists(o): continue
                z=time.time(); torch.manual_seed(1900+k); x,r=m.generate_voice_design(text=say(t),language='English',instruct=D[w]+E+a+W,max_new_tokens=75); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
    else:                                                    # 1 = after the acted take, 2 = acted take then the chosen voice, 3 = straight from the chosen voice
        m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); R={}
        for k in KS:
            for n,w,t,a in pick:
                if k>2: t=STEER.get(n,t)
                vf=V+VF.get(w,w)+'.wav'; v,_=librosa.load(vf,sr=24000)
                if w not in R: R[w]=m.create_voice_clone_prompt(ref_audio=vf,ref_text=say(RT[w]))[0]
                f=O+f'act/{n}_{w}_{k}.wav'; J={}
                if os.path.exists(f):
                    x,_=librosa.load(f,sr=24000); J={1:(f,say(t)),2:((np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f'),24000),say(t)+' '+RT[w])}
                if k==1 or os.environ.get('PLAIN'): J[3]=None
                for s,j in J.items():
                    o=O+f'mix/{n}_{w}_{k}{s}.wav'
                    if os.path.exists(o): continue
                    if j: p=copy.copy(m.create_voice_clone_prompt(ref_audio=j[0],ref_text=j[1])[0]); p.ref_spk_embedding=R[w].ref_spk_embedding
                    else: p=R[w]
                    z=time.time(); torch.manual_seed(1960+k); y,r=m.generate_voice_clone(text=say(t),language='English',voice_clone_prompt=[p],max_new_tokens=75); sf.write(o,y[0],r); print(n,w,k,s,round(len(y[0])/r,1),'in',round(time.time()-z),flush=True)
