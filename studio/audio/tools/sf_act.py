# film 6 (sparkly_footprints): acted takes, then the chosen voice laid on them (as lc_act.py). python sf_act.py act | mix [line or friend,...]   TAKES=1,2,3  PLAIN=1: every take also straight from the chosen voice
import os,sys,time,copy,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(int(os.environ.get('THREADS','2')))
from qwen_tts import Qwen3TTSModel
S='/tmp/claude-0/s/391583893702/scratchpad/'; H=S+'qtts/'; O=S+'sfv/'; V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','voices','')
E=" Natural conversational acting with real feeling, like a real child talking to friends right here, clear English words, never robotic. Acting for this line: "
W=" Warm and friendly throughout, never annoyed, never sharp, no sighing."
D=dict(tavi="Male voice. A quick British rascal boy, cheeky, Cockney accent.",moko="Male voice. An excited, giggly, playful boy, high cackling raspy voice.",
lolo="Female voice. A little girl of six, bright but husky and breathy, relaxed and dreamy.",wobi="Male voice. A little old British professor, crisp, plummy, British accent, kind.")
RT=dict(moko="One, two, three, go! Whee! Did you see that? Let's do it again!",tavi="Follow me! I know a shortcut. Oops! Maybe it was the other way.",
lolo="Look, look! I found a sparkly puddle! Can we splash in it together?",wobi="Actually, I read about this. Look up! Those stars make a big spoon!")
L=[('02','tavi',"Ooh! Sparkly footprints!","Thrilled discovery, fast and cheeky. A quick breath in, a big amazed 'ooh', then delighted. Stress on 'sparkly'."),
('03','tavi',"Moko! Lolo! Look!","Calling happily over his shoulder to two friends, excited, can't wait to share it. Quick, each name higher, a long joyful 'look'."),
('04','moko',"Me? Haha! Too big!","'Me?' is hopeful and surprised, rising. Then a rough, giggly laugh at himself, and 'too big' is proud and laughing. Stress on 'big'."),
('05','lolo',"Mine has no toes.","Unhurried, soft and full of wonder, as if she sees her own foot for the first time. Stress on 'no', gentle fall at the end."),
('06','tavi',"Three toes... who is it?","Low, hushed little detective. 'Three toes' slowly, to himself, a thinking pause, then curious: stress on 'who', voice going up."),
('07','tavi',"I found it!","A happy shout of triumph, proud and bright. Big stress on 'found'."),
('08','moko',"Tavi... that's your foot.","Telling a good friend a little secret, quiet, slow and kind, a soft smile, no laughing. 'Your' is lifted softly."),
('09','tavi',"Oh. This way!","'Oh' is a small sheepish laugh at himself. Then at once cheerful and brave again: 'this way!' is bright and eager."),
('10','tavi',"Where did it go?","Almost whispered, puzzled, slow and wide-eyed, curious. Stress on 'go', rising at the end."),
('11','lolo',"Maybe... up?","Dreamy, in no hurry at all. A soft 'maybe', a long thinking pause, then a small, hopeful rise on 'up'."),
('12','wobi',"Oh dear! Don't look!","A very proper little professor caught making a surprise. Bashful and flustered, half laughing. 'Look' is soft and long."),
('13','tavi',"Wobi! It's you!","Bursts in, delighted and laughing, so happy to see a friend. Big joyful stress on 'you'."),
('14','moko',"The bag has a hole!","Bright and helpful, glad that he found it, like 'there it is!'. Stress on 'hole'."),
('15','wobi',"Ah. That's why.","A happy little 'aha', he has just worked it out. Warm and pleased, a smile on 'why'."),
('16','wobi',"The tree was a surprise...","Small, slow, soft and a little let down, all the cleverness is gone, like a little child. Stress on 'surprise', fading at the end."),
('17','lolo',"I am VERY surprised.","From the heart, to cheer a friend up. Slow, soft and cosy. 'Very' is not loud but long and warm."),
('18','tavi',"Can we help?","Quick, warm and sincere, kind. Rises on 'help'."),
('20','moko',"Wobi! Light it up!","A joyful roar up to a friend high in the sky, arms in the air. Stress on 'up', going higher."),
('21','wobi',"From up here... it's a flower!","Calling down from high above. Starts proper, a pause as he sees it, then bursts with wonder and joy. Big stress on 'flower'."),
('22','tavi',"A flower? Where?","Instantly curious, fast, playful, looking everywhere. Both rise. Stress on 'where'."),
('23','wobi',"You made it prettier!","Warm, simple and very happy, a little laugh inside it, thanking his friends. Stress on 'you'."),
# without words
('s09m','moko',"Hehehe!","A short friendly rough giggle together with a friend, no words."),
('s09l','lolo',"Hehe.","A tiny soft dreamy giggle, no words."),
('s10','moko',"Huh?","One small puzzled 'huh?', mouth closed at the end, curious."),
('s16','wobi',"Oh...","One small, soft, touched 'oh'."),
('s17','wobi',"Hoo!","One surprised, happy little owl 'hoo!', half a laugh."),
('s22m','moko',"Hahaha!","Laughing happily with friends, rough and giggly, no words."),
('s22l','lolo',"Hehehe!","Soft delighted giggle with friends, no words."),
('s23t','tavi',"Ahh!","One happy, amazed 'ahh!' at something beautiful, soft."),('s23m','moko',"Ahh!","One happy, amazed 'ahh!' at something beautiful, soft."),
('s23l','lolo',"Ahh!","One happy, amazed, dreamy 'ahh!' at something beautiful, soft."),('s23w','wobi',"Ahh!","One happy, amazed 'ahh!' at something beautiful, soft.")]
say=lambda t:t.replace('Wobi','Wohbee').replace('Tavi','Tahvee').replace('Moko','Mohkoh').replace('Lolo','Lohloh').replace('VERY','verry')
if __name__=='__main__':
    only=sys.argv[2].split(',') if len(sys.argv)>2 else None; pick=[q for q in L if not only or q[0] in only or q[1] in only]
    KS=[int(k) for k in os.environ.get('TAKES','1,2,3').split(',')]; os.makedirs(O+'act',exist_ok=True); os.makedirs(O+'mix',exist_ok=True)
    if sys.argv[1]=='act':
        m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16)
        for k in KS:
            for n,w,t,a in pick:
                o=O+f'act/{n}_{w}_{k}.wav'
                if os.path.exists(o) or (n[0]=='s' and k>2): continue
                z=time.time(); torch.manual_seed(900+k); x,r=m.generate_voice_design(text=say(t),language='English',instruct=D[w]+E+a+W,max_new_tokens=70); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
    else:                                                    # 1 = after the acted take, 2 = acted take then the chosen voice, 3 = straight from the chosen voice
        m=Qwen3TTSModel.from_pretrained(H+'base',device_map='cpu',dtype=torch.bfloat16); R={}
        for k in KS:
            for n,w,t,a in pick:
                v,_=librosa.load(V+w+'.wav',sr=24000)
                if w not in R: R[w]=m.create_voice_clone_prompt(ref_audio=V+w+'.wav',ref_text=say(RT[w]))[0]
                f=O+f'act/{n}_{w}_{k}.wav'; J={}
                if os.path.exists(f):
                    x,_=librosa.load(f,sr=24000); J={1:(f,say(t)),2:((np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f'),24000),say(t)+' '+RT[w])}
                if n[0]=='s': J.pop(1,None)
                if k==1 or os.environ.get('PLAIN'): J[3]=None
                for s,j in J.items():
                    o=O+f'mix/{n}_{w}_{k}{s}.wav'
                    if os.path.exists(o): continue
                    if j: p=copy.copy(m.create_voice_clone_prompt(ref_audio=j[0],ref_text=j[1])[0]); p.ref_spk_embedding=R[w].ref_spk_embedding
                    else: p=R[w]
                    torch.manual_seed(960+k); y,r=m.generate_voice_clone(text=say(t),language='English',voice_clone_prompt=[p],max_new_tokens=70); sf.write(o,y[0],r); print(n,w,k,s,round(len(y[0])/r,1),flush=True)
