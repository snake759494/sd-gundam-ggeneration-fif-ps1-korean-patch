"""화면 문자열 원문 뽑기 → work/tr/ui_src.json  {파일: {오프셋(16진): 원문}}"""
import sys,json,os;sys.path.insert(0,'tools')
from refx import scan
A=0x80127900;B=0x80186244
OV={'O_ETC':A,'O_MAP':A,'O_BATTLE':A,'O_PROF':A,'O_SETUP':A,'O_MOVCOL':A,'O_ETC2_1':B,'O_ETC2_2':B,'O_ETC2_3':B,'O_BTLSIM':B,'O_BTLTST':B,'O_MOVCO2':B,'O_MEV_SC':B}
def allsrc():
    R={'EXE':scan(open('work/orig/SLPS_031.95','rb').read(),0x8000f800)}
    for n,b in OV.items(): R[n]=scan(open('work/ovl/%s.BIN'%n,'rb').read(),b)
    return R
if __name__=='__main__':
    os.makedirs('work/tr',exist_ok=True);R=allsrc()
    json.dump({k:{'%x'%o:t for o,t in sorted(v.items())} for k,v in R.items()},open('work/tr/ui_src.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for k,v in R.items(): print(k,len(v),sum(map(len,v.values())))
