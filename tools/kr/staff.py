"""스태프롤: STAFF.BIN(26자×줄), STAFFSTR.BIN(글자 순서), FONT_TIM/FONT_T_A 글자판(12점 칸 21×21)"""
import re,sys
from disc import *
import src
E1='DATA/1/END_XX/'
cells=lambda l:[c for c in re.split('　{2,}',l.strip('　')) if c]
def lines(): return get(E1+'STAFF.BIN').split(b'\0')[0].decode('cp932','replace').split('\r\n')
def table():
    U=[]
    for l in lines():
        if l[:1]!='$':
            for c in cells(l):
                if c not in U: U.append(c)
    U=[u for u in U if re.search('[ぁ-ヶ一-龥Ａ-ｚＡ-Ｚ]',u)]
    V=[v for r in open(R+'/text/ko/staff.txt',encoding='utf8').read().split('\n') if r for v in r.split('|')]
    return U,V
FW=lambda s:''.join('　' if c==' ' else chr(ord(c)+0xfee0) if '!'<=c<='~' else c for c in s)
def build(O):
    import tim,numpy as np,mfont
    U,V=table();assert len(U)==len(V),(len(U),len(V));D=dict(zip(U,V));L=lines();out=[];big=[]
    def two(l):
        C=cells(l) if l[:1]!='$' else []
        return ([FW(D[c]) for c in C],l.rindex(C[-1])) if len(C)==2 else None
    col={};i=0;E=len(L)-1     # 이어진 두 칸짜리 줄은 오른쪽 열 시작을 하나로
    while i<E:
        j=i
        while j<E and two(L[j]): j+=1
        if j>i:
            T=[two(L[k]) for k in range(i,j)];c=min(min(q for _,q in T),26-max(len(t[1]) for t,_ in T))
            for k in range(i,j): col[k]=c
        i=max(j,i+1)
    for i,l in enumerate(L[:-1]):
        C=cells(l)
        if l[:1]=='$' or not l.strip('　') or not all(c in D for c in C): out.append(l);continue
        s=len(l)-len(l.lstrip('　'));e=len(l.rstrip('　'));t=[D[c] for c in C]
        if len(t)==1 and '  ' in t[0]: t=t[0].split('  ')
        t=[FW(x) for x in t];r=['　']*26
        if len(t)==1: P=[max(0,round((s+e-len(t[0]))/2))]
        else: P=[s,col.get(i,26-len(t[1]))]
        if len(t)==2 and P[1]-len(t[0])<P[0]+1: P[0]=max(0,P[1]-len(t[0])-1)
        if P[-1]+len(t[-1])>26 or len(t)==2 and P[1]-P[0]-len(t[0])<1: big.append((i,l.strip('　'),t))
        for p,x in zip(P,t): r[p:p+len(x)]=x
        out.append(''.join(r[:26]))
    G=['　']+sorted({c for l in out if l[:1]!='$' for c in l}-{'　'});code={};k=0
    for c in G:                 # 한글은 한자 영역 코드를 차례로 빌려 씀
        try: code[c]=c.encode('cp932')
        except UnicodeEncodeError:
            lo=0x40+k%188;code[c]=bytes([0x89+k//188,lo+(lo>=0x7f)]);k+=1
    enc=lambda s:b''.join(code[c] if c in code else c.encode('cp932') for c in s)
    n=E1+'STAFF.BIN';o=get(n);b=b'\r\n'.join(l.encode('cp932') if l[:1]=='$' else enc(l) for l in out)+b'\r\n';z=sum(len(l.encode('cp932'))+2 for l in L[:-1]);assert len(b)==z,(len(b),z);O[n]=b+o[z:]
    n=E1+'STAFFSTR.BIN';o=get(n);m=len(G);assert m<=21*42;H=G+['　']*(-m%21);b=b'\r\n'.join(enc(''.join(H[i:i+21])) for i in range(0,len(H),21))
    assert len(b)<=2046;O[n]=b+b'\r\n'+b'\xff'*(2046-len(b))
    for n,pg in (('FONT_TIM.PKD',(0,1)),('FONT_T_A.PKD',(0,1)),('FONT_T_A.PKD',(7,8))):
        import bimg
        for q,k in enumerate(pg):
            def fn(a,b,t,q=q,n=n):
                a[:]=0
                for j,c in enumerate(G[q*441:q*441+441]):
                    if c=='　': continue
                    y,x=j//21*12,j%21*12;bimg.staffcell(a[y:y+12,x:x+12],mfont.cell(c) if '가'<=c<='힣' else bimg.g11(c),n,k)
            bimg.edit(O,E1+n,fn,k)
    return big,m
if __name__=='__main__':
    U,V=table();print(len(U),len(V))
    J,K={},{}
    for u,v in list(zip(U,V))[::12]+list(zip(U,V))[-6:]: print(u,'=',v)
