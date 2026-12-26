import glob,os,re
from collections import defaultdict
def jpc(d):
    n=0;s=set()
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\r\n$]){6,}',d):
        t=m.group()
        try:u=t.decode('cp932')
        except: continue
        k=sum('\u3040'<=c<='\u30ff' for c in u)
        if k>=3 and k*4>=len(u): n+=len(u);s.add(u)
    return n,s
D=defaultdict(lambda:[0,0,set(),''])
for p in glob.glob('f/**/*.x',recursive=True)+glob.glob('ovl/*')+['orig/SLPS_031.95']:
    d=open(p,'rb').read();n,s=jpc(d);k=os.path.dirname(p) if not p.startswith(('ovl','orig')) else p
    if n>8: x=D[k];x[0]+=1;x[1]+=n;x[2]|=s;x[3]=p
for k,x in sorted(D.items()): print(k,x[0],x[1],'uniq',sum(map(len,x[2])),len(x[2]),x[3],[a[:25] for a in list(x[2])[:3]])
