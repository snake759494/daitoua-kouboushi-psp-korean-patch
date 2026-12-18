import json,re,sys
J=json.load(open('translation/job/index.json',encoding='utf8'))
SL=json.load(open('translation/job/slots.json',encoding='utf8'))
def blen(s): return len(s.encode('cp932','replace')) if 0 else sum(1 if ord(c)<128 else 2 for c in s)
def check(j):
    e=[];d={}
    for n,l in enumerate(open(f'translation/ko/{j}.txt',encoding='utf8').read().split('\n'),1):
        if not l.strip(): continue
        p=l.split('\t')
        if len(p)!=2 or not p[0].isdigit(): e.append(f'{n}행 형식오류: {l[:40]}'); continue
        if int(p[0]) in d: e.append(f'{p[0]} 중복')
        d[int(p[0])]=p[1]
    for i,s in enumerate(J[j]):
        s=s.replace('\r\n','⏎').replace('\n','⏎')
        if i not in d: e.append(f'{i} 누락'); continue
        t=d[i]
        m=re.findall('[぀-ヿ一-鿿｡-ﾟ、。「」『』・“”"|…]',t)
        if m: e.append(f'{i} 금지문자 {set(m)}')
        for c in t:
            if '가'<=c<='힣':
                try: c.encode('euc-kr')
                except: e.append(f'{i} KS밖 음절 {c}')
            elif ord(c)>126 and c not in '⏎※×○△◎★☆←→↑↓□■◆◇▽▼●℃·': e.append(f'{i} 특수문자 {c}')
        a,b=blen(s),blen(t)
        if b>max(a*1.25,a+6) and j not in('names','general','map'): e.append(f'{i} 너무 김 {b}/{a}바이트')
        lim=SL.get(J[j][i],a) if j in('map','maplong') else a+6 if j=='names' else 9999
        if b>lim: e.append(f'{i} 슬롯 초과 {b}/{lim}바이트: {t[:30]}')
    return e,d
if __name__=='__main__':
    for j in sys.argv[1:]:
        e,d=check(j); print(j,len(d),'/',len(J[j]),'오류',len(e)); print('\n'.join(e[:80]))
