import sys,glob,os,hashlib,json,struct,zlib;sys.path.insert(0,'tools')
from zpc import *; from tim2 import *; import io,zipfile
D='work/iso/PSP_GAME/USRDIR/DAT/'
seen={};cat=[]
os.makedirs('work/tex',exist_ok=True)
def blobs(f,b):
    e=f.rsplit('.',1)[1]
    if e in('ZPC','ZMP'):
        yield '',unz(b)
    else: yield '',b
for f in sorted(glob.glob(D+'**/*.*',recursive=True)):
    if f.endswith(('.AT3','.PMF','.PBD','.GES','.PNG')): continue
    n=f[len(D):].replace('\\','/')
    if n.startswith('3DDATA/') and n.split('/')[1] in('001_200','201_400','401_600','601_800'): continue
    b=open(f,'rb').read()
    try: bl=list(blobs(n,b))
    except Exception as ex: print('ERR',n,ex); continue
    for s,r in bl:
        T=find(r)
        if n.startswith('TM2'): pass
        for i,t in enumerate(T):
            h=hashlib.md5(t.pix+t.clut+bytes([t.w&255,t.h&255])).hexdigest()
            cat.append([n,i,t.o,t.w,t.h,t.it,t.csz,h, h in seen])
            if h in seen: continue
            seen[h]=1; t.img().save('work/tex/%s_%02d.png'%(n.replace('/','~'),i))
json.dump(cat,open('work/texcat.json','w'))
print(len(cat),len(seen))
import collections
print(collections.Counter(c[0].rsplit('/',1)[0] for c in cat if not c[8]))
