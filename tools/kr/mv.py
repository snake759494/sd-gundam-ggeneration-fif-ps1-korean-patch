"""영상 STR 읽기. mv.py 이름 간격초 [시작 끝] : 장면 모아 보기 → work/s/이름.png, 소리 → work/s/이름.wav"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,mcodec
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=R+'/SD Gundam - GGeneration-F.I.F (Japan) (Track 1).bin';OUT=R+'/SD Gundam - GGeneration-F.I.F (Japan) (Korean) (Track 1).bin'
FL=dict(GFAMV00=(24,15488),GFAMV01=(15512,10672),GFAMV02=(26184,12992),GFAMV03=(39176,12376),GFAMV04=(51552,11520),GFAMV06=(63072,10816),GFS=(73888,1064),GG3MV01=(74952,1800))
class Mov:
    def __init__(s,n,src=SRC):
        s.n=n;s.l,s.k=FL[n];s.f=open(src,'rb');s.fr={};s.au=[]
        for i in range(0,s.k,1000):
            b=s.raw(i,min(1000,s.k-i))
            for j in range(len(b)//2352):
                r=b[j*2352:j*2352+2352]
                if r[18]&4: s.au.append((i+j,r[19]));continue
                if r[24:26]!=b'\x60\x01': continue
                h=struct.unpack_from('<HHHHIIHH',r,24);s.fr.setdefault(h[4],{})[h[2]]=i+j;s.w,s.h=h[6],h[7]
        s.ks=sorted(s.fr);s.sec=s.k/150;s.fps=len(s.ks)/s.sec
    def raw(s,i,n=1): s.f.seek((s.l+i)*2352);return s.f.read(2352*n)
    def t(s,k): return min(s.fr[k].values())/150
    def frame(s,k):
        L=[s.fr[k][c] for c in sorted(s.fr[k])];A=[s.raw(i) for i in L];d=b''.join(r[56:2072] for r in A);q=struct.unpack_from('<H',d,4)[0];W,H=(s.w+15)//16*16,(s.h+15)//16*16
        co,p=mcodec.dec(d[8:],W*H//256);return L,A,q,co,W,H,p
    def img(s,k): L,A,q,co,W,H,p=s.frame(k);return mcodec.rgb(co,q,W,H)[:s.h,:s.w].astype(np.uint8)
K0=(0,60,115,98);K1=(0,0,-52,-55)
def xa(m):
    """XA-ADPCM 4비트 → 16비트 PCM"""
    import wave
    ci=m.au[0][1] if m.au else None
    if ci is None: return None
    ch=2 if ci&1 else 1;fs=18900 if ci>>2&1 else 37800;O=[[] for _ in range(ch)];P=[[0,0] for _ in range(ch)]
    from numba import njit
    @njit
    def dec(S,P,ch):
        n=S.shape[0]*18*4*2*28;o=np.zeros((ch,n//ch),np.int16);c=np.zeros(2,np.int64);K0=(0,60,115,98);K1=(0,0,-52,-55)
        for s in range(S.shape[0]):
            for g in range(18):
                b=S[s,g*128:g*128+128]
                for u in range(8):
                    p=b[4+u];r=p&15;f=(p>>4)&3;a=u%ch;r=9 if r>12 else r
                    for i in range(28):
                        v=b[16+i*4+u//2];v=(v>>4 if u&1 else v)&15;v=v-16 if v>7 else v
                        x=(v<<12)>>r;x+=(P[a,0]*K0[f]+P[a,1]*K1[f]+32)>>6;x=max(-32768,min(32767,x));P[a,1]=P[a,0];P[a,0]=x;o[a,c[a]]=x;c[a]+=1
        return o[:,:c[0]]
    S=np.array([np.frombuffer(m.raw(i)[24:24+2304],np.uint8) for i,_ in m.au]).astype(np.int64);o=dec(S,np.zeros((2,2),np.int64),ch)
    p=R+'/work/s/%s.wav'%m.n;w=wave.open(p,'wb');w.setnchannels(ch);w.setsampwidth(2);w.setframerate(fs);w.writeframes(o.T.tobytes());w.close();return ch,fs,o.shape[1]/fs
if __name__=='__main__':
    n=sys.argv[1];m=Mov(n,OUT if '-k' in sys.argv else SRC);A=[a for a in sys.argv if a!='-k'];g=float(A[2]);a=float(A[3]) if len(A)>3 else 0;b=float(A[4]) if len(A)>4 else m.sec
    print(n,m.w,m.h,'%.1f초 %.2ffps'%(m.sec,m.fps),len(m.au),xa(m) if len(A)<4 else '')
    T=np.array([m.t(k) for k in m.ks]);S=[m.ks[int(abs(T-x).argmin())] for x in np.arange(a,b,g)];c=max(1,1600//(m.w+2));z=1 if len(S)//c*m.h<2400 else .5
    o=Image.new('RGB',(c*(m.w+2),-(-len(S)//c)*(m.h+2)));d=ImageDraw.Draw(o)
    for i,k in enumerate(S): x,y=i%c*(m.w+2),i//c*(m.h+2);o.paste(Image.fromarray(m.img(k)),(x,y));d.text((x+2,y+1),'%.1f'%m.t(k),fill=(255,255,0),stroke_width=1,stroke_fill=0)
    o.save(R+'/work/s/%s.png'%n);print(o.size)
