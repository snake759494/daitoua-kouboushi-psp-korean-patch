"""UI 텍스처에서 글자 블록 자동 검출"""
import json,numpy as np
from PIL import Image
U=json.load(open('work/uitex.json'))
def load(i):
    u=U[i]
    if u[5]==5:
        import sys;sys.path.insert(0,'tools')
        import zpc;from tim2 import Tim2
        return Tim2(zpc.unz(open('work/iso/PSP_GAME/USRDIR/DAT/'+u[0],'rb').read()),u[2]).img().convert('RGBA')
    return Image.open('work/tex/'+u[0].replace('/','~')+'_%02d.png'%u[1]).convert('RGBA')
def bgmode(a):
    """'t' 투명, 'u' 단색, 'x' 질감"""
    if (a[...,3]<40).mean()>0.3: return 't',None
    v,c=np.unique(a.reshape(-1,4),axis=0,return_counts=True)
    if c.max()/a[...,0].size>0.4: return 'u',v[c.argmax()]
    return 'x',None
def runs(m,n):
    o=np.zeros_like(m)
    for y in range(m.shape[0]):
        x=0;r=m[y]
        while x<len(r):
            if r[x]:
                s=x
                while x<len(r) and r[x]: x+=1
                if x-s>=n: o[y,s:x]=True
            else: x+=1
    return o
def blocks(im,cut=0,gap=15,mode=None):
    a=np.array(im).astype(int); k,b=bgmode(a) if mode is None else mode
    if k=='x': return k,[]
    m=a[...,3]>40 if k=='t' else np.abs(a-b).sum(-1)>60
    m[:, :cut]=False
    lum=a[...,:3].mean(-1)
    br=m&(lum>150) if k=='t' else m
    H=runs(br,26); V=runs(br.T,17).T
    L=H|V; t=m&~L
    hl=H.mean(1); 
    # 격자선으로 셀 나누기: 연결 성분 라벨
    h,w=t.shape; seen=np.zeros_like(t); B=[]
    ys,xs=np.where(t)
    for y,x in zip(ys,xs):
        if seen[y,x]: continue
        st=[(y,x)];seen[y,x]=True;x0=x1=x;y0=y1=y;n=0
        while st:
            cy,cx=st.pop();n+=1;x0=min(x0,cx);x1=max(x1,cx);y0=min(y0,cy);y1=max(y1,cy)
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    ny,nx=cy+dy,cx+dx
                    if 0<=ny<h and 0<=nx<w and t[ny,nx] and not seen[ny,nx]: seen[ny,nx]=True;st.append((ny,nx))
        B.append([x0,y0,x1+1,y1+1,n])
    ch=True
    while ch:
        ch=False
        for i in range(len(B)):
            for j in range(i+1,len(B)):
                p,q=B[i],B[j]
                gx=max(p[0],q[0])-min(p[2],q[2]); oy=min(p[3],q[3])-max(p[1],q[1])
                gy=max(p[1],q[1])-min(p[3],q[3]); ox=min(p[2],q[2])-max(p[0],q[0])
                if (oy>=3 or (oy>=0 and min(p[3]-p[1],q[3]-q[1])<5)) and gx<=gap or (ox>0 and gy<=1):
                    # 사이에 세로선?
                    n=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3]),p[4]+q[4]]
                    if gx>0:
                        s=V[max(p[1],q[1]):min(p[3],q[3]),min(p[2],q[2]):max(p[0],q[0])]
                        if s.size and s.all(0).any(): continue
                    if oy<0 or gy>=0 and gx<=0:
                        s=H[min(p[3],q[3]):max(p[1],q[1]),max(p[0],q[0]):min(p[2],q[2])]
                        if s.size and s.all(1).any(): continue
                    B[i]=n;del B[j];ch=True;break
            if ch:break
    B=[b for b in B if b[4]>=12 and b[3]-b[1]>=5 and b[2]-b[0]>=5]
    B.sort(key=lambda b:((b[1]+b[3])//2//9,b[0]))
    return k,B
if __name__=='__main__':
    from PIL import ImageDraw
    W,H=1500,1500;pg=0
    def new(): return Image.new('RGB',(W,H),(70,40,90))
    im=new();d=ImageDraw.Draw(im);x=y=rh=0
    for i,u in enumerate(U):
        if i<112 or u[4]==272 or u[3]==u[4]==160: continue
        t=load(i);k,B=blocks(t); s=2 if t.width<=384 else 1
        if k!='x' and not B: continue
        t=t.resize((t.width*s,t.height*s),0);w=max(t.width,40)+6;h=t.height+14
        if x+w>W:x=0;y+=rh;rh=0
        if y+h>H: im.save(f'work/s{pg:02d}.png');pg+=1;im=new();d=ImageDraw.Draw(im);x=y=rh=0
        d.text((x,y),f'{i}{k}{len(B)}',fill=(255,255,0));im.paste(t,(x,y+11),t)
        for n,b in enumerate(B): d.rectangle([x+b[0]*s-1,y+11+b[1]*s-1,x+b[2]*s,y+11+b[3]*s],outline=[(255,60,60),(60,255,60),(80,160,255)][n%3])
        x+=w;rh=max(rh,h)
    im.save(f'work/s{pg:02d}.png');print(pg+1)
