"""원문 추출: 대사·도감·이름·승패 조건. 순서가 곧 번역 파일의 번호"""
import struct,re,unicodedata
from disc import *
from ctab import T,ch
nz=lambda s:unicodedata.normalize('NFKC',s)
jp=lambda s:bool(re.search('[ぁ-ヶ一-龥]',s))
def z(b,o): return b[o:b.index(b'\0',o)]
def serif():
    """{파일:[(오프셋,문자열)…칸 순서]}, 고유 문장 목록"""
    P={};U={}
    for n in ORD:
        if not re.fullmatch(r'DATA/SERIF/\d\d\.BIN',n) or not F[n][1]: continue
        b=get(n);k=struct.unpack_from('<I',b)[0]//4;q=[z(b,o).decode('cp932') for o in struct.unpack_from('<%dI'%k,b)]
        P[n]=q
        for s in q: U.setdefault(s,len(U))
    return P,list(U)
HD={'T':45,'S':32}
def profh(x,c):
    """도감 색인: [(기록 위치, 분류)]"""
    b=get('DATA/PROF/%s%s_H'%(x,c));r=[]
    for k in range(HD[x]):
        n,o=struct.unpack_from('<II',b,8*k);r+=[(o+80*i,k) for i in range(n)]
    return b,r
def prof():
    """{(분류,번호…)} 본문은 T(가나순) 기준"""
    U={}
    for c in 'CMSW':
        for x in 'TS':
            b,r=profh(x,c)
            for a,k in r: 
                f=get('DATA/PROF/%s%s%02d'%(x,c,k));U.setdefault(z(f,struct.unpack_from('<I',b,a+0x4c)[0]).decode('cp932'),len(U))
    return list(U)
REC={0:64,1:36,2:52,3:32,4:32,5:20,7:20,9:20,11:32,12:32,13:32,14:32,15:32,21:92}
def dec14(r):
    w=struct.unpack('<10H',r[:20])
    if not w[0]&0x8000: return None
    s=''.join(' ' if v==0 else T[v] if v<len(T) else '?' for v in (ch(w,i) for i in range(14)));return s.rstrip()
def para():
    b=get('DATA/PARA/PARA.PKD');return b,[struct.unpack_from('<II',b,8+8*i) for i in range(23)]
def names():
    U={}
    def add(s):
        s=nz(s)
        if jp(s): U.setdefault(s,len(U))
    b,S=para()
    for k,v in REC.items():
        o,s=S[k]
        for i in range(s//v):
            add(dec14(b[o+i*v:o+i*v+20]) or '')
            if k==21: add(dec14(b[o+i*v+20:o+i*v+40]) or '')
    for c in 'CMSW':
        for x in 'TS':
            b,r=profh(x,c)
            for a,_ in r:
                for f in (4,38): add(z(b[a+f:a+f+34]+b'\0',0).decode('cp932'))
    for n in ('CHNAME','MSNAME','WSNAME','SPNAME'):
        b=get('DATA/PROF/%s.BIN'%n)
        for i in range(len(b)//33):
            try: add(z(b[33*i:33*i+33]+b'\0',0).decode('cp932'))
            except UnicodeDecodeError: pass
    return list(U)
if __name__=='__main__':
    P,U=serif();print(len(P),len(U));Q=prof();print(len(Q));M=names();print(len(M));print(M[:5],M[-9:])
