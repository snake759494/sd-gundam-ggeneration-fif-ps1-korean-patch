# 그림 글자 그리기 공용
import sys;pass
import numpy as np,tim
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from tv import load
import os
RT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 갈무리 원래 크기: 이름 → (파일, 글꼴 크기, 글자 높이, 한글 폭). 이 크기로만 그리고 확대·축소하지 않음
GM={'X14':('Galmuri14',15,14,15),'X11':('Galmuri11-Bold',12,11,12),'X9':('Galmuri9',10,9,10),'XC':('Galmuri11-Condensed',12,11,8),'X7':('Galmuri7',8,7,8)}
@lru_cache(None)
def fnt(k):
    F=ImageFont.truetype(RT+'/tools/%s.ttf'%GM[k][0],GM[k][1]);im=Image.new('1',(400,40));d=ImageDraw.Draw(im);d.fontmode='1';d.text((8,8),'힣뷁를품쿄가빌',font=F,fill=1);y,_=np.nonzero(np.array(im));return F,int(y.min())-8
def mask(text,k):
    """글줄의 점(참/거짓). 높이는 글꼴 높이+위아래 여유 4, 좌우는 글자에 맞춤(한 글자는 고정 폭)"""
    F,o=fnt(k);H=GM[k][2];im=Image.new('1',(int(F.getlength(text))+24,H+40));d=ImageDraw.Draw(im);d.fontmode='1';d.text((8,16-o),text,font=F,fill=1);a=np.array(im)[12:12+H+8]
    x=np.nonzero(a.any(0))[0]
    return a[:,8:8+GM[k][3]-1] if len(text)==1 and '가'<=text<='힣' else a[:,x[0]:x[-1]+1]
def pick(text,h,maxw=None,f=None):
    """높이 h, 폭 maxw 에 들어가는 가장 큰 갈무리"""
    if f in GM: return f
    for k,(_,_,H,_) in GM.items():
        if H<=h+1 and (not maxw or mask(text,k).shape[1]<=maxw): return k
    raise SystemExit('글자 넘침 %r %s %s'%(text,h,maxw))
def dil(m):
    r=m.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): r|=np.roll(np.roll(m,dy,0),dx,1)
    return r
def cov(text,f,h,maxw=None,slant=0,stroke=0,track=0,wide=1.0):
    """글자와 1점 테두리(0/1). 갈무리 원래 크기 그대로(slant·track·wide 는 쓰지 않음), 높이 h 의 가운데. 위 여백 4줄"""
    k=pick(text,h,maxw,f);m=mask(text,k);H=GM[k][2];w=m.shape[1]+2;c=np.zeros((h+8,w),bool);y=(h-H+1)//2
    for j in range(H+8):
        if 0<=y+j<h+8: c[y+j,1:-1]=m[j]
        else: assert not m[j].any(),(text,k,h)
    s=dil(c) if stroke else c
    if maxw and w>maxw: q=w-maxw;c,s=c[:,(q+1)//2:w-q//2],s[:,(q+1)//2:w-q//2]
    return c.astype(float),s.astype(float),4
def ramp(b,t,k=0,lo=1):
    P=[tim.rgb(v) for v in tim.pal(b,t,k)]; return np.array([sum(p)/3 for p in P])
def quant(L,R,use):
    """밝기 배열 → 가장 가까운 팔레트 번호(use 안에서)"""
    use=np.array(use); return use[np.abs(L[...,None]-R[use]).argmin(-1)]
def bbox(a,bg=0):
    y,x=np.nonzero(a!=bg); return (int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1) if len(x) else None
def paste(a,q,cx,top,clip=None):
    h,w=q.shape; x=round(cx-w/2); x=max(0,min(a.shape[1]-w,x)); y=top
    for j in range(h):
        if 0<=y+j<a.shape[0]:
            r=a[y+j,x:x+w]; r[q[j]>0]=q[j][q[j]>0]
