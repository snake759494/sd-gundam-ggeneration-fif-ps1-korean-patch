"""코드/데이터가 실제로 가리키는 SJIS 문자열만 뽑기"""
import sys,struct,json,os;sys.path.insert(0,'tools');sys.path.insert(0,'tools/ref')
from refstr import lui_pairs,strings_at
import re
BASE={}
def base_of(d):
    """오버레이 적재 주소 추정: jal 목적지·포인터가 가장 많이 맞는 곳은 따로 지정"""
def scan(d,b):
    P=lui_pairs(d,b,b,b+len(d));W=struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4])
    T=[v for _,_,v in P]+[w for w in W if b<=w<b+len(d)]
    S=strings_at(d,b,T);r={}
    for o,t in S.items():
        u=t.decode('cp932')
        if len(u)>=2 and all(c.isascii() or '\u3000'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or '\uff00'<=c<='\uff5e' or c in '…●×○△□◎■→←↑↓☆★♪―‘’“”′″∀αβγνΖΞ' for c in u): r[o]=u
    return r
if __name__=='__main__':
    # 각 오버레이의 문자열 시작 위치 집합과 lui 쌍 값의 차이를 투표해 적재 주소 결정
    from exstr import strs
    from collections import Counter
    import glob
    for p in sorted(glob.glob('work/ovl/*')):
        d=open(p,'rb').read();s=[o for o,u in strs(d) if len(u)>3 and re.search('[ぁ-んァ-ヶ]',u)]
        P={v for _,_,v in lui_pairs(d,0,0x80100000,0x80200000)}|{w for w in struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4]) if 0x80100000<=w<0x80200000}
        c=Counter(v-o for v in P for o in s if (v-o)%4==0)
        print(os.path.basename(p),len(d),len(s),[(hex(k),n) for k,n in c.most_common(3)])
