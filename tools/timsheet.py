"""timsheet.py 출력.png 폭 배율 파일... : 파일 안 모든 TIM을 펼친다"""
import sys,struct
from PIL import Image,ImageDraw
def tims(d):
    i=0
    while i<len(d)-20:
        if d[i:i+4]==b'\x10\0\0\0' and d[i+4:i+8] in(b'\x08\0\0\0',b'\x09\0\0\0',b'\x02\0\0\0'):
            t=read(d,i)
            if t: yield (i,)+t[:-1]; i+=t[-1]//4*4; continue
        i+=4
def read(d,i):
    try:
        f=struct.unpack_from('<I',d,i+4)[0];p=i+8;cl=None
        if f&8:
            n,cx,cy,cw,ch=struct.unpack_from('<IHHHH',d,p)
            if n!=12+cw*ch*2: return
            cl=struct.unpack_from('<%dH'%(cw*ch),d,p+12);p+=n
        n,x,y,w,h=struct.unpack_from('<IHHHH',d,p)
        if n<12+w*h*2 or n>12+w*h*2+4 or w==0 or h==0 or w>1024 or h>512 or p+n>len(d): return
        b=d[p+12:p+12+w*h*2]
        c=lambda v:((v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3)
        m=f&7
        if m==0: px=[c(cl[v]) for q in b for v in(q&15,q>>4)];W=w*4
        elif m==1: px=[c(cl[v]) for v in b];W=w*2
        else: px=[c(v) for v in struct.unpack('<%dH'%(w*h),b)];W=w
        im=Image.new('RGB',(W,h));im.putdata(px)
        return im,m,(x,y),p+n-i
    except Exception: return
if __name__=='__main__':
    out,W,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);X=Y=H=0;M=Image.new('RGB',(W,6000),(70,0,70));dr=ImageDraw.Draw(M);seen=set()
    for f in sys.argv[4:]:
        d=open(f,'rb').read();dr.text((X,Y),f.split('/')[-1],fill=(255,255,0));X+=70;H=max(H,12)
        for k,(o,im,m,xy) in enumerate(tims(d)):
            h=im.tobytes()
            if h in seen: continue
            seen.add(h);im=im.resize((im.width*z,im.height*z))
            if X+im.width>W: X=0;Y+=H+2;H=0
            if Y+im.height>6000: break
            M.paste(im,(X,Y));X+=im.width+2;H=max(H,im.height)
    M.crop((0,0,W,Y+H)).save(out)
