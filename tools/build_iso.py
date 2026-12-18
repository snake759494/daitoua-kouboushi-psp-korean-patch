import sys,glob,os;sys.path.insert(0,'tools')
from isobuild import Iso
import inspect
SRC=glob.glob('*(Japan) (v1.01).iso')[0]; OUT=SRC.replace('(Japan) (v1.01)','(Korean)')
print(inspect.signature(Iso.__init__),[n for n in dir(Iso) if n[0]!='_']) if 0 else None
I=Iso(SRC,OUT); n=0
for r,_,fs in os.walk('work/build'):
    for f in fs:
        p=os.path.join(r,f).replace('\\','/'); I.replace(p[len('work/build/'):],open(p,'rb').read()); n+=1
I.close(); print(OUT,n,os.path.getsize(OUT))
