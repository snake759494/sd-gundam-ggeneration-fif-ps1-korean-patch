"""raw.py 파일 시작 끝 폭 출력 [단높이] [4] : 원시 그림을 여러 단으로 보기"""
import sys,numpy as np
from PIL import Image
f,a,z,w,o=sys.argv[1:6];a,z,w=int(a,16),int(z,16),int(w);H=int(sys.argv[6]) if len(sys.argv)>6 else 900
d=np.fromfile('work/ex/'+f,'u1')[a:z]
if len(sys.argv)>7: d=np.stack([d&15,d>>4],1).ravel()*17
h=len(d)//w;d=d[:h*w].reshape(h,w);n=(h+H-1)//H
S=np.zeros((H,n*(w+4)),'u1')
for i in range(n): s=d[i*H:i*H+H];S[:len(s),i*(w+4):i*(w+4)+w]=s
Image.fromarray(S).save('work/s/%s.png'%o)
