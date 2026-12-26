"""실행 파일·오버레이의 SJIS 문자열 뽑기 (정렬된 0 종료 문자열)"""
import re,sys,glob,os
def strs(d):
    r=[];i=0
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\r\n])+\0',d):
        t=m.group()[:-1]
        # 앞쪽 잡음: 4바이트 경계부터
        for s in range(len(t)):
            if (m.start()+s)%4: continue
            try:u=t[s:].decode('cp932')
            except UnicodeDecodeError: continue
            j=sum('\u3041'<=c<='\u30f6' or '\u4e00'<=c<='\u9fff' for c in u)
            if j and all(c.isascii() or '\u3000'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or '\uff00'<=c<='\uff5e' or c in '…●×○△□◎■→←↑↓☆★♪―‘’“”′″∀αβγνΖΞ' for c in u): r.append((m.start()+s,u))
            break
    return r
if __name__=='__main__':
    for p in ['work/orig/SLPS_031.95']+sorted(glob.glob('work/ovl/*')):
        L=strs(open(p,'rb').read());L=[(o,u) for o,u in L if len(u)>1]
        print('=====',os.path.basename(p),len(L),sum(len(u) for o,u in L))
        for o,u in L: print('%x'%o,u.replace('\r\n','|').replace('\n','|'))
