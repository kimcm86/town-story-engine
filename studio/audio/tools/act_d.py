import sys,os,time,torch,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
H='/tmp/claude-0/s/391583893702/scratchpad/qtts/'
D=dict(sori="Natural conversational acting like a real child talking to a best friend, warm and playful, clear American English, not robotic. Female voice, a girl of about eight, cheerful and a bit cheeky, warm, slightly nasal cute tone, expressive ups and downs. ",
pado="Natural conversational acting, warm and playful, clear American English, not high-pitched. Male voice, a young teenage boy, light and raspy, bouncy, comic, friendly, low-medium pitch. ")
D['duru']="Male voice. A very old grandfather, deep, creaky and shaky, kind. Lively, natural acting with real feeling, clear words, never robotic. "
Y=[('14y','duru',"Aaaah... hmm.","One long slow sleepy yawn of an old turtle waking up, then a small content hum."),
('16','duru',"Good morning... Is it breakfast?","Just waking up, half asleep, very slow, a yawn melting into 'good morning', then innocent hopeful curiosity on 'breakfast'."),
('18b','duru',"That's okay. Hop on!","Slow kind chuckle, forgiving and warm on 'okay', then a playful, delighted lift on 'Hop on!'.")]
L=[('02','sori',"Ooh, best stage EVER! Pado, come up!","Amazed gasp on 'Ooh', thrilled and loud on 'ever', then calls down eagerly to a friend below."),
('03','pado',"Coming! Boing... boing! Hehe!","Calls back excitedly while running, playful bounce on each 'boing', ends with a small giggle."),
('05a','sori',"Pado? Did you move?","Puzzled and suspicious, quieter, slow. Strong stress on 'you', voice rises at the end."),
('05b','pado',"Me? Nope!","Surprised high 'Me?', a tiny pause, then a quick, silly, confident 'Nope!'."),
('06','pado',"Drum time! Down we go!","Shrugs it off, bursting with fun, loud, sing-song, long swoop down on 'down'."),
('08a','pado',"Was that YOU?","Startled and nervous, almost whispering, strong stress on 'you'."),
('08b','sori',"No! Not me!","Startled, fast, scared and defensive, voice jumps up, a little shaky."),
('09','sori',"Shh... listen.","A real secret whisper, breathy, very quiet and slow, full of suspense."),
('10','pado',"Um... do rocks... snore?","Hushed, hesitant and baffled, long pause before 'snore', unbelieving rise at the end."),
('12','pado',"It has FEET!","Shocked shout, voice cracks with disbelief, huge stress on 'feet'."),
('13a','sori',"Wait! Come back!","Shouting far across a field while running, desperate, out of breath, long 'back'."),
('13b','pado',"That's OUR drum!","Shouting while running, panicked and whiny, out of breath, strong stress on 'our'."),
('17','sori',"Duru! You're our rock!","Gasps in surprise at 'Duru', then bursts into laughing relief, laughing through the words."),
('18a','sori',"Oops. Sorry we jumped on you.","Small embarrassed 'oops', then soft, sincere, gentle and slow, truly sorry.")]
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained(H+'model',device_map='cpu',dtype=torch.bfloat16); os.makedirs(H+'act',exist_ok=True)
    for k in (1,2,3,4):
        for n,w,t,a in Y:
            o=H+f'act/{n}_{w}_{k}.wav'
            if os.path.exists(o): continue
            z=time.time(); torch.manual_seed(30+k); x,r=m.generate_voice_design(text=t.replace('Pado','Pahdoh'),language='English',instruct=D[w]+"Acting for this line: "+a); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),'s sound in',round(time.time()-z),flush=True)
