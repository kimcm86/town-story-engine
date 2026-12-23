import json,glob,os,collections,sys
R='/root/.claude/projects/-home-user'
names={}
rows=[];day=collections.Counter()
for f in glob.glob(R+'/**/*.jsonl',recursive=True):
    seen={};
    first=''
    for l in open(f,errors='ignore'):
        try:d=json.loads(l)
        except: continue
        if not first and d.get('type')=='user':
            c=d['message'].get('content'); first=(c if isinstance(c,str) else str(c))[:70].replace('\n',' ')
        m=d.get('message') or {}
        if d.get('type')=='assistant' and m.get('usage'):
            seen[m.get('id')]=(m['usage'],m.get('model'),d.get('timestamp','')[:10])
    t=collections.Counter();mod=collections.Counter()
    for u,mo,ts in seen.values():
        a=[u.get('input_tokens',0),u.get('cache_creation_input_tokens',0),u.get('cache_read_input_tokens',0),u.get('output_tokens',0)]
        t['in']+=a[0];t['cw']+=a[1];t['cr']+=a[2];t['out']+=a[3];t['n']+=1;mod[mo]+=1
        # weight relative to plain input: cache write 2x (1h), read 0.1x, output 5x
        w=a[0]+2*a[1]+.1*a[2]+5*a[3]; t['w']+=w; t['wcr']+=.1*a[2];t['wcw']+=2*a[1];t['wout']+=5*a[3];day[ts]+=w
    if t['n']: rows.append((t['w'],os.path.basename(f)[:24],t,mod.most_common(2),first))
rows.sort(key=lambda r:-r[0]);T=sum(r[0] for r in rows)
for w,f,t,m,fi in rows[:22]: print('%5.1f%% %-24s calls %4d  read %6.1fM write %5.2fM out %5.2fM  avgctx %4dk %s | %s'%(100*w/T,f,t['n'],t['cr']/1e6,t['cw']/1e6,t['out']/1e6,(t['cr']+t['cw'])/t['n']/1e3,m[0][0],fi))
print('total weighted M',T/1e6,'read share',sum(r[2]['wcr'] for r in rows)/T,'write',sum(r[2]['wcw'] for r in rows)/T,'out',sum(r[2]['wout'] for r in rows)/T,len(rows));print(day)
