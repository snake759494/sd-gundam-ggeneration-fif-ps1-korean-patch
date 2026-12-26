"""m.py 결과.png 열수 그림이름… : work/s 의 캡처를 한 장으로"""
import sys
from PIL import Image,ImageDraw
_=0;n=int(sys.argv[2]);I=[Image.open('work/s/%s.png'%x).convert('RGB') for x in sys.argv[3:]];I=[i.resize((320,240)) if i.width>400 else i for i in I];w=max(i.width for i in I);h=max(i.height for i in I)
o=Image.new('RGB',(n*(w+4),((len(I)+n-1)//n)*(h+14)),(60,0,60));d=ImageDraw.Draw(o)
for k,(i,x) in enumerate(zip(I,sys.argv[3:])): o.paste(i,(k%n*(w+4),k//n*(h+14)+12));d.text((k%n*(w+4)+2,k//n*(h+14)),x,fill=(255,255,0))
o.save('work/s/'+sys.argv[1])
