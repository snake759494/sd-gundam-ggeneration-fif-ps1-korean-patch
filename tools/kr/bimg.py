"""그림 속 글자 한글화: build() → {파일: 바이트}"""
from gt import *
import glob,os,struct
from disc import get,F as FI,R as ROOT
import tv,tim
REP=[]
STAGE=['자쿠라는 이름의 MS','양산형의 공포','비경이라 불린 외딴섬','자비 가문, 최후의 싸움','핵의 폭풍 자브로 공방전','전율! 우주를 달리는 거대한 빛','제7차 우주전쟁 최후의 날','궁극의 공연! 숙명의 전사들','악몽 재래! 되살아난 데빌 건담','행성 하로하로 대진격!']
def save(b,t,a,raw): tim.put(b,t,np.asarray(a).tolist()); b[:4]=raw[:4]; return bytes(b)
def compose(b,t,text,f,h,maxw,sl,mode,k=0):
    R=ramp(b,t,k); n=len(R); top=R.max()
    c,s,m=cov(text,f,h,maxw,sl,1.0 if mode else 0)
    if mode=='dark':      # 속은 검정(1), 테두리만 밝음
        L=np.clip(s-c*1.15,0,1)*top*1.0; q=quant(L,R,[0]+list(range(2,n))); q[(c>.45)&(L<top*.3)]=1; q[(q==0)&(c>.2)]=1; return q,m
    if mode: L=np.maximum(np.clip(c*1.1,0,1)*top,s*top*mode)
    else: L=np.clip(c*1.12,0,1)*top
    q=quant(L,R,range(n)); q[L<R[1]*.5]=0; return q,m
EMB={23:('네오 재팬 대표','도몬 카슈'),45:('','데빌 건담 군단'),46:('','네오 재팬'),47:('네오 아메리카 대표','치보데 크로켓'),48:('네오 차이나 대표','사이 사이시'),49:('네오 프랑스 대표','죠르쥬 드 샌드'),50:('네오 러시아 대표','아르고 걸스키'),51:('네오 독일 대표','슈발츠 브루더'),52:('네오 스웨덴 대표','알렌비 비어즐리'),53:('마스터 아시아','동방불패'),57:('전국 모델러 챔피언','쿄다 시로'),58:('전미 모델러 챔피언','사키 타케다'),107:('','건담 파이터'),108:('셔플 동맹','블랙 조커'),109:('셔플 동맹','잭 인 다이아'),110:('셔플 동맹','클럽 에이스'),111:('셔플 동맹','퀸 더 스페이드'),164:('','여란')}
def emblem(R):
    """전투 시범의 이름 띠: 검은 몸통 + 오른쪽·아래 밝은 테두리. 번호 = 밑번호~+15(어두움→밝음)"""
    for i,(sub,name) in EMB.items():
        n='DATA/1/EMBLEM/EB%03d.TIM'%i; raw=get(n); b=load(n); t=tim.scan(b)[0]; a=np.array(tim.idx(b,t))
        z={45:80,52:160,53:64,57:144,58:144}.get(i,128); r=a[176:232,96:256]; k=(r>=z)&(r<z+16)
        if i==23: k|=(r>0)&(np.arange(160)>2)[None]&(np.arange(56)>3)[:,None]
        y,x=np.nonzero(k); nx=x[y>=20]; X0,X1=96+nx.min(),97+nx.max(); r[k]=0
        def put(text,x0,x1,y0,h,f,wmax):
            c=cov(text,f,h)[0][4:-4]; w=c.shape[1]
            m=np.zeros((h+2,w+2),bool); m[1:-1,1:-1]=c>.5
            L=lambda dy,dx: np.roll(np.roll(m,dy,0),dx,1)&~m
            q=np.zeros(m.shape,int); q[L(-1,0)|L(0,-1)]=z+3; q[L(1,1)]=z+11; q[L(1,0)]=z+13; q[L(0,1)]=z+15; q[m]=z
            paste(a,q,(x0+x1)/2,y0-1)
        if i==164: X0-=8; X1+=8
        put(name,X0,X1,198,29,'SB',20)
        if sub:
            ys=np.nonzero(k[:19])[1]; put('· '+sub+' ·',96+ys.min(),97+ys.max(),184,11,'B',11)
        R[n]=save(b,t,a,raw)
def st(out,lv,lo=.28,so=.4,gain=1.15):
    """테두리 번호 out, 안쪽 번호 lv(어두움→밝음)"""
    def g(c,s,m):
        q=np.zeros(c.shape,int)
        if out is not None: q[s>so]=out
        k=c>lo; v=np.clip((c*gain-lo)/(1-lo),0,.999); q[k]=np.array(lv)[(v[k]*len(lv)).astype(int)]; return q
    return g
def grad(out,rows,lo=.45,so=.4):
    """줄마다 색이 다른 그러데이션"""
    def g(c,s,m):
        q=np.zeros(c.shape,int); q[s>so]=out; H=c.shape[0]
        for y in range(H):
            v=rows[max(0,min(len(rows)-1,round((y-m)*len(rows)/(H-8))))]; q[y][c[y]>lo]=v
        return q
    return g
def word(a,box,text,f,h,sty,slant=0,stroke=1.0,cell=True,align='c',dy=0,clear=0,track=0,shadow=None):
    """box=(x0,y0,x1,y1)를 지우고 글자를 그림. cell=True면 글자마다 같은 폭의 칸 가운데에"""
    x0,y0,x1,y1=box
    if cell and len(text)>1 and '_' not in text: cell=False
    if clear is not None: a[y0:y1,x0:x1]=clear
    top=y0+(y1-y0-h)//2+dy; T=list(text) if cell else [text]; n=len(T); W=(x1-x0)/n; sub=a[y0:y1,x0:x1]
    for i,ch in enumerate(T):
        if ch in ' _': continue
        if f=='G11':
            c=np.zeros((h+8,0))
            for z in ch: c=np.hstack([c,np.vstack([np.zeros((4,gw(z))),g11(z),np.zeros((h-7,gw(z)))])]) if z!=' ' else np.hstack([c,np.zeros((h+8,4))])
            s=c; m=4
        else: c,s,m=cov(ch,f,h,int(W) if cell else x1-x0,slant,stroke,track,1.16 if cell and h<20 else 1.0)
        q=sty(c,s,m); w=q.shape[1]
        cx=(i+.5)*W if align=='c' or cell else (x1-x0-w/2 if align=='r' else w/2)
        x=max(0,min(x1-x0-w,round(cx-w/2)))
        for j in range(q.shape[0]):
            y=top-m+j-y0
            if 0<=y<y1-y0:
                r=sub[y,x:x+w]; k=q[j]>0; r[k]=q[j][k]
def edit(R,n,fn,k=0):
    raw=R.get(n) or get(n)
    g=tv.get; tv.get=lambda z:raw; b=load(n); tv.get=g
    t=tim.scan(b)[k]; a=np.array(tim.idx(b,t)); fn(a,b,t); tim.put(b,t,a.tolist())
    for p in b.M: b[p]=0
    R[n]=bytes(b)
L5=st(1,[2,3,4,5])
def cursor(a,b,t):
    def row(y,W):
        for x0,x1,s in W: word(a,(x0,y,x1,y+16),s,'B',13,L5)
    P=[(i*32,i*32+32) for i in range(8)]; w=lambda s:[(*P[i],z) for i,z in enumerate(s.split())]
    row(160,w('반격 방어 회피 착수 지원')+[(160,200,'본거지'),(200,232,'접근')])
    row(176,w('이동 공격 출격 상승 하강 부상 잠수')); row(192,w('접속 폭발 안쪽 앞쪽 더미 확정')+[(192,232,'발사상승')])
    row(208,w('분리 수리 변형 회수 살포')+[(160,200,'교란막'),(200,232,'돌입')]); row(224,w('발사 보급 강하 출항 입항')+[(160,200,'리프트'),(200,232,'탑승')])
    row(240,w('귀함 격납 명령 부유 착지 버그 이탈'))
    word(a,(224,32,256,48),'단기','B',13,L5)
    G=grad(15,[14,13,13,12,12,11,11,10,10,9,9]); word(a,(176,98,207,112),'혼란','B',11,G); word(a,(208,98,252,112),'초강기','B',11,G)
    word(a,(118,120,151,148),'개','E',21,grad(1,[2,2,3,3,4,5,5,6,6,8,8,7,7,6,5,5,4,4,3,3,2]),.2)
def mfa(a,b,t):
    F=st(None,list(range(2,16)),.08,gain=1.05)
    for y,x,s in ((0,0,'점령'),(0,2,'본거지'),(40,0,'전멸')): word(a,(x*40,y,x*40+len(s)*40,y+40),s,'E',34,F,stroke=0)
    for y,s in ((80,'상승하강부잠수발사승'),(104,'구조포획돌입출항귀함'),(128,'격납설치충낙_회복중')):
        for i,c in enumerate(s):
            if c!='_': word(a,(i*24,y,i*24+24,y+24),c,'B',20,F,stroke=0)
def mfb(a,b,t):
    F=st(None,list(range(2,16)),.08,gain=1.05)
    for y,s in ((0,'임무달성'),(40,'종전협정')):
        word(a,(0,y,160,y+40),s,'E',34,F,stroke=0)
def sucmd(a,b,t):
    for y,s in enumerate('편성 해산 생산 해체/만능 우주 비행 지상/수상 수중 개발 개조/교환 대기 확보 해제/배치 등록 배치 해제/발진 등록 발진 해제/강화 등록 삭제 설계/이름 변경 이동 변형'.split('/')):
        for i,w in enumerate(s.split()): word(a,(i*32,y*16,i*32+32,y*16+16),w,'B',13,L5)
    word(a,(94,128,128,144),'편성','B',13,L5); a[144:160,0:128]=0; word(a,(0,144,56,160),'렌탈','B',13,L5,cell=False); word(a,(56,144,128,160),'코드 입력','B',13,L5,cell=False)
    word(a,(24,160,57,176),'구입','B',13,L5); word(a,(88,160,122,176),'매각','B',13,L5); word(a,(65,176,121,192),'서포트','B',13,L5,cell=False); word(a,(32,192,64,208),'편성','B',13,L5)
def stgclr(a,b,t):
    for y,s in ((112,'적군전멸'),(128,'적본거지점령'),(144,'임무달성')):
        a[y:y+16,0:90]=0; word(a,(0,y,len(s)*15,y+16),s,'B',13,L5)
L7=st(1,[3,4,5,6,7])
def taisen(a,b,t):
    S=st(1,[4,6,9,12,14,15],.2)
    for x0,x1,s in ((66,93,'점령'),(99,126,'격추'),(129,191,'서바이벌')): word(a,(x0,80,x1,96),s,'E',12,S,.2,cell=False)
    def sm(c,s,m): q=np.zeros(c.shape,int); k=c>.5; q[1:][k[:-1]]=2; q[k]=1; return q
    for y,s in ((96,'생존'),(108,'본거지 함락'),(120,'전멸'),(132,'종전협정')):
        word(a,(64,y,125,y+12),s,'G11',11,sm,stroke=0,cell=False,align='r')
    word(a,(0,176,46,192),'격파수','X11',13,L7); word(a,(0,192,72,208),'파이트 기간','X11',13,L7,cell=False,align='l'); word(a,(0,208,31,224),'상금','X11',13,L7); word(a,(32,208,63,224),'상품','X11',13,L7)
def gfend(a,b,t):
    word(a,(14,49,62,64),'격파수','X11',13,L7); word(a,(64,49,95,64),'상금','X11',13,L7); word(a,(96,49,128,64),'상품','X11',13,L7); word(a,(14,65,88,81),'파이트 기간','X11',13,L7,cell=False,align='l')
def kitei(a,b,t):
    P=np.array([tim.rgb(v) for v in tim.pal(b,t)],float)
    def S(c,s,m):
        c=np.clip(c*1.2,0,1); r=np.zeros_like(c); r[:,1:]=c[:,:-1]; r[1:]=np.minimum(r[1:],1); y=c
        rgb=np.stack([c*250,y*190,c*0],-1); q=1+((rgb[...,None,:]-P[1:])**2).sum(-1).argmin(-1); q[c<.18]=0; return q
    a[:]=0
    for i in range(7): word(a,(3,2+i*36//2,60,20+i*36//2),'제%d조,'%(i+1),'X11',14,S,stroke=0,cell=False,align='l',clear=None)
    word(a,(60,1,200,30),'건담 파이트','SE',19,S,.1,0,cell=False,align='l',clear=None); word(a,(60,31,250,60),'국제조약 7개조','SE',22,S,.1,0,cell=False,align='l',clear=None)
    for i,s in enumerate(('11턴 동안 10기의 적과 서바이벌하라.','대표는 소유한 유닛 1기만으로 한다.','대표는 아군 캐릭터 1명만으로 한다.','자신의 유닛이 파괴된 자는 실격된다.','적을 격파할 때마다 유닛은 응급 수리된다.','1회의 전투는 1대1을 원칙으로 한다.','대량살육병기는 사용을 금지한다.')):
        y=131+i*35//2; word(a,(3,y,254,y+18),s,'X11',14,S,stroke=0,cell=False,align='l',clear=None)
def rank2(a,b,t):
    a[:]=0; S=st(1,[4,7,10,14,15],.3); word(a,(0,2,80,103),'종','X14',14,S,dy=40,clear=None); word(a,(0,105,80,206),'극','X14',14,S,dy=-40,clear=None)
def f2(W):
    def fn(a,b,t):
        S=st(None,[12,11,9,7,5,3,2],.15,gain=1.2)
        for x0,x1,y,s in W:
            q=a[y:y+14,x0:x1]; xs=np.nonzero((q>0).any(0))[0]; e=xs[0]
            for x in xs:
                if x-e>24: break
                e=x
            a[y:y+14,x0:x1]=0; word(a,(x0,y,x0+max(e+1-xs[0],0)+xs[0],y+14),s,'E',12,S,stroke=0,cell=False,track=1)
    return fn
F2={0:[(0,95,17,'MS개발/개조'),(96,199,17,'그룹 편성'),(0,95,33,'스테이지 MAP'),(96,199,33,'테크니컬 설정')],1:[(0,199,17,'플레이어 그룹'),(0,103,33,'게스트 그룹'),(104,199,33,'포획 리스트')],
2:[(0,119,17,'포획 유닛 정산'),(119,199,17,'지원병 등록'),(0,127,33,'ACE 유닛 등록'),(128,199,33,'MS 설계')],3:[(0,95,17,'시스템 설정'),(96,199,17,'플레이어 설정'),(0,199,33,'스테이지 MAP')],
4:[(0,95,17,'작전 선택'),(96,199,17,'플레이어 설정'),(0,199,33,'스테이지 MAP')],5:[(0,95,17,'대표 선발'),(96,199,17,'초기 배치'),(0,95,33,'스테이지 MAP'),(96,190,33,'COM군 선택'),(191,255,33,'시합 개시')]}
def f2m(a,b,t):
    G=['###..#....#...#.','..#..#..#####.#.','.#...##..#.#..##','#....#...###..#.','.####.....#...#.','#....#..#####.#.','.####.........#.']
    a[56:65,168:186]=0; m=np.zeros((9,18),bool)
    for y,r in enumerate(G):
        for x,c in enumerate(r): m[y+1,x+1]=c=='#'
    o=np.zeros_like(m); 
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(m,dy,0),dx,1)
    q=np.where(o,8,0)
    for y,v in enumerate([9,9,10,11,11,11,10,9,9]): q[y][m[y]]=v
    a[56:65,168:186]=q
def susub(a,b,t):
    for i,(y,w) in enumerate(((24,'발진불가'),(48,'발진중'),(72,'발진등록'),(96,'대기중'))):
        R=np.array([sum(tim.rgb(v))/3 for v in tim.pal(b,t,10+i)]); u=np.arange(1,14); a[y+3:y+17,170:240]=a[y+3:y+17,170:171]
        c,_,m=cov(w,'E',13,70,0,0,2); x=204-c.shape[1]//2; q=a[y+4-m:y+4-m+c.shape[0],x:x+c.shape[1]]; k=c>.12
        L=R[q]*(1-c)+R[u].min()*c; q[k]=u[np.abs(L[...,None]-R[u]).argmin(-1)][k]
def endf(a,b,t):
    a[2:30]=0; S=lambda c,s,m: np.where(c>.5,11,0)
    word(a,(0,3,96,15),'제작','G11',11,S,stroke=0,cell=False); word(a,(0,17,96,29),'주식회사 반다이','G11',11,S,stroke=0,cell=False)
def rule(L,th=165):
    def fn(a,b,t):
        import cv2
        P=np.array([tim.rgb(v) for v in tim.pal(b,t)],np.uint8); V=np.array(tim.pal(b,t)); im=P[a]; lo=im.min(-1); M=np.zeros(a.shape,np.uint8)
        for x0,y0,x1,y1,*_ in L:
            z=lo[y0:y1,x0:x1]; k=(z>th).astype(np.uint8); k=cv2.dilate(k,np.ones((3,3),np.uint8))&(z>th*.45); M[y0:y1,x0:x1]|=cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))
        bg=cv2.inpaint(im,M,3,cv2.INPAINT_TELEA).astype(float); C=np.zeros(a.shape); D=np.zeros(a.shape)
        z=min((pick(w,14,306-xx) for *_,s in L for xx,w in s),key=lambda k:GM[k][2])
        for x0,y0,x1,y1,x,y,s in L:
            for j,(xx,w) in enumerate(s):
                c,st_,m=cov(w,z,14,306-xx,0,.8); yy=y+17*j-m; h,ww=c.shape; C[yy:yy+h,xx:xx+ww]=np.maximum(C[yy:yy+h,xx:xx+ww],c); D[yy:yy+h,xx:xx+ww]=np.maximum(D[yy:yy+h,xx:xx+ww],st_)
        C=np.clip(C*1.15,0,1)[...,None]; D=D[...,None]*.6; o=bg*(1-D)*(1-C)+250*C; ch=(M>0)|(C[...,0]>.02)|(D[...,0]>.02); ok=V!=0
        for y,x in zip(*np.nonzero(ch)):
            d=((P.astype(float)-o[y,x])**2).sum(1); d[~ok]=1e9; a[y,x]=d.argmin()
    return fn
BM=[(12,64,312,100,16,68,[(16,'Ⅰ. 아군 이외의 적 세력을 전멸시키거나'),(37,'본거지를 제압하라!')]),(12,112,312,149,16,116,[(16,'Ⅱ. 턴 리밋에 의한 결판은'),(37,'그 시점의 세력으로 판정된다.')])]
MN=[(12,65,312,84,16,68,[(16,'Ⅰ. 아군의 작전 내용을 최우선으로 하라.')]),(12,104,314,123,16,107,[(16,'Ⅱ. 작전 목표 이외의 적 전멸은 작전 실패가 된다.')]),(10,142,314,181,16,145,[(12,'Ⅲ. 어느 군이든 작전 목표를 달성하면'),(37,'그 시점에 종료된다.')])]
def over(a,b,t,x1,y,text,f='E',h=17,align='r'):
    """그림 위에 동영상 자막처럼 작은 글자(흰 글자+어두운 테두리)를 팔레트 최근접색으로 얹음"""
    P=np.array([tim.rgb(v) for v in tim.pal(b,t)],float); V=np.array(tim.pal(b,t)); c,s,m=cov(text,f,h,400,0,1.6,1)
    hh,w=c.shape; x=x1-w if align=='r' else x1-w//2; q=a[y-m:y-m+hh,x:x+w]; o=P[q]*(1-s[...,None]*.9)*(1-c[...,None])+248*c[...,None]
    d=((o[:,:,None]-P)**2).sum(-1); d[:,:,V==0]=1e9; n=d.argmin(-1); k=s>.03; q[k]=n[k]
def bwn(a,b,t):
    S=st(10,[11,12,13,14,15],.25,.3)
    for x0,x1,y,s in ((30,112,88,'빔 코팅'),(30,112,104,'빔 교란막'),(30,112,121,'플라네이트-D'),(178,249,170,'소닉 실드')): word(a,(x0,y,x1,y+(17 if y==104 else 16)),s,'X11',14,S,cell=False,align='r')
    word(a,(222,154,248,170),'망토','X11',14,S,cell=False,align='l')
def ttl(a,b,t):
    def S(c,s,m):
        q=np.zeros(c.shape,int); k=s>.35; q[k]=2; q[1:,1:][k[:-1,:-1]&(q[1:,1:]==0)]=2; L=np.clip(c*1.15,0,1); z=c>.2; q[z]=(2+L[z]*13).round().astype(int); return q
    word(a,(0,146,118,168),'흑역사 열람','E',17,S,.2,cell=False,align='l')
def asia(R):
    """EV_10_2: 東西南北 조각마다 귀퉁이에 작은 한글"""
    def fn(a,b,t):
        P=[tim.rgb(v) for v in tim.pal(b,t)]; v=max(range(16),key=lambda i:P[i][0]-P[i][2]); o=min(range(1,16),key=lambda i:sum(P[i]))
        for g,x,y in (('동',236,85),('서',5,176),('남',91,170),('북',236,176)):
            c,st,m=cov(g,'SE',13,None,0,1.2); q=np.zeros(c.shape,int); q[st>.4]=o; q[c>.45]=v; h,w=q.shape; r=a[y:y+h,x:x+w]; q=q[:r.shape[0],:r.shape[1]]; r[q>0]=q[q>0]
    edit(R,'DATA/1/MAPSUB/EV_10_2.TIM',fn,0)

import mfont
def g11(c):
    """갈무리11 글자: 한글은 11칸, 나머지는 제 폭+1"""
    if '가'<=c<='힣': return mfont.cell(c)
    w=gw(c);c=chr(ord(c)-0xfee0) if '！'<=c<='～' else c;a=mfont.bits(c,mfont.G11)[0];y=mfont.FR[id(mfont.G11)][2];x=mfont.bits(c,mfont.G11)[1];o=a[y:y+11,x:x+w];q=np.zeros((11,w),bool);q[:,:o.shape[1]]=o;return q
mfont.cell('가')
def gw(c):
    if '가'<=c<='힣' or c==' ': return 11
    c=chr(ord(c)-0xfee0) if '！'<=c<='～' else c;_,x0,x1,_,_=mfont.bits(c,mfont.G11);return min(12,x1-x0+2)
def pix(text,f='Galmuri11.ttf',z=12):
    """늘리지 않은 갈무리 글줄 (참/거짓)"""
    im=Image.new('1',(400,24));d=ImageDraw.Draw(im);d.fontmode='1';d.text((4,4),text,font=ImageFont.truetype(ROOT+'/tools/'+f,z),fill=1);a=np.array(im);y,x=np.nonzero(a);return a[y.min():y.max()+1,x.min():x.max()+1]
def ring(m,p=1):
    o=np.pad(m,p);r=o.copy()
    for dy in range(-p,p+1):
        for dx in range(-p,p+1): r|=np.roll(np.roll(o,dy,0),dx,1)
    return np.pad(m,p),r
def staffcell(q,g,n,k):
    """12×12 칸에 흰 글자와 검은 테두리"""
    h,w=g.shape;x=(12-w)//2;m=np.zeros((14,14),bool);m[2:2+h,1+x:1+x+w]=g;r=m.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): r|=np.roll(np.roll(m,dy,0),dx,1)
    q[r[1:13,1:13]]=1;q[m[1:13,1:13]]=15 if 'TIM' in n else 14
def mei(a,b,t):
    S=st(None,[6,5,4,3,2,1],.12,gain=1.25);a[:176]=0
    for i,s in enumerate('슈퍼 챌린지 모드/배틀 매치 셀렉션/건담 파이트 EX/커스터마이즈 룸/퍼펙트 프로필/CG 갤러리/배틀 시뮬레이터/MAP병기 데모/2D 시추에이션 데모/무비 컬렉션/옵션'.split('/')):
        word(a,(0,i*16,128,i*16+16),s,'E',12,S,stroke=0,cell=False)
EVE=['가르마 특공/람바 랄 특공/자브로에 지다/공포! 기동 빅잠/빛나는 우주/라스트 슈팅/재회/결단/두 개의 EXAM/건담 강탈/격돌 전역/마우아의 최후/영원한 포우/생명, 지다/우주를 달리다/ALICE의 각성/전우라는 것/플과 플 투/하만 님, 만세/화려하게 지다/전사 다시'.split('/'),'두 사람의 율동/세실리와 시북/요화 지다/포인트 카사렐리아/슈라크대의 방벽/증오가 부르는 대결/폭열! 셔플 동맹권/석파! 러브러브 천경권/정의의 대립/나는 뉴타입이다/내가 바로잡겠다/유혈의 시나리오'.split('/')]
def eve(a,b,t):
    for c,L in enumerate(EVE):
        x0=c*120;a[:len(L)*12,x0:256 if c else 120]=0
        for i,s in enumerate(L):
            m=line(s);h,w=m.shape;assert w<=(136 if c else 119),(s,w);q=a[i*12:i*12+12,x0:x0+w+1]
            z=np.zeros((13,w+1),bool);z[1:h+1,1:w+1]=m;q[z[:12]]=2;q[:h,:w][m]=1
def line(s):
    """한글은 11칸, 빈칸은 4칸으로 이은 줄(높이 11)"""
    return np.hstack([g11(c) if c!=' ' else np.zeros((11,4),bool) for c in s])
def tip(a,b,t):
    S=st(1,[3,4,5,6,7],.25,.35)
    for i,s in enumerate(STAGE): a[16+i*16:32+i*16]=0;word(a,(2,16+i*16,254,32+i*16),s,'SE',14,S,cell=False,align='l')
def stage(k):
    def fn(a,b,t):
        a[33:]=0;q,m=compose(b,t,STAGE[k],'SE',19,236,0,0);r=np.nonzero(a.any(1))[0];paste(a,q,128,36-m)
    return fn
def photo(L,th=105,grow=1):
    """배경 위의 글자를 지우고(주변색으로 메움) 다시 그림. L: (지울 상자, 글자 왼쪽 x, 글자 윗줄 y, 글, 글꼴, 높이, 색, 테두리)"""
    def fn(a,b,t):
        import cv2
        V=np.array(tim.pal(b,t));P=np.array([tim.rgb(v) for v in V],np.uint8);im=P[a];M=np.zeros(a.shape,np.uint8)
        for (x0,y0,x1,y1),*_ in L:
            z=im[y0:y1,x0:x1].astype(int).max(-1);k=(z>th).astype(np.uint8);M[y0:y1,x0:x1]|=cv2.dilate(k,np.ones((3,3),np.uint8),iterations=grow)
        o=cv2.inpaint(im,M,3,cv2.INPAINT_TELEA).astype(float);ch=M>0
        for _,x,y,s,f,h,col,e in L:
            if f=='G7': g=pix(s,'Galmuri7.ttf',8).astype(float);c=g;z=np.zeros_like(g);z[1:,1:]=g[:-1,:-1];m=0
            else: c,z,m=cov(s,f,h,310-x,0,1.0);c=np.clip(c*1.15,0,1)
            hh,w=c.shape;q=o[y-m:y-m+hh,x:x+w];q[:]=q*(1-z[...,None]*e)*(1-c[...,None])+np.array(col,float)*c[...,None];ch[y-m:y-m+hh,x:x+w]|=(c>.02)|(z>.05)
        for y,x in zip(*np.nonzero(ch)):
            d=((P.astype(float)-o[y,x])**2).sum(1);d[V==0]=1e9;a[y,x]=d.argmin()
    return fn
BG=[((49,141+i*9,163,150+i*9),50,142+i*9,s,'G7',8,(214,214,214),.6) for i,s in enumerate(STAGE)]
BG2=[((170,160,204,176),173,162,'상금','SE',14,(206,140,16),.7),((170,184,242,198),173,184,'턴 리밋','SE',14,(206,24,16),.7),((170,206,216,221),173,207,'적 세력','SE',14,(0,120,164),.7)]
SCR=[(8,62,318,206,16,73,[(16,"Ⅰ. 아군 최강의 1개 그룹으로"),(37,"턴 리밋 안에 적 세력을 전멸시켜라!")]),(8,62,318,206,16,116,[(16,"Ⅱ. 턴 리밋을 넘긴 경우에는"),(37,"그 시점에 아군의 패배가 된다.")]),(8,62,318,206,16,158,[(12,"Ⅲ. 더 짧은 턴에 승리를 거두면"),(37,"고액의 상금이 수여된다.")])]
def ppro(a,b,t):
    S=st(1,[10,12,13,14,15],.25,.35)
    for y0,s in ((0,'개발 리스트'),(24,'설계 리스트')):
        g=a[y0+20,160:256].copy();a[y0:y0+24,160:256]=0
        for i in range(96):
            x=160+i
            if x>254: break
            top=17 if x<198 else max(9,17-(x-198)) if x<206 else 9
            if x in(160,254): a[y0+top+1:y0+23,x]=1;continue
            a[y0+top,x]=1;a[y0+23,x]=1;v=int(g[i]) or 1
            for y in range(top+1,23): a[y0+y,x]=min(v,2 if y==top+1 else 5 if y in(top+2,22) else v)
        word(a,(160,y0+1,250,y0+18),s,'E',15,S,.2,cell=False,clear=None)
    old=a[74:94,48:242].copy();a[74:94,48:242]=0
    for x0,x1,s in ((49,95,'전함'),(96,160,'서포트'),(161,241,'캐릭터')):
        r=old[:,x0-48:x1-48];word(a,(x0,74,x1,94),s,'E',16,auto(r),.2,cell=False)
    k=st(1,[2,3,4,5,6,10,11,13],.25,.35);a[130:143,59:103]=4;word(a,(59,129,103,144),'미등록','E',12,k,.1,cell=False,clear=None);word(a,(120,129,168,144),'미등록','E',12,k,.1,cell=False)
def auto(r):
    """원본에 쓰인 색 번호(테두리 1 제외)를 어두움→밝음 순으로"""
    v,n=np.unique(r[r>1],return_counts=True);v=v[n>n.sum()*.03];return st(1,sorted(int(i) for i in v),.25,.35)
def kana(a,b,t):
    from bdata import KO
    a[:47,:240]=0
    for i,c in enumerate(KO): word(a,(i%15*16,i//15*16,i%15*16+16,16+i//15*16),c,'B',12,L5)
def mapw(a,b,t):
    y0,x0,y1,x1=16,141,45,179;o=a.copy();src=o[47:76,96:134];r=a[y0:y1,x0:x1];r[:]=1
    tex=np.where(src>=9,src,15)
    for i,c in enumerate('병기'):
        z=mask(c,'X14')[4:18]>0;Y,X=slice(7,21),slice(4+i*15,18+i*15);r[Y,X][z]=tex[Y,X][z]
SRS=[['기동전사 건담','주머니 속의 전쟁','제08MS소대','스타더스트 메모리','더 블루 데스티니','Z건담','콜로니가 떨어진 땅에서','건담 센티넬'],['건담 ZZ','건담 F90','더블 페이크','실루엣 포뮬러 91','역습의 샤아','건담 F91','섬광의 하사웨이','크로스본 건담'],['V건담','G-UNIT','G세이비어','엔드리스 왈츠','G건담','건담 X','신기동전기 W','턴에이 건담']]
def srs(k):
    def fn(a,b,t):
        for i,s in enumerate(SRS[k]):
            x0,y0=i%2*88,i//2*56;p=i//2+i%2*4;q=a[y0:y0+56,x0:x0+88];P=np.array([sum(tim.rgb(v)) for v in tim.pal(b,t,p)]);Z=np.array(tim.pal(b,t,p));z=q[0,0];ys=np.nonzero((q!=z).any(1))[0];g=pix(s,'Galmuri9.ttf',10) if len(s)<10 else pix(s,'Galmuri7.ttf',8);m,r=ring(g);h,w=m.shape
            if w>88: REP.append(('로고 이름 넘침',s,w));continue
            P[Z==0]=300;P[z]=300;v=int(P.argmax());free=[j for j in range(1,16) if j not in q]
            if P[v]<520 and free:       # 밝은 색이 없으면 안 쓰는 팔레트 칸을 흰색으로
                v=free[-1];struct.pack_into('<H',b,t['clut'][0]+(p*16+v)*2,0x739c);P[v]=600
            u=int(P.argmin());y=min(ys.max()+2,56-h);x=(88-w)//2;c=q[y:y+h,x:x+w];c[r]=u;c[m]=v
    return fn
def folder(a,b,t):
    """무비 컬렉션 「디스크가 필요합니다」 안내 세 개 (색 1=테두리, 15=글자)"""
    for i,n in enumerate(('',' 제로',' F')):
        y=32+24*i;a[y-2:y+20,100:216]=0
        for j,l in enumerate(('G제네레이션'+n+'의','디스크가 필요합니다.')):
            m,r=ring(pix(l,'Galmuri9.ttf',10));h,w=m.shape;x=160-w//2;c=a[y-1+10*j:y-1+10*j+h,x:x+w];c[r&(c!=15)]=1;c[m]=15
def etc(R):
    asia(R);e='DATA/1/ETC/';P='DATA/4/PROFILE/PPRO_';X='DATA/1/END_XX/'
    J=[('DATA/1/MOVCOL/FOLDER.TIM',folder,0),('DATA/1/MAPSYS/CURSOR.TIM',cursor,0),('DATA/1/MAPSYS/M_FONT_A.TIM',mfa,0),('DATA/1/MAPSYS/M_FONT_B.TIM',mfb,0),('DATA/5/ETC/SU_CMD.TIM',sucmd,0),('DATA/5/ETC/SU_SUB.TIM',susub,0),(e+'STGCLR.TIM',stgclr,0),(e+'TAISEN_F.TIM',taisen,0),(e+'GF_KITEI.TIM',kitei,0),(e+'GF_RANK2.TIM',rank2,0),(e+'GF_END.TIM',gfend,0),
      ('DATA/1/FONT/FONT2.TIM',f2m,0),*(('DATA/1/FONT/FONT2_P%d.TIM'%k,f2(v),0) for k,v in F2.items()),('DATA/5/TAISEN/BM_LOAD.TIM',rule(BM,105),0),('DATA/5/TAISEN/_MN_LOAD.TIM',rule(MN),0),('DATA/1/SC/SC_LOAD.TIM',rule(SCR,120),0),('DATA/1/BTLWIN/BWN_TIM.PKD',bwn,0),('DATA/1/TITLE/TTL_TIM.PKD',ttl,3),('DATA/1/TITLE/TTL_TIM.PKD',lambda a,b,t:over(a,b,t,314,222,'SD건담 G제네레이션-F','B',10),0),
      ('DATA/1/TITLE/HI_TITLE.TIM',lambda a,b,t:over(a,b,t,628,433,'SD건담 G제네레이션 F.I.F'),0),('DATA/1/TITLE/TITLE.TIM',lambda a,b,t:over(a,b,t,314,222,'SD건담 G제네레이션 F.I.F','B',10),0),
      ('DATA/1/TITLE/MENU_MEI.TIM',mei,0),('DATA/1/TITLE/MENULOGO.PKD',mapw,7),('DATA/1/EB_SEL/EVE_NAME.TIM',eve,0),('DATA/1/SC/SC_TIP00.TIM',tip,0),('DATA/1/SC/SC_BG01.TIM',photo(BG),0),('DATA/1/SC/SC_BG01.TIM',photo(BG2,60),0),(P+'TIM.PKD',ppro,0),(P+'TIM.PKD',kana,1),
      *((P+'SRS.PKD',srs(k),k) for k in(0,1,2)),*((X+'FONT_TIM.PKD',srs(k),k+4) for k in(0,1,2)),*((X+'FONT_T_A.PKD',srs(k),k+4) for k in(0,1,2)),(X+'FONT_TIM.PKD',endf,3),(X+'FONT_T_A.PKD',endf,3),*(('DATA/1/MLOGO/SC_ST_%02d.TIM'%(k+1),stage(k),0) for k in range(10))]
    for n,f,k in J: edit(R,n,f,k)
F2[6]=[(136,255,1,'유닛 커스터마이즈'),(0,190,17,'캐릭터 커스터마이즈'),(0,127,33,'스페셜 팀 데이터'),(128,255,33,'프리미엄 세이브')]
def build():
    R={};emblem(R);etc(R);import staff;big,m=staff.build(R)
    if big: REP.append(('스태프 넘침',big))
    return R
if __name__=='__main__':
    # 미리보기: bimg.py 이름 폭 파일… (work/sheet.py 형식)
    sys.path.insert(0,ROOT+'/work');import sheet
    R=build();print(REP);L=[x for x in sys.argv[3:]] or list(R);x=y=h=0;W=int(sys.argv[2]);P=[]
    for n in L:
        for s,im in sheet.pics(n,R[n]):
            w,H=im.size
            if x+max(w,70)>W: x=0;y+=h+14;h=0
            P.append((x,y,s,im));x+=max(w,70)+4;h=max(h,H)
    o=Image.new('RGB',(W,y+h+14),(60,0,60));d=ImageDraw.Draw(o)
    for x,y,s,im in P: o.paste(im,(x,y+11));d.text((x,y),s,fill=(255,255,0))
    o.save(ROOT+'/work/s/%s.png'%sys.argv[1]);print(o.size)
