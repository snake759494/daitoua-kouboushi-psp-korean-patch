"""세계지도 32장"""
import sys,glob,re,os,numpy as np,cv2;sys.path.insert(0,'tools')
import zpc,imgkr,imgkr2;from tim2 import find
from PIL import Image
fs=sorted(glob.glob('work/iso/**/WORLD*.ZPC',recursive=True),key=lambda f:int(re.findall(r'(\d+)\.ZPC',f)[0]))
B=[bytearray(zpc.unz(open(f,'rb').read())) for f in fs]; T=[find(b)[0] for b in B]
M=Image.new('RGB',(2048,1024))
for n,t in enumerate(T): M.paste(t.img().convert('RGB'),(n%8*256,n//8*256))
a=np.array(M); lum=a.astype(int).mean(-1); mk=np.zeros(lum.shape,np.uint8)
Ls=[l.rstrip('\n').split(' ',4) for l in open('translation/ko/world.txt',encoding='utf8') if l[0]!='#']
Ls=[(int(x),int(y),int(s),int(w),t) for x,y,s,w,t in Ls]
box=np.zeros_like(mk)
for x,y,s,w,t in Ls:
    h={9:5,10:6,11:6,12:7,13:8,14:9,15:9,16:10,17:10,18:11}[s]
    box[max(y-h-1,0):y+h+1,max(x-w//2-4,0):min(x+w//2+5,2000)]=1
TH=int(sys.argv[1]) if len(sys.argv)>1 else 80
c=((lum<TH)&(box>0)).astype(np.uint8)
# 길게 이어진 격자선 제외
full=(lum<120)
for X in range(2000):
    for Y in (0,): pass
rows=[y for y in range(960) if full[y,:1990].mean()>.45]; cols=[x for x in range(1990) if full[:950,x].mean()>.45]
print('격자',rows,cols)
c=cv2.dilate(c,np.ones((3,3),np.uint8)); c[box==0]=0
im=cv2.inpaint(a[...,::-1].copy(),c*255,3,cv2.INPAINT_TELEA)[...,::-1].copy()
for y in rows:
    xs=np.where(c[y]>0)[0]
    if len(xs): im[y,xs]=np.median(a[y,(c[y]==0)&(np.arange(2048)<1990)],0)
for x in cols:
    ys=np.where(c[:950,x]>0)[0]
    if len(ys): im[ys,x]=np.median(a[:950,x][c[:950,x]==0],0)
# 큰 글자: 밝은 테두리까지 지우고 같은 줄의 가까운 바탕 질감으로 채움
big=np.zeros_like(mk)
for x,y,s,w,t in Ls:
    if s>=14: big[max(y-12,0):y+13,max(x-w//2-6,0):min(x+w//2+7,2000)]=1
g=cv2.dilate(((lum<TH)&(box>0)).astype(np.uint8),np.ones((5,5),np.uint8)); bad=(cv2.dilate(c,np.ones((3,3),np.uint8))>0)|(g>0)|(lum<110)
gl=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2).mean(-1)
for y,x in zip(*np.where((g>0)&(big>0))):
    if x in cols or y in rows: continue
    S=[]
    for k in range(2,60):
        for X in (x-k,x+k):
            if 0<=X<1990 and not bad[y,X]: S.append(X)
        if len(S)>=7: break
    if S:
        m=np.median([gl[y,X] for X in S]); S=sorted(S,key=lambda X:abs(gl[y,X]-m))[:5]; im[y,x]=a[y,S[(x*7+y*3)%len(S)]]
im=Image.fromarray(im)
for x,y,s,w,t in Ls:
    f={9:9,10:10.5,11:11.5,12:12.5,13:13.5,14:14.5,15:15.5,16:16.5,17:17.5,18:18.5}[s]
    half=imgkr2.F('NanumSquareNeo-cBd.ttf',40).getlength(t)*f/80
    x=min(max(x,half+1),1999-half)
    imgkr2.text(im,(round(x-half)+half,y),t,('NanumSquareNeo-dEb.ttf' if s<12 else 'NanumSquareNeo-cBd.ttf',f),(12,10,6))
im.save('work/world_kr.png')
for n,(f,b,t) in enumerate(zip(fs,B,T)):
    q=np.array(im.crop((n%8*256,n//8*256,n%8*256+256,n//8*256+256)).convert('RGBA')).astype(float)
    o=np.array(t.img().convert('RGBA')).astype(float); q[...,3]=o[...,3]
    i=imgkr.quant2(q,t.pal()); i=np.where(np.abs(q-o).sum(-1)<1,t.idx(),i).astype(np.uint8); by=(i[:,0::2]|i[:,1::2]<<4).tobytes() if t.it==4 else i.tobytes()
    b[t.p:t.p+len(by)]=by; out=f.replace('\\','/').replace('work/iso','work/build'); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(zpc.rez(bytes(b)))
im.crop((0,130,700,900)).resize((1400,1540),Image.LANCZOS).save('work/u0.png')
im.crop((700,230,1250,960)).resize((1100,1460),Image.LANCZOS).save('work/u1.png'); im.crop((1400,100,2048,960)).save('work/u2.png')
