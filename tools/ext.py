"""원본에서 작업용 파일 추출"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Iso,R
i=Iso();os.makedirs(R+'/work/orig',exist_ok=True)
for n,l,z,a in i.ls():
    if '/' in n or n=='WARNING.DA': continue
    open(R+'/work/orig/'+n,'wb').write(i.rd(l,z));print(n,z)
