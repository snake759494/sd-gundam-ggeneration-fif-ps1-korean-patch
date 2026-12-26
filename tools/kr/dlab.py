"""dlab.py 파일 시작 끝 칸수 : u16 라벨 보기"""
import sys,struct;sys.path.insert(0,'tools/kr')
from ctab import T
b=open(sys.argv[1],'rb').read();a,e,n=int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4])
for k in range(a,e,2*n):
    w=struct.unpack_from('<%dH'%n,b,k); print('%x'%k,''.join('_' if v==0 else T[v] if v<882 and v>40 else '<%d>'%v for v in w).rstrip('_'))
