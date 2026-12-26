"""mont.py 결과이름 배율 열 파일... : 화면 모음"""
import sys
from PIL import Image
def mont(out,files,cols=4,w=320,h=240):
    r=(len(files)+cols-1)//cols;S=Image.new('RGB',(w*cols,h*r))
    for k,f in enumerate(files): S.paste(Image.open('work/s/%s.png'%f).convert('RGB').resize((w,h)),(k%cols*w,k//cols*h))
    S.save('work/s/%s.png'%out)
if __name__=='__main__': mont(sys.argv[1],sys.argv[3:],int(sys.argv[2]))
