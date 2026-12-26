"""timv.py 결과.png 배율 파일[:번호[:팔레트]]… : TIM 여러 장을 한 장에"""
import sys,os;sys.path.insert(0,'tools/kr')
sys.path.insert(0,'work/repoF/tools')
import tim
from PIL import Image,ImageDraw
def load(p):
    if not os.path.exists(p): p='work/f/'+p+'.x'
    b=bytearray(open(p,'rb').read())
    if b[0]==0 and b[4] in(8,9): b[0]=0x10
    return b
if __name__=='__main__':
    z=int(sys.argv[2]);I=[]
    for s in sys.argv[3:]:
        q=s.split(':');b=load(q[0]);T=tim.scan(b);k=int(q[1]) if len(q)>1 else 0;p=int(q[2]) if len(q)>2 else 0
        t=T[k]; im=tim.img(b,t,p).resize((t['w']*z,t['h']*z),0);I.append((s,im));print(s,len(T),t['w'],t['h'],t['bpp'],(t['clut'][1] if t['clut'] else 0))
    W=1500;x=y=h=0;P=[]
    for s,im in I:
        if x and x+im.width>W: x=0;y+=h+16;h=0
        P.append((x,y));x+=im.width+6;h=max(h,im.height)
    o=Image.new('RGB',(max(p[0]+i.width for p,(s,i) in zip(P,I)),y+h+16),(40,0,60));d=ImageDraw.Draw(o)
    for (x,y),(s,im) in zip(P,I): o.paste(im,(x,y+12));d.text((x,y),s[-30:],fill=(255,255,0))
    o.save(sys.argv[1])
