"""메뉴 글꼴(12×12, 8×16)과 도감 글꼴(11×11), 글자번호 변환"""
from disc import *
from ctab import T,enc as enc10
from charset import MENU,IX
import tim,numpy as np
from PIL import Image,ImageDraw,ImageFont
B0=T.index('ぁ');assert B0+len(MENU)<=882
MI={c:B0+i for i,c in enumerate(MENU)}
TI={}
for i,c in enumerate(T[:B0]): TI.setdefault(c,i)
for a,b in {' ':'\u3000','_':'\u3000','.':'．',',':'、','·':'・',"'":'’','"':'’','-':'－','…':'～','〜':'～'}.items(): TI[a]=TI[b]
for i,c in enumerate(T[882:]): TI.setdefault(c,882+i)
for c in '?!/~()[]+=%#:*&':
    f=chr(ord(c)+0xfee0) if c!='~' else '～'
    if f in TI: TI[c]=TI[f]
for i in range(26):
    c=chr(97+i)
    if c not in TI: TI[c]=TI[c.upper()]
def ix(t):
    r=[]
    for c in t:
        if c in MI: r.append(MI[c])
        elif c in TI: r.append(TI[c])
        elif '！'<=c<='～' and chr(ord(c)-0xfee0) in TI: r.append(TI[chr(ord(c)-0xfee0)])
        else: raise KeyError((c,t))
    return r
G11=ImageFont.truetype(R+'/tools/Galmuri11.ttf',12);G8=ImageFont.truetype(R+'/tools/Galmuri11-Condensed.ttf',12)
def bits(c,f):
    im=Image.new('1',(28,28),0);d=ImageDraw.Draw(im);d.fontmode='1';d.text((8,8),c,font=f,fill=1);a=np.array(im).astype('u1')>0
    ys,xs=np.nonzero(a);return a,xs.min(),xs.max(),ys.min(),ys.max()
def frame(f,S):
    Q=[bits(c,f) for c in S if '가'<=c<='힣'];return min(q[1] for q in Q),max(q[2] for q in Q),min(q[3] for q in Q),max(q[4] for q in Q)
FR={}
def cell(c,f=None,w=11,h=11):
    """글자를 공통 틀(왼쪽 위) 기준으로 w×h 칸에. 확대·축소 없음"""
    f=f or G11;k=id(f)
    if k not in FR: FR[k]=frame(f,set(MENU)|set(IX));assert FR[k][1]-FR[k][0]<w and FR[k][3]-FR[k][2]<h,(FR[k],w,h)
    x,_,y,_=FR[k];a=bits(c,f)[0];o=a[y:y+h,x:x+w];assert o.sum()==a.sum(),c;return o
def tload(n):
    b=bytearray(get(n));b[0]=0x10;t=tim.scan(b)[0];return b,t,np.array(tim.idx(b,t))
def tsave(b,t,a): tim.put(b,t,a.tolist());b[0]=0;return bytes(b)
def build():
    O={}
    b,t,a=tload('DATA/1/FONT/FONT.TIM')
    for c,i in MI.items():
        p,r=divmod(i,441);y,x=divmod(r,21);g=cell(c);m=np.zeros((12,12),int);m[1:12,1:12][g]=2;m[:11,:11][g]=1
        s=2*p;q=a[y*12:y*12+12,x*12:x*12+12];q&=~(3<<s);q|=m<<s
    O['DATA/1/FONT/FONT.TIM']=tsave(b,t,a)
    for k in(0,1):
        n='DATA/1/FONT/F816_%d.TIM'%k;b,t,a=tload(n)
        for c,i in MI.items():
            if i//512==k:
                r=i%512;g=cell(c,G8,8,12);q=np.zeros((16,8),int);q[2:14][g]=13;a[r//32*16:r//32*16+16,r%32*8:r%32*8+8]=q
        O[n]=tsave(b,t,a)
    return O
def font4(o):
    """O_PROF 2수준 한자 자리에 11×11 한글"""
    p=0x801539a4-0x80127900
    for c,i in IX.items():
        g=np.zeros((11,11),bool)
        if c in '.,': g[9:11,1:3]=True
        if c==',': g[8:10,1:3]=True;g[10]=False;g[10,1]=True
        if c not in '.,\u3000': g=cell(c)
        for y in range(11): v=int(''.join('1' if z else '0' for z in g[y])+'00000',2);o[p+i*22+y*2:p+i*22+y*2+2]=v.to_bytes(2,'big')
if __name__=='__main__':
    O=build();print(B0,len(MI),FR.values())
