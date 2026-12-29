import sys,math; sys.dont_write_bytecode=True
A=sys.argv[1:]; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x']
import cuts as C, anim
LIM=25.0
prev=None
for b in (map(int,A) if A else range(19)):
    try: S=C.st.build(b)
    except Exception as e: print(b,'FAIL',type(e).__name__,e); continue
    n=int(round(S.duration*24)); top={}
    for a in S.actors:
        last=None
        for f in range(n):
            w=a.world(f/24.0); e=w['eul']; q={}
            for k in e:
                if 'Arm' in k or 'arm' in k:
                    M=anim._euler(e[k]); q[k]=M
            if last:
                for k in q:
                    tr=sum(q[k][i][j]*last[k][i][j] for i in range(3) for j in range(3))
                    g=math.degrees(math.acos(max(-1,min(1,(tr-1)/2))))
                    if g>top.get((a.name,k),(0,0))[0]: top[a.name,k]=(g,f+1)
            last=q
    print(b,' '.join('%s.%s %.0f@f%d'%(k[0],k[1],v[0],v[1]) for k,v in top.items() if v[0]>LIM) or 'ok max %.0f'%max([v[0] for v in top.values()] or [0]))
