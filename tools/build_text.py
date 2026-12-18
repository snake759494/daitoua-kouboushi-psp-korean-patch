"""텍스트 파일 + BOOT.BIN 치환 -> build/ 아래 같은 경로"""
import sys,os,re,glob,json,struct,collections;sys.path.insert(0,'tools')
import texts
from kmap import *
M,UNIT,A,S=texts.build()
ISO='work/iso/PSP_GAME/'; D='USRDIR/DAT/'; OUT='work/build/PSP_GAME/'
used=collections.Counter()
def E(s,csv=False): used.update(s); return enc(s,csv)
def save(rel,b):
    p=OUT+rel; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
def jp(s): return re.search('[ぁ-ヺ一-鿿ｦ-ﾟＡ-Ｚ０-９、。]',s)
HDR={'WEAPON':2}; warn=[]
for f in 'LAND WEATHER WEAPON WARM WPDESC HISTORY GENERAL OFFICER SHIPNAME'.split():
    src=open(ISO+D+f+'.DAT','rb').read().decode('cp932'); rows=[l.split(',') for l in src.split('\r\n')]
    h=HDR.get(f,1); out=[]
    mx=collections.Counter()
    for r in rows[h:]:
        for i,c in enumerate(r): mx[i]=max(mx[i],len(c.encode('cp932')))
    for n,r in enumerate(rows):
        o=[]
        for i,c in enumerate(r):
            if f=='GENERAL' and i==1 and n: o.append(c.encode('cp932')); continue
            if f=='GENERAL' and i==4 and n and c=='': pass
            T=UNIT if (f in('SHIPNAME',) or (f,i) in(('WEAPON',3),('WPDESC',1))) else M
            t=T.get(c)
            if t is None:
                if jp(c) and n>=h: warn.append((f,n,i,c[:30]))
                o.append(c.encode('cp932')); continue
            b=E(t,True)
            if n>=h and len(b)>mx[i] : warn.append(('길이',f,n,i,c[:20],t[:24],len(b),mx[i]))
            o.append(b)
        out.append(b','.join(o))
    save(D+f+'.DAT',b'\r\n'.join(out))
# 맵 위에 한 글자씩 흩어 놓은 지명
SPREAD={'ソロモン諸島':'솔 로 몬 제 도 _','大隅半島':'오 스 미 반도','呉':'구레','大興安嶺':'대 싱 안 링','プリレナ高原':'프 리 레 나 고 원','ホルステン川':'홀 스 텐 강 _ _'}
def spread(b):
    L=[(m.start(),m[1].decode('cp932','replace')) for m in re.finditer(rb'(?<=\0)([\x81-\x9f][\x40-\x7e\x80-\xfc])\0{6,}',bytes(b))]
    for j,kr in SPREAD.items():
        for i in range(len(L)):
            if ''.join(x[1] for x in L[i:i+len(j)])==j:
                for (a,_),k in zip(L[i:i+len(j)],kr.split()):
                    e=E(k.replace('_',' ')); b[a:a+max(2,len(e))]=e.ljust(2,b'\0')
# 맵 고정 슬롯
SLOT={k for k in M if re.search('[ぁ-ヺ一-鿿ｦ-ﾟ]',k)}; extra=collections.Counter(); left=collections.Counter(); INMAP=set(texts.SRC['map']+texts.SRC['maplong']); cnt=0
for p in [ISO+D+x for x in('MAPLIST.DAT','SCENARIO.DAT','PRDCTYPE.DAT')]+sorted(glob.glob(ISO+D+'MAP*/*')):
    p=p.replace('\\','/'); b=bytearray(open(p,'rb').read()); o=bytes(b)
    for m in re.finditer(rb'[^\0]{4,}',o):
        s=m.group()
        for k in range(len(s)-3):
            try:t=s[k:].decode('cp932')
            except:continue
            if t in SLOT and t in M:
                z=m.end()
                while z<len(o) and o[z]==0: z+=1
                extra.update([t] if t not in INMAP else []); e=E(M[t]); room=z-m.start()-k-1; a=m.start()+k
                if len(e)>room: warn.append(('슬롯',p[-20:],t[:20],M[t][:20],len(e),room)); break
                L=max(len(s)-k,len(e)); b[a:a+L]=e.ljust(L,b'\0'); cnt+=1; break
    spread(b)
    if bytes(b)!=o: save(p[len(ISO):],bytes(b))
print('맵 치환',cnt,extra.most_common(60))
# 실행 파일
b=bytearray(open(ISO+'SYSDIR/BOOT.BIN','rb').read()); BASE=0x54
pool=[[0x222ab4+0x100,0x222eb4-16],[0x222eb4+0x100,0x2232b4-16],[0x2232b4+0x100,0x2236b4-16],[0x2236b4+0x100,0x223ab4-16]]
for lo,hi in pool: assert not any(b[BASE+lo:BASE+hi]),hex(lo)
where={}
for a in sorted(A):
    t,n,refs=S[a]; e=E(A[a]); room=127 if 0x215a80<=a<=0x215c00 and a%128==0 else (n//4+1)*4-1 # 저장 제목은 128바이트 칸
    # 실제 NUL 여유로 확장(다음 참조 문자열 전까지)
    if len(e)<=room: b[BASE+a:BASE+a+room+1]=e.ljust(room+1,b'\0'); continue
    if e in where: na=where[e]
    else:
        for q in pool:
            if q[0]+len(e)+1<=q[1]: na=q[0]; q[0]=(q[0]+len(e)+4)&~3; break
        else: raise SystemExit('공간 부족')
        b[BASE+na:BASE+na+len(e)]=e; where[e]=na
    for r in refs:
        if r[0]=='32': struct.pack_into('<I',b,BASE+r[1],na)
        else:
            hi=struct.unpack_from('<I',b,BASE+r[1])[0]; lo=struct.unpack_from('<I',b,BASE+r[2])[0]
            assert lo>>26==9,(hex(a),hex(lo),t); 
            nh=(na+0x8000)>>16; assert nh==hi&0xffff,(hex(a),t)
            struct.pack_into('<I',b,BASE+r[2],lo&0xffff0000|na&0xffff)
print('이동',len(where))
save('SYSDIR/BOOT.BIN',bytes(b)); save('SYSDIR/EBOOT.BIN',bytes(b))
json.dump(used,open('work/used.json','w',encoding='utf8'),ensure_ascii=False)
H=[c for c in used if '가'<=c<='힣']; print('한글',len(H),'기타',''.join(sorted(c for c in used if not '가'<=c<='힣')))
print('경고',len(warn)); U={}
for w in warn: U.setdefault(w[:2]+w[3:],w)
print(len(U)); print('\n'.join(map(str,U))[:9000])
