"""FONT.DAT 재구성(비한자 글리프 유지 + Galmuri11 한글), JIS2UCS.BIN 한글 유니코드"""
import struct,json,sys,os;sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from kmap import *
I='work/iso/PSP_GAME/USRDIR/DAT/'; O='work/build/PSP_GAME/USRDIR/DAT/'
d=bytearray(open(I+'FONT.DAT','rb').read()); N=0xEAA0
T=list(struct.unpack_from('<%dH'%N,d,0x30)); NG=struct.unpack_from('<I',d,0x1d570)[0]
rec=lambda i:list(struct.unpack_from('<4H3hHH',d,0x1d574+18*i))
OFF=(0x275a0+0x40,0x47620+0x40); BG=(0,10)
P=[]
for o in OFF:
    a=np.frombuffer(bytes(d[o:o+0x20000]),np.uint8).reshape(512,256); p=np.zeros((512,512),np.uint8); p[:,0::2]=a&15;p[:,1::2]=a>>4; P.append(p)
gl=[]; nT=[0]*N; idx={}
def add(key,mask,A,B,C):
    if key not in idx: idx[key]=len(gl); gl.append((mask,A,B,C))
    return idx[key]
r=rec(0); add(0,P[r[8]][r[1]:r[3],r[0]:r[2]]==15,*r[4:7])
for c in range(N):
    if c+1>=0x889F: break
    if T[c]:
        r=rec(T[c]); nT[c]=add(T[c],P[r[8]][r[1]:r[3],r[0]:r[2]]==15,*r[4:7])
nT[0x8143-1]=nT[0x2c-1]                       # ， → 좁은 쉼표
i=nT[0x8145-1]; m,A,B,C=gl[i]; gl[i]=(m,1,B,2)   # ・ 좁게
for c,C2 in ((0x27,2),(0x22,1)):              # 따옴표가 한글에 붙지 않게
    i=nT[c-1]; m,A,B,C=gl[i]; gl[i]=(m,A,B,C2)
used=json.load(open('work/used.json',encoding='utf8'))
F=ImageFont.truetype('font/Galmuri11.ttf',12)
for ch in HAN:
    if ch not in used: continue
    im=Image.new('1',(12,17)); ImageDraw.Draw(im).text((0,3),ch,font=F,fill=1)
    nT[K2C[ch]-1]=add(ch,np.array(im)[:, :11],0,11,1)
assert len(gl)<=NG,len(gl)
pages=[np.full((512,512),b,np.uint8) for b in BG]; x=1;y=1;p=0; R=[]
for m,A,B,C in gl:
    w=m.shape[1]
    if x+w>511: x=1;y+=18
    if y+17>511: p+=1;y=1;x=1
    pages[p][y:y+17,x:x+w][m]=15; R.append((x,y,x+w,y+17,A,B,C,0,p)); x+=w+1
for i,r in enumerate(R): struct.pack_into('<4H3hHH',d,0x1d574+18*i,*r)
struct.pack_into('<%dH'%N,d,0x30,*nT)
for o,q in zip(OFF,pages): d[o:o+0x20000]=(q[:,0::2]|q[:,1::2]<<4).astype(np.uint8).tobytes()
os.makedirs(O,exist_ok=True); open(O+'FONT.DAT','wb').write(d)
print('글리프',len(gl),'끝',p,y)
def jis(c):
    h,l=c>>8,c&255; h-=0x71 if h<0xA0 else 0xB1; h=h*2+1
    if l>0x7F: l-=1
    if l>=0x9E: l-=0x7D; h+=1
    else: l-=0x1F
    return h<<8|l
def pathj():
    for r,_,f in os.walk('work/iso'):
        if 'JIS2UCS.BIN' in f: return r+'/JIS2UCS.BIN'
pj=pathj(); b=bytearray(open(pj,'rb').read()); assert struct.unpack_from('<H',b,jis(0x889f)*2)[0]==0x4e9c and struct.unpack_from('<H',b,jis(0x90b0)*2)[0]==0x6674
for ch in HAN: struct.pack_into('<H',b,jis(K2C[ch])*2,ord(ch))
o=pj.replace('work/iso','work/build'); os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(b)
if len(sys.argv)>1: Image.fromarray(pages[0]*17).save('work/nf0.png')
