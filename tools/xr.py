"""xr.py 주소... : 실행 파일에서 lui 쌍·데이터 워드·jal 로 주소를 참조하는 곳"""
import sys,struct;sys.path.insert(0,'tools');sys.path.insert(0,'tools/ref')
import numpy as np
from refstr import lui_pairs
def load(p='work/orig/SLPS_031.95',b=0x8000F800): return open(p,'rb').read(),b
_c={}
def refs(t,p='work/orig/SLPS_031.95',b=0x8000F800,span=1):
    d,_=load(p,b)
    if p not in _c: _c[p]=(lui_pairs(d,b,0x80000000,0x80200000),struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4]))
    P,W=_c[p]
    r=[('lui',hex(b+u)) for l,u,v in P if t<=v<t+span]
    r+=[('word',hex(b+i*4)) for i,w in enumerate(W) if t<=w<t+span]
    j=0x0c000000|((t&0xfffffff)>>2)
    r+=[('jal',hex(b+i*4)) for i,w in enumerate(W) if w in(j,j&~0x04000000)]
    return r
if __name__=='__main__':
    for a in sys.argv[1:]: print(a,refs(int(a,16)))
