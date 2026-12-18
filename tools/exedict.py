import json
def load():
    S={v:(t,n,r) for v,t,n,r in json.load(open('work/exe_str.json',encoding='utf8'))}
    byaddr={};byjp={}
    for l in open('translation/ko/exe.txt',encoding='utf8').read().split('\n'):
        if '=' not in l: continue
        a,k=l.split('=',1);a=int(a,16);k=k.replace('\\n','\n').replace('\\t','\t')
        jp=S[a][0]; assert jp.count('\n')==k.count('\n'),(hex(a),jp); assert jp.count('%')==k.count('%'),(hex(a),jp)
        byjp.setdefault(jp,k); 
        if byjp[jp]!=k: print('다름',jp,byjp[jp],k)
    for a,(t,n,r) in S.items():
        if t in byjp: byaddr[a]=byjp[t]
    return S,byaddr,byjp
