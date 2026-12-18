import json,re,sys
from pathlib import Path
o=json.load(open('translation/src/all.json',encoding='utf8')); N=json.load(open('translation/ko/auto_names.json',encoding='utf8'))
rows=[l.split(',') for l in open('work/iso/PSP_GAME/USRDIR/DAT/WPDESC.DAT','rb').read().decode('cp932').split('\r\n')]
ctx={r[2]:r[1] for r in rows[1:] if len(r)>2}
grow=[l.split(',') for l in open('work/iso/PSP_GAME/USRDIR/DAT/GENERAL.DAT','rb').read().decode('cp932').split('\r\n')]
for r in grow[1:]:
    for i in (3,6,8,9):
        if len(r)>i: ctx.setdefault(r[i],r[3] or r[4]) if i!=3 else ctx.setdefault(r[3],r[4])
jobs={}
D=o['desc']; tot=sum(map(len,D)); acc=0
for s in D: jobs.setdefault('desc%d'%(min(6,acc*7//tot)+1),[]).append(('desc',s)); acc+=len(s)
jobs['history']=[('history',s) for s in o['history']]
jobs['general']=[(k,s) for k in('gen3','gen4','gen5','gen6','gen9') for s in o[k]]
jobs['record']=[('gen8',s) for s in o['gen8']]
jobs['names']=[(k,s) for k in('ship','off1','off6','offm','land') for s in o[k]]
jobs['map']=[('map',s) for s in o['map']]
jobs['maplong']=[('maplong',s) for s in o['maplong']]
SL=json.load(open('translation/job/slots.json',encoding='utf8'))
NL=lambda s:s.replace('\r\n','⏎').replace('\n','⏎')
for j,L in jobs.items():
    open(f'translation/job/{j}.txt','w',encoding='utf8').write(''.join(f'{i}\t({'최대%dB'%SL[s] if k[:3]=='map' else k if k!="desc" else N.get(ctx.get(s),"")}{":"+ctx[s] if k[:3]=="gen" and s in ctx else ""})\t{NL(s)}\n' for i,(k,s) in enumerate(L)))
    t='\n'.join(s for _,s in L)
    g=[(a,b) for a,b in N.items() if len(a)>1 and a in t and re.search('[ァ-ヺ一-鿿]',a)]
    open(f'translation/job/{j}.gl.txt','w',encoding='utf8').write(''.join(f'{a}={b}\n' for a,b in g))
    print(j,len(L),sum(len(s) for _,s in L),len(g))
json.dump({j:[s for _,s in L] for j,L in jobs.items()},open('translation/job/index.json','w',encoding='utf8'),ensure_ascii=False)
