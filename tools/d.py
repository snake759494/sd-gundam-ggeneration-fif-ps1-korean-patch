"""d.py 주소 개수 [파일 기준주소]"""
import sys,struct;sys.path.insert(0,'tools')
from mips import dis
f=sys.argv[3] if len(sys.argv)>3 else 'work/orig/SLPS_031.95';b=int(sys.argv[4],16) if len(sys.argv)>4 else 0x8000f800
print(dis(open(f,'rb').read(),b,int(sys.argv[1],16),int(sys.argv[2])))
