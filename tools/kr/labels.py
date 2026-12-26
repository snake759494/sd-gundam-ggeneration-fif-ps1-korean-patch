"""메뉴 글자번호(u16) 라벨: 표 위치와 원문→번역 사전(text/ko/labels.txt)"""
import struct,os,sys
from ctab import T
from disc import R,EXE,ov
E='EXE'
S='O_SETUP'
# (파일, 글자 시작, 칸수, 개수칸이 몇 칸 앞인지(0=없음), 간격, 줄 수)
TB=[(E,0xff4,1,0,0,1),(S,0xa4c,5,0,0,1),(S,0xaa8,5,0,0,1),(E,0xf1e,5,0,0,1),(E,0xf28,7,0,0,1),(E,0xf36,6,0,0,1),(E,0xf4e,5,0,0,1),(E,0xf58,2,0,4,22),(E,0x1000,3,0,6,6),(E,0x1024,5,0,10,26),(E,0x1134,11,0,22,20),
(E,0x87c54,3,0,0,1),(E,0x87c70,9,0,0,1),(E,0x87c84,5,0,0,1),(E,0x87c90,9,0,0,1),(E,0x87ca2,9,0,0,1),(E,0x87cb4,18,0,0,1),(E,0x87cd8,9,0,0,1),(E,0x87cea,9,0,0,1),(E,0x87cfc,4,0,8,3),(E,0x87d14,2,0,4,6),(E,0x87d34,10,0,0,1),(E,0x87d48,6,0,0,1),(E,0x87d54,2,0,4,3),(E,0x87d6e,7,0,0,1),(E,0x87d7c,8,0,0,1),
(S,0xab4,6,0,0,1),(S,0xb40,5,0,10,4),(S,0xb68,7,0,0,1),(S,0x533c,2,0,0,1),(S,0x5340,4,0,0,1),(S,0x5348,4,0,0,1),(S,0x5360,6,0,0,1),
(S,0x4ca52,14,1,30,5),(S,0x517a2,14,1,30,8),(S,0x5188c,2,0,4,5),(S,0x52676,20,1,42,65),(S,0x53d8a,16,1,34,28),(S,0x54232,9,1,20,9),(S,0x542e6,1,0,2,2),(S,0x542f0,1,0,2,2),(S,0x5431e,5,1,12,3),(S,0x5434e,8,1,18,5),
(S,0x506e6,15,1,142,16),(S,0x50706,4,1,142,16),(S,0x50710,24,1,142,16),(S,0x50742,24,1,142,16),(S,0x50fc6,20,1,142,12),(S,0x50ff0,24,1,142,12),(S,0x51022,24,1,142,12),
(S,0x4fe5c,14,0,28,75),
('O_ETC',0xac6,8,1,18,3),('O_ETC',0x18100,14,1,30,6),('O_ETC',0x182c0,26,2,56,9),
('O_ETC2_2',0x3e38,10,0,20,24),('O_ETC2_3',0x8c64,14,0,28,8),('O_BTLSIM',0x168,4,0,8,6),('O_BTLSIM',0x198,3,0,6,4),('O_BTLSIM',0x1b0,8,0,0,1),('O_BTLSIM',0x72e0,2,0,4,16),('O_BTLSIM',0x8c00,14,0,28,187),('O_BTLSIM',0xa2b8,14,0,28,288),('O_BTLSIM',0xc270,14,0,28,27),('O_BTLSIM',0xc59c,4,0,8,7),('O_BTLSIM',0xc5d4,4,0,8,4),('O_BTLSIM',0xc5f4,14,0,28,4),('O_BTLSIM',0xc664,4,0,0,1),(S,0xbcc,3,0,0,1),
('O_PROF',0x3e8fa,8,1,18,13)]
OBJ=(S,0x4caec,0x50,20)
dec=lambda w:''.join(' ' if v==0 else T[v] if v<len(T) else '\x00' for v in w).rstrip(' ')
def items():
    """(파일,위치,칸수,개수칸,원문)"""
    B={}
    for f,a,n,c,st,k in TB:
        b=B.setdefault(f,EXE if f==E else ov(f))
        for i in range(k):
            p=a+st*i; w=struct.unpack_from('<%dH'%n,b,p); s=dec(w)
            if c:
                m=struct.unpack_from('<H',b,p-2*c)[0]
                if m>n or '\x00' in s or m!=len(s) and p!=0x51838: print('라벨 구조 의심',f,hex(p),m,len(s),repr(s))
            if '\x00' in s: print('라벨 글자 아님',f,hex(p)); continue
            if s.strip(): yield f,p,n,c,s
def objs():
    f,a,st,k=OBJ; b=ov(f)
    for i in range(k):
        p=a+st*i; x,y=struct.unpack_from('<2H',b,p-4); w=struct.unpack_from('<38H',b,p); yield f,p-4,dec(w[:x]),dec(w[x+1:x+1+y])
def kr():
    D={}
    for l in open(R+'/text/ko/labels.txt',encoding='utf8').read().split('\n'):
        if '\t' in l: a,b=l.split('\t'); D[a]=b
    return D
if __name__=='__main__':
    seen=[]
    for f,p,n,c,s in items():
        if '-v' in sys.argv: print(f,hex(p),n,c,s)
        if s not in seen: seen.append(s)
    for f,p,x,y in objs():
        s=x+'|'+y
        if s not in seen: seen.append(s)
    try: D=kr()
    except FileNotFoundError: D={}
    print('종류',len(seen),'없음',len([s for s in seen if s not in D]))
    for s in seen:
        if s not in D: print(s)
