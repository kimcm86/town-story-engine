# warmer takes (CEO rule 2026-12-29: no friend ever sounds annoyed). python lc_warm.py act | mix [line,line]     same two steps as lc_act.py
# "x.." lines are said crossly ON PURPOSE, acted only, never used in a film: they show which numbers tell cross from warm (tone.py)
import os,sys,time,copy,torch,numpy as np,librosa,soundfile as sf
open('/proc/self/oom_score_adj','w').write('1000'); torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
import lc_act as A
O=A.S+'f5v/warm/'; W=" Warm and friendly throughout, never annoyed, never sharp, no sighing."
D=dict(A.D,sori="Female voice, a girl of about eight, cheerful and a bit cheeky, warm, slightly nasal cute tone, expressive ups and downs.",
pado="Male voice, a young teenage boy, light and raspy, bouncy, comic, friendly, low-medium pitch.")
RT=dict(A.RT,pado="No! Was that you? Then who was it? Come back, rock! That's our drum!"); VF=dict(sori='sori13',pado='pado10')
T={n:(w,t) for n,w,t,_ in A.L}
L=[('13',"One word, relaxed and playful, with a small smile in the voice. Easygoing and sure of herself, a gentle lilt."),
('14',"Calm and gently deadpan, quietly amused at her own bad luck, a hidden smile. Slow and soft, a tiny stop after 'raining'. Stress on 'me', going down softly."),
('20',"Eager and delighted. 'Tiny?' is a happy surprise, then brave, bright and smiling. Stress on 'I've'."),
('02',"Startled but soft, wide-eyed and wondering, a little lost. Trips over the first word, then curious. Stress on 'night', voice goes up at the end."),
('03',"Amazed and delighted, big and joyful, telling a friend something wonderful. Big happy stress on 'cloud'."),
('10',"Big, eager and joyful, laughing with excitement, like a child before a favourite game. Stress on 'turn', which goes up; 'my' is light."),
('08',"A sincere compliment, slow and calm, a small smile in the voice. 'Hat' is lifted a little."),
('15',"Very soft and close, comforting a tiny friend, slow and kind, a gentle rise on 'huh'.")]
L=[(n,)+T[n]+(a,) for n,a in L]
L+=[('405a','sori',"Pado? Did you move?","Curious and playful, soft and wondering, a smile in the voice, 'you' is light, rising at the end."),
('408a','pado',"Was that you?","Hushed and wide-eyed, a little nervous, curious and friendly, rising at the end."),
('408b','sori',"No! Not me!","Startled and wide-eyed, light and quick, half giggling."),
('413a','sori',"Wait! Come back!","Calling hopefully and playfully across a field while running, bright, a long friendly 'back'."),
('413b','pado',"That's our drum!","Calling while running, surprised and comic, out of breath, laughing a little. Stress on 'drum', never on 'our'.")]
# without words: only used when timbre.py says it is the right friend
L+=[('s12','pipo',"Hehehe! Hehe!","A short, delighted, breathy giggle of a small friend, nothing else, no words."),
('s24','pipo',"Hehehehe!","Tickled by a tiny puff of air: a surprised, delighted little giggle, no words."),
('s21','pipo',"Oh!","One tiny happy 'oh!' of wonder."),
('s12b','bomi',"Hm hm hm.","A small, shy laugh with a closed mouth, no words.")]
X="Very annoyed and cross, impatient, snapping at the others, sharp and irritated."
C=[('x'+n,)+T[n]+(X,) for n in ('13','14','20','02')]
if __name__=='__main__':
    only=sys.argv[2].split(',') if len(sys.argv)>2 else None; pick=[q for q in L+(C if sys.argv[1]=='act' else []) if not only or q[0] in only]
    say=lambda t:A.say(t).replace('Pado','Pahdoh')
    os.makedirs(O+'act',exist_ok=True); os.makedirs(O+'mix',exist_ok=True)
    if sys.argv[1]=='act':
        m=Qwen3TTSModel.from_pretrained(A.H+'model',device_map='cpu',dtype=torch.bfloat16)
        for k in range(1,9):
            for n,w,t,a in pick:
                o=O+f'act/{n}_{w}_{k}.wav'
                if os.path.exists(o) or (n[0] not in '4s' and k>(3 if n[0]=='x' else 4)): continue
                torch.manual_seed(700+k); x,r=m.generate_voice_design(text=say(t),language='English',instruct=D[w]+A.E+a+('' if n[0]=='x' else W),max_new_tokens=100); sf.write(o,x[0],r); print(n,w,k,round(len(x[0])/r,1),flush=True)
    else:
        m=Qwen3TTSModel.from_pretrained(A.H+'base',device_map='cpu',dtype=torch.bfloat16); R={}
        for n,w,t,a in pick:
            f0=A.V+VF.get(w,w)+'.wav'; v,_=librosa.load(f0,sr=24000)
            if w not in R: R[w]=m.create_voice_clone_prompt(ref_audio=f0,ref_text=RT.get(w),x_vector_only_mode=w not in RT)[0]
            for k in range(1,9):
                f=O+f'act/{n}_{w}_{k}.wav'
                if not os.path.exists(f): continue
                x,_=librosa.load(f,sr=24000); E={1:(f,say(t))}
                if w in RT: E[2]=((np.concatenate([x*abs(v).max()/abs(x).max(),np.zeros(6000,'f'),v]).astype('f'),24000),say(t)+' '+RT[w])
                for s,(ref,txt) in E.items():
                    o=O+f'mix/{n}_{w}_{k}{s}.wav'
                    if os.path.exists(o): continue
                    p=copy.copy(m.create_voice_clone_prompt(ref_audio=ref,ref_text=txt)[0]); p.ref_spk_embedding=R[w].ref_spk_embedding
                    torch.manual_seed(760+k); y,r=m.generate_voice_clone(text=say(t),language='English',voice_clone_prompt=[p],max_new_tokens=100); sf.write(o,y[0],r); print(n,w,k,s,round(len(y[0])/r,1),flush=True)
