"""DATA.BIN / OVL.BIN 디렉터리"""
import struct,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O=0x8000f800
EXE=open(R+'/work/orig/SLPS_031.95','rb').read()
def u32(a): return struct.unpack_from('<I',EXE,a-O)[0]
def u16(a): return struct.unpack_from('<H',EXE,a-O)[0]
def cs(a): o=a-O; return EXE[o:EXE.index(b'\0',o)]
def abbr():
    r=[];a=0x8009b138
    while True:
        x=cs(u32(a))
        if not x: return r
        r.append((x,cs(u32(a+4))));a+=8
N=4076
def load():
    """[(원래이름, 저장이름, 섹터, 섹터수)]"""
    ab=abbr();r=[]
    for i in range(N):
        s=cs(0x80016c50+u16(0x80014c78+2*i));full=s
        for a,b in ab[::-1]: full=full.replace(b,a)
        v=u32(0x80010cc4+4*i)
        r.append((full.decode('latin1'),s,v&0xfffff,v>>20))
    return r
def ovl():
    d=open(R+'/work/orig/OVL.BIN','rb').read();r=[];a=0x8009b2d0
    i=0
    while True:
        p=u32(a+4*i)
        if not 0x80010000<=p<0x800a7800: break
        n=cs(p)
        if not n: break
        s,z=struct.unpack_from('<II',d,8*i);r.append((n.decode(),s,z));i+=1
    return r
if __name__=='__main__':
    print(N);print(abbr())
    from collections import Counter,OrderedDict
    L=load();c=OrderedDict()
    for n,_,s,k in L:
        d=n.rsplit('/',1)[0];x=c.setdefault(d,[0,0,n]);x[0]+=1;x[1]+=k*2048
    for d,x in c.items(): print(d,x)
    print(L[-1],max(s+k for _,_,s,k in L),225472512//2048)
    print(ovl())
    f=open(R+'/work/orig/DATA.BIN','rb')
    for n,_,s,k in L:
        p=R+'/work/f/'+n+'.x';os.makedirs(os.path.dirname(p),exist_ok=True);f.seek(s*2048);open(p,'wb').write(f.read(k*2048))
    d=open(R+'/work/orig/OVL.BIN','rb').read();os.makedirs(R+'/work/ovl',exist_ok=True)
    for n,s,z in ovl(): open(R+'/work/ovl/'+n,'wb').write(d[s*2048:s*2048+z])
