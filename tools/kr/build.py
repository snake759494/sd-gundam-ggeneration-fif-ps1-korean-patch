"""빌드: 원본 트랙 1에서 바뀐 섹터만 다시 기록 → (Korean) 이미지. -x: xdelta도 만듦"""
import sys,os,struct,shutil,time,pickle,subprocess
sys.path[:0]=[os.path.dirname(__file__),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from disc import *
N0=R+'/SD Gundam - GGeneration-F.I.F (Japan)';SRC=N0+' (Track 1).bin';OUT=N0+' (Korean) (Track 1).bin';LOG=R+'/work/written.pkl'
def j_data(): import bdata;O=bdata.build();return O,bdata.FILES,bdata.REP
def j_ui(): import bui;O=bui.build();return O,bui.REP
def j_img():
    try: import bimg
    except ImportError: return {},['그림 없음']
    return bimg.build(),bimg.REP
MAPT=[('FONT/FONT',64),('MAPSYS/CURSOR',33376),('MAPSYS/M_FONT_A',66688),('MAPWPN_E/KANI',100000),('MAPSUB/FUYUU',133312),('MAPSYS/AREA',166304),('FONT/FONT2',181888)]
def mirror(D):
    """지도 화면 묶음 MAPTIM.PKD 속 그림 사본도 같은 내용으로"""
    n='DATA/1/MTIMPK/MAPTIM.PKD';o=get(n);b=bytearray(D.get(n) or o)
    for i,(f,p) in enumerate(MAPT):
        f='DATA/1/%s.TIM'%f
        if f not in D: continue
        x=get(f);e=min(len(x),(MAPT+[(0,len(o))])[i+1][1]-p)
        while x[e-1]!=o[p+e-1]: e-=1
        assert o[p+4:p+e]==x[4:e],f
        b[p+4:p+e]=D[f][4:e]
    D[n]=bytes(b)
def make():
    with ProcessPoolExecutor(3) as p: a,b,c=[p.submit(f) for f in(j_data,j_ui,j_img)];(D,FL,r1),(U,r2),(I,r3)=a.result(),b.result(),c.result()
    for x in r1+[x for x in r2 if x[0]!='옮김']+r3: print(str(x)[:200])
    e=bytearray(U.pop('EXE'));W={};D.update(I);mirror(D)   # W: {(파일,섹터):2048바이트}
    def put(f,s,b):
        for i in range(0,len(b),2048): W[f,s+i//2048]=b[i:i+2048].ljust(2048,b'\0')
    for n,(s,k,b) in FL.items():
        q=0x80010cc4+4*F[n][2]-O;assert struct.unpack_from('<I',e,q)[0]==F[n][0]|F[n][1]<<20;struct.pack_into('<I',e,q,s|k<<20)
        if b: put('DATA.BIN',s,b)
        D.pop(n,None)
    for n,b in D.items(): assert len(b)==F[n][1]*2048,(n,len(b));put('DATA.BIN',F[n][0],b)
    for n,b in U.items(): assert len(b)==OV[n][2];s=OV[n][1];t=bytearray(OVL[s*2048:s*2048+(-(-len(b)//2048))*2048]);t[:len(b)]=b;put('OVL.BIN',s,bytes(t))
    put('SLPS_031.95',0,bytes(e));return W
def lbas():
    """루트의 파일 이름 → 시작 섹터"""
    f=open(SRC,'rb')
    def rd(l,n): return b''.join((f.seek((l+i)*2352+24),f.read(2048))[1] for i in range(-(-n//2048)))
    p=rd(16,2048);d=rd(*struct.unpack_from('<I4xI',p,156+2));L={};o=0
    while o<len(d):
        n=d[o]
        if not n: o=(o//2048+1)*2048;continue
        L[d[o+33:o+33+d[o+32]].split(b';')[0].decode('latin1')]=struct.unpack_from('<I',d,o+2)[0];o+=n
    return L
def main():
    import isow
    T=time.time();W=make();L=lbas()
    S={L[f]+s:b for (f,s),b in W.items()}
    if os.path.exists(R+'/work/movie.pkl'): MV=pickle.load(open(R+'/work/movie.pkl','rb'))
    else: MV={}
    old=set()
    if os.path.exists(OUT) and os.path.getsize(OUT)==os.path.getsize(SRC) and os.path.exists(LOG): old=pickle.load(open(LOG,'rb'))
    else: shutil.copyfile(SRC,OUT)
    new=set();f=open(SRC,'rb');g=open(OUT,'r+b');ks=sorted(S)
    for i in range(0,len(ks),4096):
        c=ks[i:i+4096];a=[]
        for l in c: f.seek(l*2352);a.append(f.read(2352))
        a=np.frombuffer(b''.join(a),np.uint8).reshape(-1,2352).copy();d=np.frombuffer(b''.join(S[l] for l in c),np.uint8).reshape(-1,2048)
        m=(a[:,24:2072]!=d).any(1);assert not (a[m,18]&0x20).any()
        if not m.any(): continue
        a[m,24:2072]=d[m];z=isow.fix(a[m])
        for l,r in zip([l for l,q in zip(c,m) if q],z): g.seek(l*2352);g.write(r.tobytes());new.add(l)
    for l,r in MV.items(): g.seek(l*2352);g.write(r);new.add(l)
    for l in old-new: f.seek(l*2352);g.seek(l*2352);g.write(f.read(2352))
    g.close();pickle.dump(new,open(LOG,'wb'))
    t=open(N0+'.cue').read().replace('(Japan) (Track 1)','(Japan) (Korean) (Track 1)');open(N0+' (Korean).cue','w').write(t)
    print('바뀐 섹터',len(new),'%.0f초'%(time.time()-T))
if __name__=='__main__': main()
