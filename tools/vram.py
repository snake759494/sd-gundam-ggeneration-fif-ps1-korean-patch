"""vram.py 상태… : 저장 상태의 VRAM을 8비트(위)·4비트 그림으로 work/s/상태_8.png, _4.png"""
import sys,numpy as np
from PIL import Image
def vram(st):
    b=open('work/s/%s.st'%st,'rb').read();i=b.find(b'GPURAM[0][0]')+16;return b[i:i+0x100000]
if __name__=='__main__':
    for s in sys.argv[1:]:
        v=np.frombuffer(vram(s),'u1').reshape(512,2048);Image.fromarray(v).save('work/s/%s_8.png'%s)
        Image.fromarray((np.stack([v&15,v>>4],2).reshape(512,4096)*17).astype('u1')).save('work/s/%s_4.png'%s)
        c=np.frombuffer(vram(s),'<u2').reshape(512,1024);Image.fromarray(np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],2).astype('u1')).save('work/s/%s_16.png'%s)
