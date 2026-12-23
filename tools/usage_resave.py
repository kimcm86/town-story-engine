# Counts how much history is saved again when a waiting agent wakes up (only for this session; change S and the date).
import json,glob,os
from datetime import datetime as D
S='/root/.claude/projects/-home-user/0c3ac504-f879-5579-9c1a-1b386fcabf6e'
tot=0;big=0;n=0;out=[];ttl={}
for f in [S+'.jsonl']+glob.glob(S+'/subagents/*.jsonl'):
    r={}
    for l in open(f,errors='ignore'):
        if '"usage"' not in l: continue
        try:d=json.loads(l)
        except:continue
        m=d.get('message') or {};u=m.get('usage')
        if u and d.get('timestamp','')>='2026-12-23T07': r.setdefault(m['id'],(d['timestamp'],u))
    L=sorted(r.values(),key=lambda x:x[0]);p=None;b=0;t=0;c=0
    for ts,u in L:
        w=u.get('cache_creation_input_tokens',0);t+=w
        for k,v in (u.get('cache_creation') or {}).items(): ttl[k]=ttl.get(k,0)+(v or 0)
        T=D.fromisoformat(ts.replace('Z','+00:00'))
        if w>50000: b+=w;c+=1;out.append((os.path.basename(f)[:14],ts[11:16],w//1000,int((T-p).total_seconds()//60) if p else -1))
        p=T
    tot+=t;big+=b;n+=c
print('written',tot,'in big re-saves',big,'count',n,ttl)
for o in sorted(out,key=lambda x:x[1]):print(*o)
