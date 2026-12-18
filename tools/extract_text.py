"""고유 문자열 추출 -> translation/src/*.json"""
import sys,glob,json,collections,re;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
from sjs import *
D='work/iso/PSP_GAME/USRDIR/DAT/'
def rows(f): return [l.split(',') for l in open(D+f+'.DAT','rb').read().decode('cp932').split('\r\n')]
seen=set(); out=collections.OrderedDict()
def add(cat,s):
    if not s or not isj(s.encode('cp932')) or s in seen: return
    if set(s)<=set('×○△◎－'): return
    seen.add(s); out.setdefault(cat,[]).append(s)
for r in rows('WPDESC')[1:]:
    if len(r)>2: add('desc',r[2])
for r in rows('WEAPON')[4:]:
    if len(r)>3:
        add('model',r[2]); add('unit',r[3]); add('type',r[1])
for r in rows('WPDESC')[1:]:
    if len(r)>2: add('unit',r[1])
for r in rows('WEAPON')[4:]:
    for c in r[5:]: add('wpmisc',c)
for r in rows('WARM')[1:]:
    for c in r: add('arm',c)
for f in ('LAND','WEATHER'):
    for r in rows(f):
        for c in r: add('land',c)
for r in rows('HISTORY'):
    if len(r)>2: add('history',r[2])
for r in rows('GENERAL')[1:]:
    for i,c in enumerate(r):
        if i in(3,4,5,6,7,8,9): add('gen%d'%i,c)
for r in rows('OFFICER')[1:]:
    for i,c in enumerate(r): add('off%d'%i if i in(1,6) else 'offm',c)
for r in rows('SHIPNAME'):
    if len(r)>1: add('ship',r[1])
nul=re.compile(rb'[^\0]+')
for f in [D+'MAPLIST.DAT',D+'SCENARIO.DAT',D+'PRDCTYPE.DAT']+sorted(glob.glob(D+'MAP*/*')):
    d=open(f,'rb').read()
    for m in nul.finditer(d):
        s=m.group()
        if len(s)<4: continue
        # 앞쪽 바이너리 바이트 제거
        while len(s)>=4 and not(R.fullmatch(s) and isj(s)): s=s[1:]
        if len(s)>=4:
            t=s.decode('cp932'); add('maplong' if len(t)>40 else 'map',t)
json.dump(out,open('translation/src/all.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,len(v),sum(map(len,v)))
