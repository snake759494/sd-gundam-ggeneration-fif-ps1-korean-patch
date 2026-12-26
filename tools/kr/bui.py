"""EXE·공용 오버레이의 화면 문자열과 라벨 기록"""
import re,struct,os,glob
from disc import *
from charset import enc,rd
from mfont import ix,font4,MI
from refs import refs
from masm import asm
from ctab import T
import engine,labels
import collections
REP=[]
HARD={'O_PROF'}   # 본문 고정폭 화면: 제자리 기록
hi=lambda a:(a+0x8000)>>16
def room(b,a):
    e=b.index(b'\0',a);n=e
    while n<len(b) and b[n]==0 and n<e+4-(e&3): n+=1
    return bytes(b[a:e]),n-a
def conv(s,o):
    p=b''
    if o[:1].isdigit() and s[:1]==o[:1].decode(): p=o[:1];s=s[1:]
    m=len(s)-len(s.lstrip('_'));s=s[:m]+s[m:].rstrip('_').replace('_',' ') if '？' not in s else s
    return p+enc(s)+b'\0'
POOL=[];PW={}   # EXE 빈 자리 [주소,크기], 써 넣을 내용
def solo(b,h,l):
    """lui(h)로 만든 상위값을 l의 명령만 쓰는지"""
    r=struct.unpack_from('<I',b,h)[0]>>16&31;n=0
    for k in range(h+4,min(len(b)-3,h+400),4):
        v=struct.unpack_from('<I',b,k)[0];op=v>>26;rs=v>>21&31;rt=v>>16&31;rd=v>>11&31
        use=rs==r and op not in(2,3,15) or rt==r and op in(0,4,5,40,41,42,43,46)
        if use and k!=l: return False
        if use: n+=1
        w=rd if op==0 else rt if 8<=op<=15 or 32<=op<=38 else None
        if w==r: return n==1
        if v==0x03e00008: return n==1
    return False
def place(nm,b,D,extra=()):
    """D:{오프셋:문자열}. 제자리에 들어가면 그대로, 모자라면 같은 lui 값이 유지되는 자리로 옮김. 그래도 모자라면 전부 다시 채움"""
    ba=base(nm) if nm!='EXE' else 0x80010000;R=refs(bytes(b),ba,set(D));org=bytes(b)
    X=[(a,s,conv(s,room(org,a)[0]),room(org,a)[1]) for a,s in D.items()]
    for full in (0,1):
        b[:]=org;todo=[];free=[];bad=[];seen={}
        for a,s,q,rm in X:
            if len(q)<=rm and not(full and R[a]): b[a:a+rm]=q.ljust(rm,b'\0');seen.setdefault(q,a);k=(len(q)+3)&~3;free+=[[a+k,rm-k]] if rm-k>=8 and not a&3 else []
            elif R[a]: todo.append((q,a,rm,s));free.append([a,rm])
            else: bad.append(('참조 없음·초과',nm,hex(a),len(q),rm,s))
        free+=[list(x) for x in extra];free.sort();m=[]
        for f in free:
            if m and sum(m[-1])==f[0]: m[-1][1]+=f[1]
            else: m.append(f)
        for a,n in m: b[a:a+n]=b'\0'*n
        def point(a,p):
            for r in R[a]:
                if r[0]=='p': struct.pack_into('<I',b,r[1],ba+p)
                else: struct.pack_into('<H',b,r[2],(ba+p)&0xffff)
        for q,a,rm,s in sorted(todo,key=lambda x:-len(x[0])):
            ln=len(q);ok=all(r[0]=='p' for r in R[a]);same=lambda p,e:ok or hi(ba+p)==hi(ba+a) and hi(ba+e)==hi(ba+a)
            if q in seen and same(seen[q],seen[q]+ln): point(a,seen[q]);continue
            c=[f for f in m if f[1]>=ln and same(f[0],f[0]+ln)]
            if not c: bad.append(('자리 없음',nm,hex(a),ln,rm,s));continue
            f=min(c,key=lambda f:f[1]);p=f[0];b[p:p+ln]=q;seen[q]=p;k=(ln+3)&~3;f[0]+=k;f[1]-=k;point(a,p)
        if not bad: break
    if nm!='EXE':
        rest=[]
        for x in bad:
            a=int(x[2],16);q=next(c[2] for c in X if c[0]==a);k=(len(q)+3)&~3;f=next((f for f in POOL if f[1]>=k),None)
            if x[0]!='자리 없음' or not f or not all(r[0]=='p' or solo(org,r[1],r[2]) for r in R[a]): rest.append(x);continue
            p=f[0];PW[p]=q;f[0]+=k;f[1]-=k
            for r in R[a]:
                if r[0]=='p': struct.pack_into('<I',b,r[1],p)
                else: struct.pack_into('<H',b,r[1],hi(p)&0xffff);struct.pack_into('<H',b,r[2],p&0xffff)
        bad=rest
    else: POOL[:]=[[ba+f[0],f[1]] for f in m if f[1]>=16]
    REP.extend(bad);REP.append(('옮김',nm,len(todo),'/',len(D),'전부' if full else '','남은 자리',sum(max(0,f[1]) for f in m)))
def label(nm,b,off=0):
    D=labels.kr()
    for f,p,n,c,s in labels.items():
        if f!=nm: continue
        v=D.get(s);r=0
        if v is None: v=D.get(s.strip());r=1
        if v is None:
            if s!='P': REP.append(('라벨 없음',nm,s))
            continue
        w=ix(v)
        if r: w=[0]*(n-len(w))+w
        if len(w)>n: REP.append(('라벨 김',nm,hex(p),n,v));w=w[:n]
        if c: struct.pack_into('<H',b,p-2*c-off,len(w))
        struct.pack_into('<%dH'%n,b,p-off,*(w+[0]*(n-len(w))))
    if nm==labels.OBJ[0]:
        for f,p,x,y in labels.objs():
            x,y=[ix(t) for t in D[x+'|'+y].split('|')];r=x+[0]+y;assert len(r)<=38,(x,y);struct.pack_into('<40H',b,p,len(x),len(y),*(r+[0]*(38-len(r))))
KANA='ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをんァアィイゥウェエォオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロワヲンヴ'
def board(b):
    """이름 입력판(0x51f60~0x520ee): 가나 → 이름에 자주 쓰는 한글"""
    P=[a for a in range(0x51f60,0x520ee,2) if (lambda v:v<len(T) and T[v] in KANA)(struct.unpack_from('<H',b,a)[0])]
    c=collections.Counter()
    for l in open(R+'/text/ko/names.txt',encoding='utf8').read().split('\n'):
        for w in set(l): c[w]+=1
    bs='김이박최정강조윤장임한오서신권황안송유홍전고문손양배백허남심노하곽성차주우구민준현지수영호진은혜경미선희재상철동석훈승태원연아빈건담나라마바사자카타파';r=[]
    for w in bs+''.join(x for x,_ in c.most_common()):
        if '가'<=w<='힣' and w in MI and w not in r: r.append(w)
        if len(r)==len(P): break
    for a,w in zip(P,sorted(r)): struct.pack_into('<H',b,a,MI[w])
    REP.append(('입력판',len(P),''.join(sorted(r))))
def build():
    O={}
    src=EXE[0x800:]
    e,end=engine.patch(src);e=bytearray(e);U={n:{int(a,16):s for a,s in rd('ui_'+n)} for n in ('EXE',*OV)}
    off=0x800;D={a-off:s for a,s in U['EXE'].items()};t=(end+3)&~3
    fix={a:s for a,s in D.items() if '？' in s}
    for a,s in fix.items():
        o,rm=room(e,a);q=enc(s)+b'\0';assert len(q)<=rm,(s,len(q),rm);e[a:a+rm]=q.ljust(rm,b'\0');D.pop(a)
    place('EXE',e,D,[(t-0x80010000,0x8001E154-t)]);label('EXE',e,off);O['EXE']=EXE[:0x800]+bytes(e)
    H=engine.HOOK4
    for n in OV:
        b=bytearray(ov(n))
        if n=='O_PROF':
            place(n,b,{a:s for a,s in U[n].items() if a>=0x1258})
            for a,s in U[n].items():
                if a>=0x1258: continue
                o,rm=room(b,a);q=enc(s)+b'\0'
                if len(q)>rm: REP.append(('도감 화면 초과',hex(a),len(q),rm,s));continue
                b[a:a+rm]=q.ljust(rm,b'\0')
            font4(b)
            w=lambda a,s:b.__setitem__(slice(a-0x80127900,a-0x80127900+len(asm(s,a))),asm(s,a))
            w(0x80130ca0,f"jal {H['p1']}");w(0x80130cc8,f"jal {H['p2']}");w(0x80130298,f"jal {H['p3']}\nmflo $a3")
        elif U[n]: place(n,b,U[n])
        label(n,b)
        if n=='O_SETUP': board(b)
        O[n]=bytes(b)
    e=bytearray(O['EXE'])
    for p,q in PW.items(): e[p-0x8000F800:p-0x8000F800+len(q)]=q
    O['EXE']=bytes(e);return O
if __name__=='__main__':
    O=build()
    for x in REP: print(str(x)[:260])
