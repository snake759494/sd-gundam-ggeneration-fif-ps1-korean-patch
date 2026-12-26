"""dl.py 파일 시작 끝 간격(바이트) 앞개수칸 [글자칸] : 개수칸+글자 라벨 표 보기"""
import sys,struct;sys.path.insert(0,'tools/kr')
from ctab import T
b=open(sys.argv[1],'rb').read();a,e,st,c=[int(x,0) for x in sys.argv[2:6]];n=int(sys.argv[6]) if len(sys.argv)>6 else st//2-c
f=lambda w:''.join('_' if v==0 else T[v] if v<len(T) else '<%d>'%v for v in w).rstrip('_')
for k in range(a,e,st):
    w=struct.unpack_from('<%dH'%(c+n),b,k); print('%x'%k,list(w[:c]),f(w[c:]))
