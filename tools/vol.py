import sys,glob,os,collections;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
from sjs import *
D='work/iso/PSP_GAME/USRDIR/DAT/'
allw=collections.Counter()
import re
for f in sorted(glob.glob(D+'MAP*/*')):
    d=open(f,'rb').read()
    n=0
    for m in re.finditer(rb'[^\0]+',d):
        s=m.group()
        if len(s)>=4 and R.fullmatch(s) and isj(s):
            t=s.decode('cp932'); allw[t]+=1;n+=1
    #print(os.path.basename(f),n)
print(len(allw),sum(map(len,allw)))
L=sorted(allw.items(),key=lambda x:-len(x[0]))
for t,c in L[:150]: print(c,t[:200].replace('\n','\\n').replace('\r','\\r'))
print('|'.join(t for t,c in L[500:2500]).replace('\n','\\n'))
