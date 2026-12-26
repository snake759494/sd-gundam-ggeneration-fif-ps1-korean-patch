"""ds.py cue 동작… : DuckStation 을 숨은 데스크톱에서 돌려 화면을 모은다(사용자 화면·포커스에 영향 없음)
동작: s:초  키이름[:횟수]  shot   (키: start circle cross up down left right)  결과 work/ds/screenshots"""
import ctypes as C,ctypes.wintypes as W,sys,time,os,glob
u=C.WinDLL('user32',use_last_error=True);k=C.WinDLL('kernel32',use_last_error=True)
u.CreateDesktopW.restype=C.c_void_p;u.CreateDesktopW.argtypes=[C.c_wchar_p,C.c_void_p,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
class SI(C.Structure):
    _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('t',W.LPWSTR)]+[(x,W.DWORD) for x in 'xywhabcd']+[('sw',W.WORD),('cr',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
d=u.CreateDesktopW('taikods',None,None,0,0x10000000,None);u.SetThreadDesktop.argtypes=[C.c_void_p];u.SetThreadDesktop(d)
si=SI();si.cb=C.sizeof(SI);si.desk='taikods';pi=PI()
cmd='"%s" -batch -fastboot "%s"'%(os.path.abspath('work/ds/duckstation-qt-x64-ReleaseLTCG.exe'),os.path.abspath(sys.argv[1]))
if not k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0,None,os.path.abspath('work/ds'),C.byref(si),C.byref(pi)): raise SystemExit('실행 실패 %d'%C.get_last_error())
EP=C.WINFUNCTYPE(C.c_bool,W.HWND,W.LPARAM)
def wins():
    r=[]
    def f(h,l):
        t=C.create_unicode_buffer(200);u.GetWindowTextW(h,t,200);c=C.create_unicode_buffer(200);u.GetClassNameW(h,c,200);r.append((h,c.value,t.value,bool(u.IsWindowVisible(h))));return True
    u.EnumDesktopWindows.argtypes=[C.c_void_p,EP,W.LPARAM];u.EnumDesktopWindows(d,EP(f),0);return r
def kids(h):
    r=[]
    def f(x,l): r.append(x);return True
    u.EnumChildWindows(h,EP(f),0);return r
VK=dict(start=0x0D,circle=0x58,cross=0x5A,up=0x26,down=0x28,left=0x25,right=0x27,f10=0x79,tab=9)
def key(n,hold=.04):
    v=VK[n];sc=u.MapVirtualKeyW(v,0);ex=0x1000000 if n in('up','down','left','right') else 0
    T=[w[0] for w in wins() if w[1].startswith('Qt') and w[3]]
    T=[x for t in T for x in [t]+kids(t)]
    for t in T: u.PostMessageW(t,0x100,v,1|sc<<16|ex)
    time.sleep(hold)
    for t in T: u.PostMessageW(t,0x101,v,0xC0000001|sc<<16|ex)
try:
    for a in sys.argv[2:]:
        n,_,v=a.partition(':')
        if n=='s': time.sleep(float(v))
        elif n=='w': print([(x[1],x[2]) for x in wins() if x[3]])
        elif n=='shot': key('f10');time.sleep(.6)
        else:
            for _ in range(int(v or 1)): key(n);time.sleep(.5)
        if k.WaitForSingleObject(pi.p,0)==0: print('꺼짐');break
finally: k.TerminateProcess(pi.p,0)
