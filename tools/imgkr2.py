"""사진·타이틀·엔딩·PNG 글자. imgkr.main 이 extra(R)을 부름"""
import os,io,numpy as np,cv2,zpc,seg
from tim2 import Tim2,find
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
I='work/iso/PSP_GAME/';O='work/build/PSP_GAME/';D='USRDIR/DAT/'
def src(i):
    u=seg.U[i]; return Tim2(zpc.unz(open(I+D+u[0],'rb').read()),u[2]).img().convert('RGBA')
def inpaint(im,box,thr,grow=1,red=False):
    a=np.array(im.convert('RGB')); x0,y0,x1,y1=box; g=a.astype(int); bg=cv2.medianBlur(a,15).astype(int)
    m=(g.mean(-1)-bg.mean(-1)>thr)|(g.mean(-1)>175); M=np.zeros(m.shape,np.uint8); M[y0:y1,x0:x1]=m[y0:y1,x0:x1]
    M=cv2.dilate(M,np.ones((2*grow+1,)*2,np.uint8)); return Image.fromarray(cv2.inpaint(a[...,::-1].copy(),M*255,3,cv2.INPAINT_TELEA)[...,::-1])
F=lambda n,s:ImageFont.truetype(n,s)
HX,HB,NH='SeoulHangangEB.ttf','SeoulHangangB.ttf','NanumSquareNeo-eHv.ttf'
def text(im,xy,t,f,fill,out=None,ow=1,glow=0,S=4):
    """4배 크기로 그려 줄임"""
    L=Image.new('L',(im.width*S,im.height*S),0); f2=ImageFont.truetype(f[0],int(f[1]*S)); d=ImageDraw.Draw(L)
    d.text((xy[0]*S,xy[1]*S),t,255,font=f2,anchor='mm')
    if len(f)>2: pass
    m=L.resize(im.size,Image.LANCZOS)
    if out is not None:
        L2=Image.new('L',L.size,0); ImageDraw.Draw(L2).text((xy[0]*S,xy[1]*S),t,255,font=f2,anchor='mm',stroke_width=int(ow*S),stroke_fill=255)
        o=L2.resize(im.size,Image.LANCZOS)
        if glow: g=o.filter(ImageFilter.GaussianBlur(glow)).point(lambda v:min(255,int(v*1.3))); im.paste(Image.new('RGB',im.size,(0,0,0)),(1,1),g)
        im.paste(Image.new('RGB',im.size,tuple(out)),(0,0),o)
    im.paste(Image.new('RGB',im.size,tuple(fill)),(0,0),m)
def endings():
    r={};k=None
    for l in open('translation/ko/endings.txt',encoding='utf8').read().split('\n'):
        if l.strip().isdigit(): k=int(l); r[k]=[]
        elif l.startswith('='): r[k]=r[int(l[1:])]
        elif k: r[k].append(l)
    for k in r:
        while r[k] and not r[k][-1]: r[k].pop()
    return r
def extra(R):
    for i,ls in endings().items():
        s=src(i); im=inpaint(s,(45,30,435,250),30,2); im=im.filter(ImageFilter.GaussianBlur(.0))
        n=len(ls); y=136.5-(n-1)*7.5
        for q,t in enumerate(ls):
            sz=12.5; w=F(HX,50).getlength(t)/4
            if w>392: sz=12.5*392/w
            if t: text(im,(240,y+q*15),t,(HX,sz),(255,255,255),None)
        R[i]=im.convert('RGBA')
    for i,t,b in ((441,'근거지 제압',(27,94,137,117)),(443,'부대 전멸',(32,93,131,117)),(686,'작전 성공',(29,92,129,117))):
        s=src(i); im=s.convert('RGB'); a=np.array(im).astype(int)
        x0,y0,x1,y1=b
        p=inpaint(im,(x0+2,y0+2,x1-1,y1-1),25,1); q=(x0+2,y0+2,x1-1,y1-1); im.paste(p.crop(q),q[:2]) # 테두리 선은 원본 그대로
        u=t.replace(' ',''); cw=17; gp=(x1-x0-16-cw*len(u))/len(u)
        if len(u)>4: gp=(x1-x0-16-cw*len(u)-7)/(len(u)-1)
        k=0
        for c in t: # 원본처럼 상자 폭에 고르게
            if c==' ': k+=gp if len(u)<5 else 7; continue
            text(im,(x0+8+cw/2+k,(y0+y1)/2+.5),c,(HX,19),(255,255,255),(0,0,0),.8); k+=cw+(gp*(len(u)-1)/len(u) if ' ' in t else gp)
        if i==686: ImageDraw.Draw(im).rectangle([0,135,160,160],fill=tuple(a[132,5])); text(im,(80,147),'승리 조건을 달성했습니다.',('NanumSquareNeo-dEb.ttf',11.5),(255,255,255))
        R[i]=im.convert('RGBA')
    import imgkr
    for i,t in ((133,'탑재중부대화면'),(136,'탑재가능부대화면'),(140,'생산예정부대'),(144,'생산등록부대'),(675,'수납부대화면')):
        a=np.array(src(i)).astype(float); a[19:141,0:15]=0; stp=min(18,120/len(t)); y=80-stp*len(t)/2
        for q,c in enumerate(t):
            m=imgkr.fit(c,12,12,'hx'); imgkr.put(a,m,(13-m.shape[1])//2+(0),int(round(y+q*stp+(stp-m.shape[0])/2)),[255,255,255],[0,0,0])
        R[i]=a
        R[i]=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
    # 타이틀: 원본 로고는 그대로, 大戦略 아래 빈 세로 공간에 작은 한글
    im=src(716).convert('RGB')
    for x,y0,t,st,f,c,o in ((465,134,'대전략',13.5,(HX,13),(255,255,255),(15,15,15)),(450,134,'대동아흥망사',13.5,(HX,13),(255,255,255),(15,15,15)),
                            (436,134,'토라·토라·토라',11.6,(NH,11),(225,25,25),(255,245,240)),(423,134,'우리 기습에 성공했노라',11.6,(NH,11),(225,25,25),(255,245,240))):
        y=y0
        for ch in t:
            h=5 if ch in ' ·' else st
            if ch!=' ': text(im,(x,y+h/2),ch,f,c,o,.9,1.5 if f[0]==HX else 0)
            y+=h
    R[716]=im.convert('RGBA')
NAME='대전략 대동아흥망사'; SUB='~토라·토라·토라 우리 기습에 성공했노라~'
def savepng(im,rel,lim):
    os.makedirs(os.path.dirname(O+rel),exist_ok=True); im.save(O+rel,optimize=True); n=256
    while 'SAVE/' in rel and os.path.getsize(O+rel)>lim: im.quantize(n,dither=0).convert('RGB').save(O+rel,optimize=True); n=int(n*.8)
    print(rel,os.path.getsize(O+rel),'원본',lim)
def pngs():
    i0=Image.open(I+'ICON0.PNG').convert('RGB'); text(i0,(72,73.5),NAME,(HX,8.5),(255,255,255),(15,15,15),.7); savepng(i0,'ICON0.PNG',15589)
    i1=Image.open(I+D+'SAVE/ICON0_01.PNG').convert('RGB'); s=i1.copy(); text(i1,(72,73.5),NAME,(HX,8.5),(255,255,255),(15,15,15),.7); savepng(i1,D+'SAVE/ICON0_01.PNG',15589)
    # 시스템 데이터: 파란 글자만 한글로
    text(s,(72,6.5),NAME,(HX,8),(255,255,255),(15,15,15),.7); text(s,(72,67),'시스템 데이터',(NH,18),(25,40,200),(255,255,255),1.8); savepng(s,D+'SAVE/ICON0.PNG',21484)
    w=Image.open(I+D+'SAVE/ICON0_02.PNG').convert('RGB'); text(w,(72,73.5),NAME,(HX,8.5),(255,255,255),(60,60,60),.7); savepng(w,D+'SAVE/ICON0_02.PNG',10868)
    p=Image.open(I+'PIC0.PNG').convert('RGBA'); al=p.getchannel('A'); r=p.convert('RGB'); d=ImageDraw.Draw(r); c=r.getpixel((15,25)); d.rectangle([5,22,303,110],fill=c)
    for q,t in enumerate(('일찍이 펼쳐졌던 대동아전쟁의 전모를','수많은 맵으로 구성된 캠페인 시나리오로','재현하여, 당시의 병기를 구사해 클리어해 나가는','초대형 워 시뮬레이션 게임.')): text(r,(155,40+q*20),t,(HB,14),(255,255,255),(10,10,10),.8)
    text(r,(102,140),NAME,(HX,12),(255,255,255),(10,10,10),.8); text(r,(102,154),SUB,(NH,8.5),(225,25,25),(255,240,235),.6)
    A=np.array(al); A[22:111,5:304]=A[25,15]; A[130:161,10:200]=np.maximum(A[130:161,10:200],A[25,15]); R_=np.array(r).astype(int); A=np.where((np.abs(R_-np.array(c)).sum(-1)>60)&(np.mgrid[:180,:310][0]>21)&(np.mgrid[:180,:310][0]<161)&(np.mgrid[:180,:310][1]>6)&(np.mgrid[:180,:310][1]<304),255,A).astype(np.uint8); r.putalpha(Image.fromarray(A)); savepng(r,'PIC0.PNG',53319)
