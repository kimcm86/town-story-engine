# film 5 (little_cloud): the acted takes, then the chosen voice laid on them. python lc_act.py act | mix <friend>   (all lines: see L; # = line of dialogue.md)
import os,sys,time,copy,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
S='/tmp/claude-0/s/391583893702/scratchpad/'; H=S+'qtts/'; O=S+'f5v/'; V='/home/user/town-story-engine/studio/audio/voices/'
E=" Natural conversational acting with real feeling, talking to friends right here, clear American English words, never robotic. Acting for this line: "
D=dict(pipo="Female voice. A girl of twelve with a deep, husky, tomboyish low voice, brave.",bomi="Male voice. A boy of thirteen, deep, broken, bashful.",
tali="Female voice. A giant woman, booming, hollow, very deep voice.",miso="Female voice. A girl of twelve, cool, low, soft and calm, friendly.")
RT=dict(pipo="Wait for me! I'm small, but I'm very, very brave! Yay! I did it!",bomi="Oops! Sorry! My feet are so big. Here, let me help you. I'm strong!",
tali="Up here! I can see the whole hill! Don't worry, I will show you the way.",miso="Hmm, wait! I have a clever idea. Watch this! Ta-da! It works!")
L=[('02','pipo',"W-what happened? Is it night already?","Startled, then baffled, not cross. Trips over the first word, the rest is quick. Stress on 'night', voice goes up at the end."),
('03','tali',"Pipo! That's a cloud!","Cutting in, huge and amazed, the loudest she can be, big stress on 'cloud'."),
('04','pipo',"Oh... is that your family?","All the fright is gone. Soft, low, curious and gentle, stress on 'family', rising at the end."),
('05','tali',"That's SO high!","A big voice trying to whisper in awe, a long, stretched 'so'."),
('06','bomi',"Um... can we blow you home?","Shy and quiet. A long 'um', then the idea tumbles out quickly. Stress on 'home', rising."),
('08','miso',"Nice hat, Bomi.","Dead calm, low, dry, not loud, no laugh at all. Stress on 'hat'."),
('09','bomi',"Oh... thank you.","Takes it as a real compliment. Almost a whisper, pleased and embarrassed."),
('10','tali',"My turn!","Big, eager, fast. Strong stress on 'my'."),
('11','tali',"Look! I'm a grandpa!","Very proud and playful, as deep and booming as she can go. Stress on 'grandpa'."),
('12','pipo',"Hi, Grandpa Tali!","Laughing through the words, quick and delighted."),
('13','miso',"Easy.","One word, cool and bored, very sure of herself."),
('14','miso',"It's raining. Only on me.","Flat, slow and deadpan, like reading the weather, a tiny stop after 'raining'. Stress on 'me', going down."),
('15','miso',"Too high, huh?","The cool voice melts. Quiet, close, slow and kind. Stress on 'high'."),
('16','tali',"Pipo?","Small and gentle, hopeful, rising like a question."),
('17','pipo',"My puff is too little.","Low and small, eyes down, sad but not crying, getting slower to the end. Stress on 'little'."),
('18','bomi',"Maybe... all together?","Shy but kind. Starts quiet and warms up. Rises on 'together'."),
('19','tali',"Almost... one... tiny... puff!","Completely out of breath, only a squeaky wheeze is left, a gasp for air between the words. Stress on 'tiny'."),
('20','pipo',"Tiny? I've got tiny!","Snaps back at once. 'Tiny?' is a surprise, the rest is brave and bright. Stress on 'I've'."),
('22','tali',"Ooh! A rainbow!","Booming again, full of wonder. Stress on 'rainbow'."),
('23','bomi',"We needed you, Pipo.","Quiet, warm, steady and sincere. Stress on 'you'."),
('24','pipo',"So even a tiny puff helps! Bye-bye!","Works it out while saying it, more and more pleased, stress on 'tiny'. Then a light, happy 'bye-bye' called up to the sky.")]
say=lambda t:t.replace('Pipo','Peepo').replace('Bomi','Bohmee').replace('Tali','Tahlee').replace('SO high','sooo high')
if __name__=='__main__':
    only=sys.argv[2].split(',') if len(sys.argv)>2 else None; pick=[q for q in L if not only or q[0] in only or q[1] in only]
    KS=[int(k) for k in os.environ.get('TAKES','1,2,3').split(',')]          # PLAIN=1: also said straight from the chosen voice (ending 3)
    if sys.argv[1]=='act':
        m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(O+'act',exist_ok=True)
        for k in KS:
            for n,w,t,a in pick:
                o=O+f'act/{n}_{w}_{k}.wav'
                if os.path.exists(o): continue
                z=time.time(); torch.manual_seed(500+k); x,r=m.generate_voice_design(text=say(t),language='English',instruct=D[w]+E+a,max_new_tokens=100); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
    else:                                                    # the acted take first, the chosen voice as the last thing the program hears before it speaks
        m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); os.makedirs(O+'mix',exist_ok=True); R={}
        for n,w,t,a in pick:
            v,_=librosa.load(V+w+'.wav',sr=24000)
            if w not in R: R[w]=m.create_voice_clone_prompt(ref_audio=V+w+'.wav',ref_text=RT[w])[0]
            for k in KS if os.environ.get('PLAIN') else ():
                o=O+f'mix/{n}_{w}_{k}3.wav'
                if os.path.exists(o): continue
                torch.manual_seed(620+k); y,r=m.generate_voice_clone(text=say(t),language='English',voice_clone_prompt=[R[w]],max_new_tokens=100); sf.write(o,y[0],r); print(n,w,k,3,round(len(y[0])/r,1),flush=True)
            for k in KS:
                f=O+f'act/{n}_{w}_{k}.wav'
                if not os.path.exists(f): continue
                x,_=librosa.load(f,sr=24000); j=np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f')
                for s,(ref,txt) in {1:(f,say(t)),2:((j,24000),say(t)+' '+RT[w])}.items():
                    o=O+f'mix/{n}_{w}_{k}{s}.wav'
                    if os.path.exists(o): continue
                    p=copy.copy(m.create_voice_clone_prompt(ref_audio=ref,ref_text=txt)[0]); p.ref_spk_embedding=R[w].ref_spk_embedding
                    torch.manual_seed(560+k); y,r=m.generate_voice_clone(text=say(t),language='English',voice_clone_prompt=[p],max_new_tokens=100); sf.write(o,y[0],r); print(n,w,k,s,round(len(y[0])/r,1),flush=True)
