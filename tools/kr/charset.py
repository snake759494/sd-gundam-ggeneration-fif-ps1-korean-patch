"""글자 배정: 대사용(SJIS 0x989F부터 선형, Galmuri14)·도감용(11×11)·메뉴용(글자번호)"""
import re,os,glob,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));TX=R+'/text/ko/'
def rd(n):
    p=TX+n+'.txt'
    if not os.path.exists(p): return []
    return [l.split('\t') for l in open(p,encoding='utf8').read().split('\n') if '\t' in l and l[0]!='#']
def lst(n): return [x[1] for x in rd(n)]
han=lambda s:{c for c in s if '가'<=c<='힣'}
UI=[os.path.basename(p)[:-4] for p in sorted(glob.glob(TX+'ui_*.txt'))]
_d=set().union(*[han(t) for n in ['serif']+UI for t in lst(n)])
_p=set().union(*[han(t) for n in ('prof','names') for t in lst(n)])
_m=set().union(*[han(t) for n in ('names','items','labels','mission') for x in rd(n) for t in x[-1:]])
_d|=set().union(*[han(t) for t in lst('mission')])
BIG=['.',',','\u3000']+sorted(_d);NB=len(BIG);BIG+=sorted(_p-_d);MENU=sorted(_m)
IX={c:i for i,c in enumerate(BIG)};OFF=1500
assert len(BIG)<OFF
def lin(i):
    v=i+94;hi=0x98+v//188;r=v%188;lo=0x40+r+(r>=0x3f)
    if hi>=0xa0: hi+=0x40
    return hi<<8|lo
FW={'·':'・','-':'－','~':'…','～':'～','"':'”',"'":'’','`':'‘','\\':'￥'}
def sj(c,pre=False):
    if c==' ': return b'\x81\x40'
    if c=='_': c='\u3000'
    if c in IX: return lin(IX[c]+(OFF if pre else 0)).to_bytes(2,'big')
    if '!'<=c<='~' and c not in FW: c=chr(ord(c)+0xfee0)
    return FW.get(c,c).encode('cp932')
W=re.compile(r'\$[a-z](?:\([ \d,]*\))?|%s')
def enc(t,merge=False):
    """문자열 → 바이트. $코드·개행·%s 는 그대로. merge: 앞 공백을 글자에 합침"""
    o=b'';p=0
    def tx(s):
        r=b'';k=0
        while k<len(s):
            c=s[k]
            if c in '\r\n': r+=c.encode()
            elif merge and c==' ' and k+1<len(s) and s[k+1] in IX: r+=sj(s[k+1],True);k+=1
            else: r+=sj(c)
            k+=1
        return r
    for m in W.finditer(t): o+=tx(t[p:m.start()])+m.group().encode();p=m.end()
    return o+tx(t[p:])
if __name__=='__main__': print('대사',NB,'도감까지',len(BIG),'메뉴',len(MENU))
