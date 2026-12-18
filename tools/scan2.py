import sys,re;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
from sjs import *
d=open('work/iso/PSP_GAME/SYSDIR/BOOT.BIN','rb').read()[0x54:0x54+0x22cb80]
for m in re.finditer(rb'[^\0]+',d):
    if m.start()<0x20d000: continue
    s=m.group()
    try:t=s.decode('cp932')
    except: continue
    if R.fullmatch(s) and isj(s) or len(s)>3 and s.isascii() and s.replace(b'\n',b'').decode().isprintable(): print(hex(m.start()),t.replace('\n','\\n').replace('\r','\\r'))
