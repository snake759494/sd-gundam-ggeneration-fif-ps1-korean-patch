import sys,struct,os,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=R+'/SD Gundam - GGeneration-F.I.F (Japan) (Track 1).bin'
class Iso:
    def __init__(s,p=SRC): s.d=open(p,'rb').read()
    def sec(s,n): return s.d[n*2352+24:n*2352+24+2048]
    def rd(s,l,z): return b''.join(s.sec(l+i) for i in range((z+2047)//2048))[:z]
    def ls(s,l=None,z=None,pre=''):
        if l is None:
            r=s.sec(16)[156:190]; l,z=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]
        d=s.rd(l,z);o=0
        while o<z:
            n=d[o]
            if n==0: o=(o//2048+1)*2048; continue
            r=d[o:o+n]; nm=r[33:33+r[32]]; a,b=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]
            if nm not in(b'\0',b'\1'):
                nm=nm.decode('latin1').split(';')[0]
                if r[25]&2: yield from s.ls(a,b,pre+nm+'/')
                else: yield pre+nm,a,b,(struct.unpack('>H',r[33+r[32]+(1-r[32]%2)+4:][:2])[0] if n>33+r[32]+6 else 0)
            o+=n
if __name__=='__main__':
    i=Iso()
    for n,l,z,a in i.ls():
        if l*2352>=len(i.d): print(n,l,z,'AUDIO'); continue
        xa=i.d[l*2352+18]
        print(f'{n:28} {l:7} {z:10} {a:04x} sub{xa:02x}')
        if not xa&0x20:
            p=R+'/work/f/'+n; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(i.rd(l,z))
