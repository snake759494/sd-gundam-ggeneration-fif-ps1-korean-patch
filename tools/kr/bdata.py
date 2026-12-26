"""DATA.BIN 안 파일 재구성: {파일이름: 새 바이트(원래 크기)}, 도감 본문은 섹터도 다시 배정"""
import re,struct,collections
import src
from src import *
from ctab import enc as enc10
from charset import enc,IX,lst,rd
from mfont import ix,build as fonts
REP=[];FILES={}   # 이름 → (섹터, 섹터수, 내용)
LS,LP,LN=lst('serif'),lst('prof'),lst('names')
N2=dict(zip(src.names(),LN))
def fit(n,b):
    o=get(n)
    if len(b)>len(o): REP.append(('크기 초과',n,len(b),len(o)));return None
    return b.ljust(len(o),b'\0' if o[-1:]!=b'\xff' else b'\xff')
half=lambda c:c in ' .,'
units=lambda l:sum(1 if half(c) else 2 for c in l)
codes=lambda l:len(l)-sum(l[i]==' ' and l[i+1] in IX for i in range(len(l)-1))
def wrap(t,u,n):
    """어절 단위 줄바꿈: 폭 u(반칸 단위), 글자코드 n개 이하"""
    m=len(t)-len(t.lstrip(' '));L=[t[:m]];first=True
    for w in t[m:].split(' '):
        c=L[-1]+('' if first else ' ')+w;first=False
        if units(c)<=u and codes(c)<=n: L[-1]=c;continue
        if L[-1].strip(): L.append('')
        c=w
        while units(c)>u or codes(c)>n:
            k=len(c)
            while units(c[:k])>u or codes(c[:k])>n: k-=1
            L[-1]=c[:k];c=c[k:];L.append('')
        L[-1]=c
    return L
def wcell(t,n):
    L=['']
    for w in t.split(' '):
        if L[-1] and len(L[-1])+1+len(w)<=n: L[-1]+=' '+w
        elif L[-1]: L.append(w)
        else: L[-1]=w
    return L
def serif(O):
    P,U=src.serif();D=dict(zip(U,LS));assert len(U)==len(LS)
    for n,q in P.items():
        k=len(q);o=bytearray();pos={};Q=[]
        for s in q:
            v=D[s]
            if not v.strip() and jp(s): REP.append(('대사 미번역',n,s[:20]))
            t=(enc(v.replace('|','\r\n'))+b'\r\n' if v else s.encode('cp932'))+b'\0'
            if t not in pos: pos[t]=k*4+len(o);o+=t
            Q.append(pos[t])
        r=fit(n,struct.pack('<%dI'%k,*Q)+bytes(o))
        if r: O[n]=r
KO=[c for c in '가나다라마바사아자차카타파하A']+[c for c in '고노도로모보소오조초코토포호0']+[c for c in '그느드르므브스으즈츠크트프흐']
def cell(t):
    """한글 첫 글자 칸: 자음 14 × 모음 3갈래, 영문, 숫자"""
    c=unicodedata.normalize('NFKC',t.lstrip(' 　「『“"\'*'))[:1] or '0'
    if '가'<=c<='힣':
        k=ord(c)-0xac00;v=k//28%21;g=0 if v<8 else 1 if v<18 else 2;f='ㄱㄱㄴㄷㄷㄹㅁㅂㅂㅅㅅㅇㅈㅈㅊㅋㅌㅍㅎ'[k//588]
        return 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'.index(f)+15*g
    return 29 if c.isdigit() else 14
assert KO.index('A')==14 and KO.index('0')==29 and KO[30]=='그'
def name33(v,t):
    z=enc(v)
    if len(z)>32: z=enc(v.replace(' ',''))
    if len(z)>32: REP.append(('도감 이름 김',t,v));z=z[:32]
    return z
pw=lambda t:sum(8 if c==' ' else 12 for c in t)
def prof(O):
    D=dict(zip(src.prof(),LP));DUP=collections.Counter()
    def body(t):
        v=D.get(t)
        if not v: 
            if jp(t): REP.append(('도감 미번역',t[:30]))
            return t.encode('cp932')+b'\0'
        L=[]
        for l in v.split('|'):   # 글자 12점, 반칸 8점, 한 줄 252점
            c=''
            for w in l.split(' '):
                t=c+' '+w if c else w
                if c and pw(t)>252: L.append(c);t=w
                while pw(t)>252: L.append(t[:21]);t=t[21:]
                c=t
            L.append(c)
        o=b''
        for l in L:   # 줄 띠의 폭 = 글자 수×12 이므로 모자란 폭은 줄 끝 빈칸으로 채움
            b=enc(l,True);n=-(-pw(l)//12);o+=b+enc(' ')*max(0,n-len(b)//2)+b'\n'
        return o+b'\0'
    for c in 'CMSW':
        for x in 'TS':
            n='DATA/PROF/%s%s_H'%(x,c);b,r=profh(x,c);b=bytearray(b);K=HD[x];hd=8*K;E=[]
            blank=next((bytes(b[o:o+80]) for m,o in (struct.unpack_from('<II',b,8*i) for i in range(K)) if not m),bytes(80))   # 빈 분류에도 빈 기록이 한 칸 있음
            for a,k in r:
                g=b[a:a+80];s=z(get('DATA/PROF/%s%s%02d'%(x,c,k)),struct.unpack_from('<I',g,0x4c)[0]).decode('cp932');key=''
                for f in(4,38):
                    t=z(bytes(g[f:f+34])+b'\0',0).decode('cp932');v=N2.get(nz(t))
                    if v is None and jp(t): REP.append(('도감 이름 없음',n,t))
                    if f==38: key=v or nz(t)
                    if v: g[f:f+34]=name33(v,t).ljust(34,b'\0')
                E.append([k if x=='S' else cell(key),key,bytes(g),s])
            if x=='T': E=sorted(E,key=lambda e:(e[0],e[1]))
            q=b'';p0=min(F['DATA/PROF/%s%s%02d'%(x,c,i)][0] for i in range(K));end=max(sum(F['DATA/PROF/%s%s%02d'%(x,c,i)][:2]) for i in range(K));p=p0;NI={};nul=[]
            for k in range(K):
                G=[e for e in E if e[0]==k];struct.pack_into('<II',b,8*k,len(G),hd+len(q));o=bytearray();T={}
                for j,(_,_,g,s) in enumerate(G):
                    if s not in T: T[s]=len(o);o+=body(s)
                    g=bytearray(g);struct.pack_into('<I',g,0x4c,T[s]);q+=bytes(g);NI[struct.unpack_from('<I',g)[0]]=(k,j)
                m='DATA/PROF/%s%s%02d'%(x,c,k)
                if not G: nul.append((k,m));continue
                w=-(-len(o)//2048);FILES[m]=(p,w,bytes(o).ljust(w*2048,b'\0'));p+=w
            if p>end: REP.append(('도감 본문 넘침',x,c,p,end))
            for k,m in nul: struct.pack_into('<II',b,8*k,0,hd+len(q));FILES[m]=(F[m][0] if F[m][1]==0 else p0,F[m][1] and 1,None)
            if nul: q+=blank
            assert hd+len(q)<=len(b),n;b[hd:hd+len(q)]=q;O[n]=bytes(b)
            if x=='T':
                m='DATA/PROF/T%s_I'%c;I=bytearray(get(m))
                for i in range(len(I)//4):
                    if i in NI: struct.pack_into('<2H',I,4*i,*NI[i])
                O[m]=bytes(I)
    def rows(b,o,s):
        for i in range(s//33):
            t=z(bytes(b[o+33*i:o+33*i+33])+b'\0',0)
            try: t=t.decode('cp932')
            except UnicodeDecodeError: REP.append(('이름표 깨짐',i,t));continue
            v=N2.get(nz(t))
            if v: b[o+33*i:o+33*i+33]=name33(v,t).ljust(33,b'\0')
            elif jp(t): REP.append(('이름표 없음',t))
    P=bytearray(get('DATA/PROF/NAME.PKD'));H=struct.unpack_from('<9I',P,4)
    for i in range(4): rows(P,H[1+2*i],H[2+2*i])
    O['DATA/PROF/NAME.PKD']=bytes(P)
    for m,k in zip(('MSNAME','WSNAME','SPNAME','CHNAME'),range(4)):
        n='DATA/PROF/%s.BIN'%m;b=bytearray(get(n));rows(b,0,H[2+2*k]);O[n]=bytes(b)
def mission(O):
    n='DATA/1/ETC/MISSION.BIN';t=get(n).rstrip(b'\0\xff').decode('cp932');D=dict(rd('mission'));o=[]
    for l in t.split('\r\n'):
        m=re.match('(?:[０-９]．|　　)',l);p=m.group() if m else '';v=D.get(l[len(p):])
        if v is None and jp(l): REP.append(('조건',l))
        o.append(l.encode('cp932') if v is None else p.encode('cp932')+enc(v))
    r=fit(n,b'\r\n'.join(o))
    if r: O[n]=r
def names(O):
    n='DATA/PARA/PARA.PKD';b,S=para();b=bytearray(b);miss=set()
    def put(a):
        s=nz(dec14(b[a:a+20]) or '')
        if not jp(s): return
        v=N2.get(s)
        if not v: miss.add(s);return
        if len(v)>14: v=v.replace(' ','')
        if len(v)>14: REP.append(('이름 김',s,v));v=v[:14]
        b[a:a+20]=struct.pack('<10H',*enc10(ix(v),10))
    for k,w in REC.items():
        o,s=S[k]
        for i in range(s//w):
            put(o+i*w)
            if k==21: put(o+i*w+20)
    D={int(a):v for a,v in rd('items')};o,s=S[21]
    for i in range(s//92):
        a=o+92*i;d=struct.unpack_from('<24H',b,a+40)
        L=wcell(D[i],13) if i in D else ['없음'] if ''.join(T[v] for v in d[:2])=='ナシ' else None
        if L is None:
            if any(d): miss.add(i)
            continue
        if len(L)>2 or len(L)>1 and len(L[1])>11: REP.append(('설명 김',i,L))
        v=[]
        for l in (L+[''])[:2]: v+=(ix(l)+[0]*13)[:13]
        struct.pack_into('<24H',b,a+40,*v[:24])   # 뒤 두 칸은 가격
    if miss: REP.append(('이름 미번역',len(miss),list(miss)[:30]))
    O[n]=bytes(b)
def build():
    O={};serif(O);prof(O);mission(O);names(O);O.update(fonts());return O
if __name__=='__main__':
    O=build();print(len(O),len(FILES));c=collections.Counter()
    for x in REP:
        c[x[0]]+=1
        if c[x[0]]<=8: print(str(x)[:300])
    print(c)
    b=O['DATA/PROF/TM_H'];print([struct.unpack_from('<I',b,8*k)[0] for k in range(45)])
