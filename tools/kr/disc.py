"""원본 자료 접근: 파일표, EXE, 오버레이"""
import struct,os,functools
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXE=open(R+'/work/orig/SLPS_031.95','rb').read(); O=0x8000f800
OVL=open(R+'/work/orig/OVL.BIN','rb').read(); N=4076
def u32(a): return struct.unpack_from('<I',EXE,a-O)[0]
def u16(a): return struct.unpack_from('<H',EXE,a-O)[0]
def cs(a): o=a-O; return EXE[o:EXE.index(b'\0',o)]
TOK=[];_a=0x8009b138
while cs(u32(_a)): TOK.append((cs(u32(_a)),cs(u32(_a+4))));_a+=8
RAW=[cs(0x80016c50+u16(0x80014c78+2*i)) for i in range(N)]
F={};ORD=[]
for _i,_s in enumerate(RAW):
    _f=_s
    for _x,_y in TOK[::-1]: _f=_f.replace(_y,_x)
    _f=_f.decode('latin1');_v=u32(0x80010cc4+4*_i);F[_f]=(_v&0xfffff,_v>>20,_i);ORD.append(_f)
_D=open(R+'/work/orig/DATA.BIN','rb')
@functools.lru_cache(4096)
def get(n): s,c,_=F[n];_D.seek(s*2048);return _D.read(c*2048)
OV={}
for _i in range(13):
    _s,_z=struct.unpack_from('<II',OVL,8*_i);OV[cs(u32(0x8009b2d0+4*_i)).decode()[:-4]]=(_i,_s,_z)
SLOT2={'O_ETC2_1','O_ETC2_2','O_ETC2_3','O_BTLSIM','O_BTLTST','O_MOVCO2','O_MEV_SC'}
def base(n): return O if n=='EXE' else 0x80186244 if n in SLOT2 else 0x80127900
def ov(n):
    if n=='EXE': return EXE
    _,s,z=OV[n];return OVL[s*2048:s*2048+z]
if __name__=='__main__': print(OV);print(len(F))
