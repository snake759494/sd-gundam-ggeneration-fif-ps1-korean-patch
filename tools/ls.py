import sys,glob
f=open(glob.glob('*(Japan) (Track 1).bin')[0],'rb')
def sec(l,n=1):
    o=b''
    for i in range(n): f.seek((l+i)*2352+24); o+=f.read(2048)
    return o
def walk(l,sz,p=''):
    d=sec(l,(sz+2047)//2048);o=0
    while o<sz:
        n=d[o]
        if n==0: o=(o//2048+1)*2048; continue
        e=d[o:o+n];o+=n
        L=int.from_bytes(e[2:6],'little');S=int.from_bytes(e[10:14],'little');nm=e[33:33+e[32]]
        if nm in(b'\0',b'\1'): continue
        nm=nm.decode('ascii','replace')
        print(p+nm,L,S,hex(e[25]),e[33+e[32]:].hex())
        if e[25]&2: walk(L,S,p+nm+'/')
r=sec(16); print(r[:200]); q=r[156:190]
walk(int.from_bytes(q[2:6],'little'),int.from_bytes(q[10:14],'little'))
