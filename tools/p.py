"""p.py 포트 이름 명령… : 명령마다 화면을 찍어 한 장으로 모음(같은 화면은 생략). 명령: 버튼[:대기] run:N load:상태 save:상태 w:주소:헥스 rep:N:버튼:대기"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from emu import Emu
from PIL import Image
def inj(e):
    """저장 상태를 부른 뒤 새 빌드의 실행 파일·글꼴을 메모리에 덮어씀"""
    n=open('work/new/SLPM_862.68','rb').read();o=open('work/ex/SLPM_862.68','rb').read();f=open('work/new/FONT.DAT','rb').read();i=0x800
    while i<len(n):
        if n[i:i+64]!=o[i:i+64]:
            j=i
            while j<len(n) and n[j:j+64]!=o[j:j+64] and j-i<4096: j+=64
            e(cmd='write',addr='%x'%(0x80010000-0x800+i),hex=n[i:j].hex());i=j
        else: i+=64
    for m in('MAPPOINT.BIN','BATTLE.BIN'):
        n=open('work/new/'+m,'rb').read();o=open('work/ex/'+m,'rb').read()
        if e.read(0x800ee040,256)!=o[0x40:0x140]: continue
        for i in range(0,len(n),64):
            if n[i:i+64]!=o[i:i+64]: e(cmd='write',addr='%x'%(0x800ee000+i),hex=n[i:i+64].hex())
        print('오버레이',m)
    for k in range(0,len(f),4096): e(cmd='write',addr='%x'%(0x8015f000+k),hex=f[k:k+4096].hex())
def go(port,name,cmds,cols=4,scale=1):
    e=Emu(port);I=[];last=None
    def snap():
        nonlocal last
        p='work/s/_%d.png'%port;e.shot(p)
        try:i=Image.open(p).convert('RGB').copy()
        except Exception: return
        if i.width>400: i=i.resize((i.width//2,i.height//2)) if i.height>300 else i.resize((i.width//2,i.height))
        b=i.tobytes()
        if b!=last: I.append(i);last=b
    for a in cmds:
        q=a.split(':')
        if q[0]=='run': e.run(int(q[1]))
        elif q[0]in('load','save'): e(cmd=q[0],path=os.path.abspath('work/s/%s.st'%q[1]));continue
        elif q[0]=='inj': inj(e);continue
        elif q[0]=='gold':
            a=int.from_bytes(e.read(0x800d0a88,4),'little');e(cmd='write',addr='%x'%(a+0x50),hex='50c30000');continue
        elif q[0]=='rank':
            a=int.from_bytes(e.read(0x800d0a78,4),'little')+4;v=e.read(a,1)[0];print('신분',v&31);e(cmd='write',addr='%x'%a,hex='%02x'%(v&0xe0|int(q[1])));continue
        elif q[0]=='w': e(cmd='write',addr=q[1],hex=q[2]);continue
        elif q[0]=='talk':
            # 화면이 되풀이될 때까지 확인 단추: talk:최대:대기[:찍기간격]
            seen=[];n=0
            for _ in range(int(q[1])):
                e.tap('a',4,int(q[2]));n+=1
                if len(q)>3 and n%int(q[3]): continue
                snap()
                if len(seen)>5 and set(seen[-5:])=={last}: break
                seen.append(last)
            continue
        elif q[0]=='rep':
            for _ in range(int(q[1])): e.tap(q[2],4,int(q[3]));snap()
            continue
        else: e.tap(q[0],4,int(q[1]) if len(q)>1 else 30)
        snap()
    if I:
        w=max(i.width for i in I);h=max(i.height for i in I);c=min(cols,len(I));r=(len(I)+c-1)//c
        S=Image.new('RGB',(w*c,h*r))
        for k,i in enumerate(I): S.paste(i,(k%c*w,k//c*h))
        S.save('work/s/%s.png'%name)
    print(name,len(I))
if __name__=='__main__': go(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
