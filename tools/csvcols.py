import sys,csv,io,collections;sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf8')
from sjs import isj
D='work/iso/PSP_GAME/USRDIR/DAT/'
T=0
for f in ['LAND','WARM','WEAPON','WEATHER','WPDESC','HISTORY','GENERAL','OFFICER','SHIPNAME']:
    u=open(D+f+'.DAT','rb').read().decode('cp932')
    rows=[l.split(',') for l in u.split('\r\n')]
    print('#####',f,'rows',len(rows),'lone\\n',u.replace('\r\n','').count('\n'),'quotes',u.count('"'),collections.Counter(map(len,rows)).most_common(4))
    cols=collections.defaultdict(collections.Counter)
    for r in rows[1:]:
        for i,c in enumerate(r):
            if c and isj(c.encode('cp932')): cols[i][c]+=1
    for i in sorted(cols):
        c=cols[i]
        if set(c)<=set('×○△◎－'): continue
        n=sum(map(len,c));T+=n
        print(f' col{i} hdr={rows[0][i] if i<len(rows[0]) else None!r} uniq={len(c)} chars={n} sum={sum(c.values())}:',' | '.join(list(c)[:12])[:260])
print(T)
