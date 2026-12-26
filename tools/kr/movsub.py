"""영상 자막: movsub.py [이름…] → work/movie.pkl {디스크 섹터: 2352바이트}"""
import sys,os
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import struct,pickle,numpy as np,mcodec
from mv import *
from PIL import ImageFont
FN=R+'/NanumSquareNeo-cBd.ttf'
SUB={
'GFAMV00':[(8.4,9.6,'보인다!'),(9.7,11.8,'내게도 적이 보여!')],
'GFS':[(0.1,3.5,'그러면 건담 파이트,'),(3.5,6.9,'레디 고!')],
'GG3MV01':[(1.5,5.2,'건담 파이트의 파이팅 신호 발견!'),(5.3,9.1,'이제부터 건담 파이트, 스타트합니다!')],
'GFAMV06':[(2.6,6.3,'신세대 SD건담 시리즈'),(11.7,14.6,'_SD건담 영웅전 대결전!! 기사 VS 무사'),(18.6,20.7,'영웅들의 꿈의 대결'),(21.9,24.1,'^최강 결정전 개막'),(27.6,29.6,'수록 기병 수 34체!!'),(30.7,33.8,'개성 넘치는 기사·무사·기병들'),(34.6,36.3,'커스터마이즈'),(36.8,39.6,'^파츠 총수 300 이상!!'),(39.8,43.6,'^파츠의 조합이 온갖 전략을 낳는다!!'),(44.6,46.6,'배틀'),(46.8,51.5,'^키운 기병으로 치열한 배틀이 펼쳐진다!!'),(51.7,55.7,'^박력 넘치는 필살기가 작렬!!'),(65.7,71.9,'_SD건담 영웅전 대결전!! 기사 VS 무사  절찬 발매 중')]}
LAD=((63,63),(44,63),(34,63),(27,45),(21,45),(17,32),(13,32),(10,24),(8,18),(8,13),(6,9),(6,6),(6,4))
def layer(L,w,h,size,bot):
    K=4;f=ImageFont.truetype(FN,size*K);r=[]
    for st in(0,5):
        im=Image.new('L',(w*K,h*K));d=ImageDraw.Draw(im)
        for i,t in enumerate(L):
            y=h-bot-(len(L)-i)*(size+3);tw=f.getlength(t);assert tw<=(w-8)*K,(t,tw/K);d.text((w/2*K-tw/2,y*K),t,font=f,fill=255,stroke_width=st)
        r.append(np.asarray(im.resize((w,h),Image.BOX),float)/255)
    return r
def comp(img,la,al):
    a,o=la;o=(np.maximum(a,o)*al)[...,None];a=(a*al)[...,None];return (img*(1-o))*(1-a)+248*a
def emit(L,A,q,co,W,H,img,old):
    r=H//16;ch=(np.abs(img-old).max(2)>1).reshape(r,16,W//16,16).any((1,3));S=sorted(x*r+y for y,x in zip(*np.nonzero(ch)))
    if not S: return None
    cap=len(L)*2016;co=co.copy();co[S]=mcodec.fwd(img,q,S);lim=np.zeros(len(co),np.int64)
    for cut,mx in LAD:
        lim[:]=cut;lim[S]=mx;body,n=mcodec.enc(co,lim)
        if body is not None and len(body)+8<=cap: break
    else: raise SystemExit('초과')
    hd=struct.pack('<HHHH',((n+1)//2+31)//32*32,0x3800,q,2);dat=hd+body;tot=(len(dat)+3)//4*4;dat+=bytes(cap-len(dat));out=[]
    for c,(i,s) in enumerate(zip(L,A)):
        s=bytearray(s);struct.pack_into('<I',s,36,tot);s[44:52]=hd;s[56:2072]=dat[c*2016:c*2016+2016];out.append((i,bytes(s)))
    return out,cut
def movie(n):
    import isow
    m=Mov(n);O={};low=0;T=np.array([m.t(k) for k in m.ks]);J=0
    for a,b,*t in SUB[n]:
        c=t[0][0];t=[x.lstrip('^_') for x in t]   # ^ 화면 맨 위, _ 맨 아래 작은 글자
        la=layer(t,m.w,m.h,*((13,m.h-18) if c=='^' else (12,0) if c=='_' else (14 if m.w>300 else 13,6)));K=[k for k,x in zip(m.ks,T) if a<=x<=b]
        for i,k in enumerate(K):
            al=min(1,(i+1)/6,(len(K)-i)/6);L,A,q,co,W,H,p=m.frame(k);old=mcodec.rgb(co,q,W,H);img=old.copy();img[:m.h,:m.w]=comp(old[:m.h,:m.w],la,al);r=emit(L,A,q,co,W,H,img,old);J+=1
            if r:
                low+=r[1]<21
                for i_,s in r[0]: O[m.l+i_]=s
    ks=sorted(O);A=np.frombuffer(b''.join(O[k] for k in ks),np.uint8).reshape(-1,2352).copy();f1=(A[:,18]&0x20)>0
    assert not f1.any(),'폼2 섹터';A=isow.fix(A);print(n,'장면',J,'배경 줄임',low,'섹터',len(ks),flush=True);return {k:a.tobytes() for k,a in zip(ks,A)}
if __name__=='__main__':
    P=R+'/work/movie.pkl';O=pickle.load(open(P,'rb')) if os.path.exists(P) else {};from concurrent.futures import ProcessPoolExecutor
    N=sys.argv[1:] or list(SUB)
    for n in N: a,k=FL[n];O={l:v for l,v in O.items() if not a<=l<a+k}
    with ProcessPoolExecutor(4) as p:
        for d in p.map(movie,N): O.update(d)
    pickle.dump(O,open(P,'wb'));print(len(O))
