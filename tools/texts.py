"""번역 병합: cat(분류)별 {원문:번역}"""
import json,re,sys;sys.path.insert(0,'tools')
import exedict
J=json.load(open('translation/job/index.json',encoding='utf8'))
SRC=json.load(open('translation/src/all.json',encoding='utf8'))
def build():
    S,A,E=exedict.load()
    M={}
    for j,L in J.items():
        K=dict(l.split('\t') for l in open(f'translation/ko/{j}.txt',encoding='utf8').read().split('\n') if l.strip())
        for i,s in enumerate(L):
            k=K[str(i)]
            if k=='#SKIP': continue
            nl='\r\n' if '\r\n' in s else '\n'
            M[s]=k.replace('⏎',nl)
    ship={s for s in SRC['ship']}
    N=json.load(open('translation/ko/auto_names.json',encoding='utf8'))
    M={**M,**{k:v for k,v in N.items()}}
    unit=dict(M); 
    for k,v in E.items(): M[k]=v
    for s in SRC['gen7']: M[s]=re.sub('頃','경',s.replace('年','년').replace('月','월').replace('日','일').replace('～','~').replace('？','?'))
    return M,unit,A,S
if __name__=='__main__':
    M,U,A,S=build()
    print(len(M)); miss=[(c,s) for c,L in SRC.items() for s in L if s not in M]; print('누락',miss[:60])
    print([ (k,v) for k,v in M.items() if re.search('[ぁ-ヺー-ヿ一-鿿ｦ-ﾟ]',v)][:40])
