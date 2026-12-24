"""Put the scripts and their Korean lines into template.html -> index.html. Run after changing scripts/*.txt or ko.txt."""
import os,re
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'../../../scripts')
ko={}; k=None
for l in open(H+'/ko.txt',encoding='utf8').read().split('\n'):
    if l.startswith('# '): k=l[2:].strip(); ko[k]=[]
    elif l.strip(): ko[k].append(l.strip())
def f(m):
    en=open(f'{R}/{m[1]}.txt',encoding='utf8').read().strip().split('\n'); assert len(en)==len(ko[m[1]]),(m[1],len(en),len(ko[m[1]]))
    return '\n'.join(a+'|'+b for a,b in zip(en,ko[m[1]]))
s=re.sub(r'@(\w+)@',f,open(H+'/template.html',encoding='utf8').read())
open(H+'/index.html','w',encoding='utf8').write(s); print('ok')
