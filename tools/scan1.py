import sys;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
from sjs import *
D='work/iso/PSP_GAME/USRDIR/DAT/'
for f in ['LAND','WARM','WEAPON','WEATHER','WPDESC','HISTORY','GENERAL','OFFICER','SHIPNAME']:
    t=open(D+f+'.DAT','rb').read(); u=t.decode('cp932','replace'); print('#####',f,len(u),u.count('\n'),u.count('�')); print(u[:1800])
