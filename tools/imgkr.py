"""UI 텍스처 글자 한글화: translation/ko/images.txt -> work/build/**/TM2/*.ZPC"""
import json,os,re,sys,numpy as np,collections
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'tools')
import seg,zpc
from tim2 import Tim2
U=seg.U; F={}
def font(n,s):
    if (n,s) not in F:
        F[n,s]=ImageFont.truetype({'ng':'NanumSquareNeo-cBd.ttf','nx':'NanumSquareNeo-dEb.ttf','nh':'NanumSquareNeo-eHv.ttf','hg':'SeoulHangangB.ttf','hx':'SeoulHangangEB.ttf','ga':'font/Galmuri11.ttf'}[n],s)
    return F[n,s]
def ink(t,n,s,sp=0):
    """글자 마스크(0..1), 잉크 높이에 맞춰 자름(가로만). 높이는 한글 '가힣' 기준 고정"""
    if re.fullmatch(r'(\S )+\S',t) and len(t)>=5: t=t.replace(' ','');sp=max(2,int(s)//3)
    f=font(n,s); w=int(f.getlength(t)+sp*len(t))+8
    im=Image.new('L',(w,int(s*2)),0); d=ImageDraw.Draw(im)
    if n=='ga': d.fontmode='1'
    x=4.0
    if sp:
        for c in t: d.text((round(x),s*1.5),c,255,font=f,anchor='ls'); x+=f.getlength(c)+sp
    else: d.text((4,s*1.5),t,255,font=f,anchor='ls')
    r=Image.new('L',(int(s*6),int(s*2)),0); dr=ImageDraw.Draw(r)
    if n=='ga': dr.fontmode='1'
    dr.text((4,s*1.5),'가뷁추홍',255,font=f,anchor='ls')
    a=np.array(im)/255.; ry=np.where(np.array(r).max(1)>90)[0]; xs=np.where(a.max(0)>.2)[0]
    if not len(xs): return np.zeros((1,1))
    y0,y1=ry[0],ry[-1]+1
    return a[y0:y1+2 if any(c in t for c in ',()') else y1,xs[0]:xs[-1]+1]
def fit(t,W,H,n):
    """W,H 안에 들어가는 가장 큰 마스크"""
    if n!='ga':
        for s in np.arange(H+6,6,-.5):
            m=ink(t,n,s)
            if m.shape[0]<=H+(2 if any(c in t for c in ',()') else 0): break
        if m.shape[1]>W:
            k=W/m.shape[1]
            if k<.86: # 글자 크기도 조금 줄임
                s2=max(int(s*max(k*1.15,.75)),9)
                m=ink(t,n,s2)
            if m.shape[1]>W: m=np.array(Image.fromarray((m*255).astype(np.uint8)).resize((max(int(W),1),m.shape[0]),Image.LANCZOS))/255.
        return m
    return ink(t,'ga',12)
def ib(o,k,b,pad=0):
    x0,y0,x1,y1=b; x0=max(0,x0-pad);y0=max(0,y0-pad);x1=min(o.shape[1],x1+pad);y1=min(o.shape[0],y1+pad)
    r=o[y0:y1,x0:x1].astype(float); l=r[...,:3].mean(-1)
    if k=='S': med=np.median(l); hi=np.percentile(l,99); m=l>med+(hi-med)*.45
    elif k=='G':
        m=np.zeros(l.shape,bool)
        for j in range(l.shape[0]): q=np.percentile(l[j],85); m[j]=l[j]<q*.62
    else:
        v,c=np.unique(r.reshape(-1,4),axis=0,return_counts=True); bg=v[c.argmax()]
        al=r[...,3:]/255; d=np.abs(r[...,:3]*al-bg[:3]*bg[3]/255).sum(-1)/3; a=np.abs(r[...,3]-bg[3])
        if bg[3]<40: # 투명 바탕: 밝은 글자만(테두리 제외)
            op=r[...,3]>120; t=l*(r[...,3]/255); hi=np.percentile(t[op],92) if op.any() else 255; m=op&(t>hi*.6) if hi>60 else op
        else: hi=np.percentile(d,97); m=d>max(30,hi*.5)
    m=m.copy()
    if k!='G' and m.shape[1]>12:
        m[m.mean(1)>.85]=False; m[:,m.mean(0)>.9]=False
    if not m.any(): return None
    # 외톨이 점 제거(돌 질감)
    if k=='S':
        n=sum(np.roll(np.roll(m,a,0),c,1) for a in(-1,0,1) for c in(-1,0,1)); m&=n>=3
        if not m.any(): return None
    ys=np.where(m.sum(1)>=(2 if k in'SG' else 1))[0]; xs=np.where(m.any(0))[0]
    if not len(ys): return None
    return (x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1,m.sum())
CUR=None; MED={}
def tgt(k,b,i):
    """원본 글자의 실제 범위 -> (높이, 중심y, x0, x1) / 못 재면 None"""
    q=ib(CUR,k,b)
    if q is None: return None
    x0,y0,x1,y1,_=q; h=y1-y0; c=(y0+y1)/2
    mh,mo=MED.get((i,k),(h,0)); bc=(b[1]+b[3])/2
    if k in 'SG':
        n=b[3]-b[1]; mh=max(mh,12 if n>=12 else 11) if n<16 else max(mh,14)
        if abs(c-bc-mo)>1 or abs(h-mh)>2: c=bc+max(-1,min(1,mo))
        h=mh
    elif h!=mh and (abs(h-mh)<=3 or h<mh*.8):
        if abs(h-mh)>1: c=bc+mo if k!='A' else (c if h>=mh-3 else bc)
        h=mh
    return max(8,min(h,17)),c,x0,x1
def medians():
    d=collections.defaultdict(list)
    for k,ids,bx,ts in spec():
        if k not in 'SGHW' or not bx: continue
        for i in ids:
            o=np.array(seg.load(i)).astype(float)
            for b in bx:
                b=(b[0],b[1],min(b[2],o.shape[1]),min(b[3],o.shape[0])); q=ib(o,k,b)
                if q and q[3]-q[1]>=9: d[i,k].append((q[3]-q[1],(q[1]+q[3]-b[1]-b[3])/2))
    for key,v in d.items(): MED[key]=tuple(np.median(np.array(v),0))
def place(m,T,b,left,W):
    h,c,x0,x1=T; bx0,_,bx1,_=b
    xx=x0 if left else int(np.floor((x0+x1-m.shape[1])/2+.5))
    xx=max(bx0,min(xx,bx1-m.shape[1])) if W else xx
    return xx,int(np.floor(c-m.shape[0]/2+.5))
def spread(t,W0,W,H,n):
    """원본 폭에 가까워지도록 자간을 최대 2px 벌림"""
    u=t.replace(' ','')
    if re.fullmatch(r'(\S )+\S',t) and len(u)>=3 and W0>len(u)*H*1.05 and W0<=W+2: # 한 글자씩 띄운 제목: 원본 폭에 고르게
        g=[fit(c,W,H,n) for c in u]; h=max(q.shape[0] for q in g); r=np.zeros((h,int(W0)))
        for j,q in enumerate(g):
            x=int(round((W0-q.shape[1])*j/(len(u)-1))); r[:q.shape[0],x:x+q.shape[1]]=np.maximum(r[:q.shape[0],x:x+q.shape[1]],q)
        return r
    m=fit(t,W,H,n)
    if len(u)==2 and ' ' in t and t!='메 뉴' and W0>2.5*H and W0<=W: # 두 글자를 양 끝으로 벌린 원본
        p,q=fit(u[0],W,H,n),fit(u[1],W,H,n); r=np.zeros((p.shape[0],int(W0)))
        r[:,:p.shape[1]]=p; r[:,-q.shape[1]:]=q; return r
    if n=='ga' or len(t)<2: return m
    for s in np.arange(H+6,6,-.5):
        if ink(t,n,s).shape[0]<=H+(2 if any(c in t for c in ',()') else 0): break
    for sp in (1,2):
        q=ink(t,n,s,sp)
        if q.shape[1]<=min(W0*1.02,W) and m.shape[1]<=q.shape[1]: m=q
    return m
def isleft(T,b):
    return abs((T[2]-b[0])-(b[2]-T[3]))>4
def put(a,m,x,y,col,out=None,ow=1,sh=None):
    """a: float RGBA. m 마스크를 (x,y)에"""
    h,w=m.shape
    P=3; M=np.zeros((h+2*P,w+2*P)); M[P:P+h,P:P+w]=m
    def lay(M,c,ox=0,oy=0):
        for j in range(M.shape[0]):
            for i in range(M.shape[1]):
                v=M[j,i]
                if v<=.02: continue
                yy=y-P+j+oy;xx=x-P+i+ox
                if 0<=yy<a.shape[0] and 0<=xx<a.shape[1]:
                    p=a[yy,xx]; al=p[3]/255.; na=v+al*(1-v)
                    p[:3]=(c[:3]*v+p[:3]*al*(1-v))/max(na,1e-6); p[3]=na*255
    if out is not None:
        O=M.copy()
        for _ in range(ow):
            Q=O.copy()
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    R=np.roll(np.roll(O,dy,0),dx,1)*(1 if dx==0 or dy==0 else .7); Q=np.maximum(Q,R)
            O=Q
        lay(O,np.array(out,float))
    c=np.array(col,float)
    if c.ndim==2: # 세로 그라데이션
        for j in range(h):
            Z=np.zeros_like(M); Z[P+j]=M[P+j]; lay(Z,c[min(int(j*len(c)/h),len(c)-1)])
    else: lay(M,c)
def quant(a,pal):
    p=pal.astype(float); al=np.minimum(p[:,3:],255)/255; P=np.hstack([p[:,:3]*al,p[:,3:]*1.2])
    q=a.reshape(-1,4); Q=np.hstack([q[:,:3]*q[:,3:]/255,q[:,3:]*1.2])
    return ((Q[:,None]-P[None])**2).sum(-1).argmin(1).reshape(a.shape[:2]).astype(np.uint8)
def quant2(a,pal):
    import cv2
    out=np.zeros(a.shape[:2],np.uint8)
    for y in range(a.shape[0]): out[y]=quant(a[y:y+1],pal)[0]
    return out
L=lambda a:a[...,:3].mean(-1)
def freew(a0,b,others,bgf):
    """블록 좌우로 비어 있는 범위"""
    x0,y0,x1,y1=b;W=a0.shape[1];occ=bgf[y0:y1].any(0)
    l=x0
    while l>0 and not occ[l-1] : l-=1
    r=x1
    while r<W and not occ[r]: r+=1
    return l,r
def colors(a,b,k):
    x0,y0,x1,y1=b;p=a[y0:y1,x0:x1].reshape(-1,4)
    if k!='t':
        v,c=np.unique(p,axis=0,return_counts=True); q=p[np.abs(p-v[c.argmax()]).sum(1)>60]; p=q if len(q) else p

    if k=='t': p=p[p[:,3]>120]
    if not len(p): return np.array([255,255,255]),None
    l=p[:,:3].mean(1); fg=p[l>=np.percentile(l,85)][:,:3].mean(0)
    dark=(l<70).mean() if k=='t' else 0
    return fg,(np.array([0,0,0]) if dark>.22 else None)
def hbox(a,b,t,k,bg,align,lim=None,small=False,fg=None,out=None,fn=None,T=None,i=0):
    if T is not None and '^' not in t:
        lo,hi=(b[0],b[2]) if lim is None else lim
        e=1 if out is not None else 0
        H=int(round(T[0])); m=(spread if re.fullmatch(r'(\S )+\S',t) else lambda t,w0,*z:fit(t,*z))(t,T[3]-T[2],hi-lo-2*e,H,fn or ('ga' if H<=8 else 'ng'))
        xx,yy=place(m,T,(lo+e,0,hi-e,0),align=='l',True)
        put(a,m,xx,max(e,min(yy,a.shape[0]-m.shape[0]-e)),fg,out); return
    x0,y0,x1,y1=b;h=y1-y0
    if out is not None: h-=2
    W=x1-x0 if lim is None else lim[1]-lim[0]
    ls=t.split('^'); 
    if len(ls)>1: lh=h//len(ls)
    for q,s in enumerate(ls):
        n=fn or ('ga' if h<=8 else 'ng')
        hh=12 if h<=16 or len(ls)>1 else 16
        m=fit(s,W-(2 if out is not None else 0),hh,n)
        if n=='ga' and m.shape[1]>W: m=fit(s,W,10,'ng')
        if len(ls)>1: yy=y0+1+q*14
        else: yy=y0+(y1-y0-m.shape[0])//2
        if align=='l': xx=(x0 if lim is None else max(x0,lim[0]))+(1 if out is not None else 0)
        else: xx=(x0+x1-m.shape[1]+1)//2
        if lim is not None: xx=max(lim[0]+(1 if out is not None else 0),min(xx,lim[1]-m.shape[1]-(1 if out is not None else 0)))
        yy=max(1 if out is not None else 0,min(yy,a.shape[0]-m.shape[0]-(1 if out is not None else 0)))
        put(a,m,xx,yy,fg,out)
STONE=None
GA={59}  # 작은 ㅌ이 뭉개지는 글: 갈무리체
def stone(a,b,t,i):
    """돌 버튼: 글자 지우고 다시"""
    global STONE
    x0,y0,x1,y1=b; h0=y1-y0; y1=min(y1+1,a.shape[0]-1); h,w=y1-y0,x1-x0; r=a[y0:y1,x0:x1]; l=L(r)
    med=np.median(l); hi=np.percentile(l,99)
    flat=(l.max()-l.min())
    from PIL import ImageFilter
    # 글자와 그림자 = 이웃보다 밝거나 어두운 점
    fgp=r[l>=np.percentile(l,93 if 460<=i<=472 and i!=470 else 98.5)][:,:3].mean(0)
    dim=hi<135
    dk=np.percentile(l,4)
    thr=med+(hi-med)*.35
    M=l>thr
    for _ in range(2):
        Q=M.copy()
        Q[1:]|=M[:-1];Q[:-1]|=M[1:];Q[:,1:]|=M[:,:-1];Q[:,:-1]|=M[:,1:];M=Q
    M|=l<med*.45
    ok=r[~M]
    if len(ok)<20: ok=r[l<np.percentile(l,50)]
    if STONE is None:
        s=np.array(seg.load(22)).astype(float); STONE=s[4:13,24:216,:3].mean(-1)
        STONE=np.hstack([STONE,STONE[:,::-1]]); STONE=np.vstack([STONE,STONE[::-1],STONE]); STONE=(STONE-STONE.mean())/STONE.std()
    mu=ok[:,:3].mean(0); sd=min(max(L(ok).std(),3),11)
    rs=np.random.RandomState(i)
    ox=rs.randint(0,max(1,STONE.shape[1]-w)); pat=STONE[:h,ox:ox+w]
    if pat.shape!=(h,w): pat=np.resize(pat,(h,w))
    tex=mu[None,None]+pat[...,None]*sd
    r[...,:3]=np.where(M[...,None],tex,r[...,:3]); r[...,3]=r[...,3].max()
    T=tgt('S',b,i); hh=int(round(T[0])) if T else 12
    m=spread(t,T[3]-T[2] if T else 0,w-1,hh,'hg' if hh>=14 else 'hx')
    left=w>70 or h>=16 and w>60
    wide=w>88
    cen=not wide and len(t)<=5 and '  ' in t
    xx=x0+2 if not cen else x0+(w-m.shape[1])//2
    if i in LEFTC-{256} or i==256 and y0<6: xx=x0+(w-m.shape[1])//2
    yy=y0+(h0-m.shape[0]+1)//2
    if T:
        lf=T[2]-b[0]<=9 and not(len(t.replace(' ',''))==2 and ' ' in t) and (i not in LEFTC or i==256 and y0>=20)
        if lf: T=(T[0],T[1],x0+(6 if i==223 else 1),T[3])
        xx,yy=place(m,T,(x0,0,x1,0),lf,True)
    sh=np.array([0,0,0]) if not dim else mu*.45
    put(a,m*.75,xx+1,yy+1,sh); put(a,m,xx,yy,fgp,None)
LEFTC=set([0,1,2,3,4,5,13,14,55,78,92,115,116,191,218,497,637,631]+list(range(84,92))+list(range(98,115))+list(range(155,161))+[167,168]+[263+i for i in range(10)]+[273,430,431,432,433,451,452,453,626,627,628,688,690,543,251,252,253,538,539,540,256,73,74,75,76,77])
def gold(a,b,t,i):
    """알약·화살표: 행마다 배경 중앙값으로 지우고 검은 글자"""
    x0,y0,x1,y1=b; r=a[y0:y1,x0:x1]; r0=r.copy(); l=L(r); h,w=l.shape
    # 글자색: 이웃 대비 어두우면 어두운 글자
    med=np.median(l); lo=np.percentile(l,5); hi=np.percentile(l,97)
    darktext=True
    fg=r[l<=np.percentile(l,5)][:,:3].mean(0) if darktext else r[l>=np.percentile(l,95)][:,:3].mean(0)
    W=a.shape[1]
    for j in range(h):
        row=r[j]; ll=L(row[None])[0]
        o=np.argsort(ll); pick=row[o[int(w*.72):int(w*.95)]] if darktext else row[o[int(w*.1):int(w*.4)]]
        c=pick[:,:3].mean(0); lr=a[y0+j,[max(x0-1,0),min(x1,W-1)],:3].mean(0)
        row[:,:3]=c
    r[...,3]=r[...,3].max()
    # 세로 매끈하게
    s=r[...,:3].copy(); s[1:-1]=(r[:-2,:,:3]+2*r[1:-1,:,:3]+r[2:,:,:3])/4; r[...,:3]=s
    T=tgt('G',b,i); m=spread(t,T[3]-T[2] if T else 0,w-1,int(round(T[0])) if T else 12,'hx'); fg=r0[L(r0)<=np.percentile(L(r0),3)][:,:3].mean(0)*.8
    xx,yy=(x0+(w-m.shape[1])//2,y0+(h-m.shape[0])//2)
    if T: yy=place(m,T,(x0,0,x1,0),False,True)[1]
    put(a,m,xx,yy,fg)
def spec():
    for ln in open('translation/ko/images.txt',encoding='utf8'):
        ln=ln.rstrip('\n')
        if not ln or ln[0]=='#': continue
        L_,t=ln.split(' = ',1); p=L_.split(' ')
        k=p[0]; ids=[int(v) for v in p[1].split(',')]
        bx=[tuple(map(int,v.split(','))) for v in p[2].split(';')] if len(p)>2 else None
        yield k,ids,bx,t.split('|')
BAD=[]; LOG=[]
def banner(a,t,i):
    """테두리 있는 현황 배너: 안쪽을 비우고 흰 글자+검은 테두리"""
    x0,y0,x1,y1=6,5,a.shape[1]-9,a.shape[0]-6
    a[y0:y1,x0:x1]=[0,0,0,0]
    q=np.where((CUR[y0+1:y1-1,x0+3:x1-3,:3].mean(-1)>120)&(CUR[y0+1:y1-1,x0+3:x1-3,3]>100)); W0=q[1].max()-q[1].min()+1 if len(q[1]) else 80
    m=fit(t.replace(' ','  '),x1-x0-6,12,'hx')
    for sp in range(1,9):
        n=ink(t,'hx',12.5,sp)
        if n.shape[1]<=W0: m=n
    put(a,m,(x0+x1-m.shape[1])//2,y0+(y1-y0-m.shape[0])//2,[240,240,240],[0,0,0])
def special(a,t,i):
    im=Image.fromarray(a.astype(np.uint8)); k,bg=seg.bgmode(a.astype(int)); op=a[...,3]>40 if k=='t' else np.abs(a-(a[0,0])).sum(-1)>60
    ys,xs=np.where(op); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    r=a[y0:y1,x0:x1]; l=L(r); sat=r[...,:3].max(-1)-r[...,:3].min(-1)
    h=y1-y0
    white=i>=575
    grad=[]
    for j in range(2,h-2):
        q=r[j][r[j,:,3]>200]; 
        if not len(q): grad.append(grad[-1] if grad else np.array([200,200,200.])); continue
        ql=q[:,:3].mean(1); s=q[:,:3].max(1)-q[:,:3].min(1)
        pk=q[np.argsort(s*1.0+(ql*.3 if i!=563 and i!=569 else ql))[-max(3,len(q)//6):]] if i in range(563,580) else q[np.argsort(ql)[-max(3,len(q)//8):]]
        grad.append(pk[:,:3].mean(0))
    if i==724: grad=[np.array([20,20,20.])]
    G=np.array(grad)
    if len(G)>4: G=np.stack([np.convolve(np.pad(G[:,c],2,'edge'),np.ones(5)/5,'valid') for c in range(3)],1)
    out=[255,255,255] if i in range(575,580) or i==724 or i in range(564,569) or i in range(570,575) else None
    FX={569:[35,35,35],570:[120,50,30],571:[170,50,40],572:[215,60,60],573:[230,20,20],574:[235,60,20]}
    if i in FX: G=np.array(FX[i],float)
    W=a.shape[1]
    if k=='t': a[:]=0
    else: a[:]=a[0,0].copy()
    if 563<=i<=574:
        OW=x1-x0; OH=y1-y0 # 원본 글자 범위 중심·크기에 맞춤
        m=fit(t,OW-4,(OH-7 if i<569 else 15),'nh')
        if i<569: # 세 글자를 원본 폭에 고르게
            u=t.replace(' ','')
            for sp in range(1,30):
                n=ink(u,'nh',m.shape[0]+1.5,sp)
                if n.shape[1]>OW-5 or n.shape[0]>OH-3: break
                m=n
        xx=int(round((x0+x1-m.shape[1])/2)); yy=int(round((y0+y1-m.shape[0])/2))
        put(a,m,xx+1,yy+1,[30,30,30],[30,30,30]); put(a,m,xx,yy,G if i not in(563,569) else [40,40,40],[235,235,235])
    elif 575<=i<=579:
        m=fit(t,x1-x0-3,a.shape[0]-8 if a.shape[0]<24 else h-7,'nh'); xx=int(round((x0+x1-m.shape[1])/2)); yy=(a.shape[0]-m.shape[0])//2
        put(a,m*.5,xx+2,yy+2,[40,40,40],[40,40,40]); put(a,m,xx,yy,[225,90,30],[255,250,235])
    elif i==724:
        m=fit(t,W-8,15,'hx'); put(a,m,4,(a.shape[0]-m.shape[0])//2,[20,20,20],[255,255,255],2)
    else:
        m=fit(t,W-4,14,'nx'); c=r[(sat>60)&(l>40)&(l<200)][:,:3].mean(0); c=c*(150/max(c.max(),1)); xx=(W-m.shape[1])//2; yy=(a.shape[0]-m.shape[0])//2
        put(a,m,xx,yy,[255,255,255],c*1.2)
def vert(a,b,t,k,bg,fg):
    x0,y0,x1,y1=b;H=y1-y0;n=len(t);stp=min(13,(H)/n);y=y0+(H-stp*n)/2
    for c in t:
        if c in '()': c='︵' if c=='(' else '︶'
        m=fit(c,x1-x0,int(min(stp-1,11)),'ng') if c not in '︵︶' else np.rot90(ink('(' if c=='︵' else ')','ng',11),-1)
        put(a,m,(x0+x1-m.shape[1])//2,int(round(y+(stp-m.shape[0])/2)),fg); y+=stp
def run():
    global CUR
    R={}; medians()
    for k,ids,bx,ts in spec():
        for i in ids:
            o=np.array(seg.load(i)).astype(float); CUR=o
            a=R.get(i); a=o.copy() if a is None else a
            km,bg=seg.bgmode(o.astype(int))
            MC=lambda q:(lambda v,c:v[c.argmax()])(*np.unique(q.reshape(-1,4),axis=0,return_counts=True)).astype(float)
            bgc=MC(o) if km=='t' else (bg.astype(float) if bg is not None else None)
            if bx:
                if len(bx)!=len(ts): BAD.append((i,'상자',len(bx),len(ts))); continue
                for b,t in zip(bx,ts):
                    b=(b[0],b[1],min(b[2],o.shape[1]),min(b[3],o.shape[0]))
                    LOG.append((i,k,b,t))
                    if k=='S': stone(a,b,t,i)
                    elif k=='G': gold(a,b,t,i)
                    elif k in 'HV':
                        rr=o[b[1]:b[3],b[0]:b[2]]; v,c=np.unique(rr.reshape(-1,4),axis=0,return_counts=True); bc=v[c.argmax()]
                        bc=bc.astype(float)
                        fg,out=colors(o,b,'t' if bc[3]<40 else 'u')
                        # 격자선은 보존
                        a[b[1]:b[3],b[0]:b[2]]=bc
                        if k=='V': vert(a,b,t,km,bg,fg)
                        else: hbox(a,b,t,km,bc,'l' if (t.endswith(':') or '^' in t or b[2]-b[0]>150 or i in(162,163,164)) else 'c',None,fg=fg,out=out,T=None if i in(502,505,508) else tgt('H',b,i))
                    elif k=='W':
                        r=o[b[1]:b[3],b[0]:b[2]]; l=L(r); med=MC(r)
                        fg=r[l<=np.percentile(l,4)][:,:3].mean(0) if l.max()-np.median(l)<np.median(l)-l.min() else r[l>=np.percentile(l,96)][:,:3].mean(0)
                        a[b[1]:b[3],b[0]:b[2]]=med; T=tgt('W',b,i); m=(spread if len(t)>8 else lambda t,w0,*z:fit(t,*z))(t,T[3]-T[2],b[2]-b[0],int(round(T[0])),'hx'); put(a,m,*place(m,T,b,not(b[2]-b[0]>150 or len(t)==1),True),fg)
            elif k=='P': banner(a,ts[0],i)
            elif k=='K': special(a,ts[0],i)
            else:
                cut=int(k[1:] or 0)
                if km=='x': km='t'; bgc=np.zeros(4)
                kk,B=seg.blocks(Image.fromarray(o.astype(np.uint8)),cut,15,(km,bg) )
                if cut and B:
                    B=[[min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B)]]
                if len(ts)==1 and len(B)>1: B=[[min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B)]]
                if len(B)!=len(ts): BAD.append((i,k,[b[:4] for b in B],len(ts))); R[i]=a; continue
                todo=[(b[:4],t) for b,t in zip(B,ts) if t!='-']
                cs=[colors(o,b,km) for b,t in todo]
                ys=[(b[1]+b[3])/2 for b,t in todo]; ROW={tuple(b):float(np.median([y for y in ys if abs(y-(b[1]+b[3])/2)<=2])) for b,t in todo}
                hs=[q[3]-q[1] for q in (ib(o,'A',b) for b,t in todo) if q and 9<=q[3]-q[1]<=17]
                if hs: MED[i,'A']=(float(np.median(hs)),0)
                for b,t in todo: a[b[1]:b[3],b[0]:b[2]]=bgc; LOG.append((i,'A',tuple(b),t))
                occ=(a[...,3]>40) if km=='t' else np.abs(a-bgc).sum(-1)>60
                if cut: occ[:,:cut]=True
                ws=[]
                for b,t in todo:
                    l,r=freew(a,b,None,occ); 
                    for b2,_ in todo:
                        if b2 is b or min(b[3],b2[3])<=max(b[1],b2[1]): continue
                        if b2[0]>=b[2]: r=min(r,(b[2]+b2[0])//2)
                        if b2[2]<=b[0]: l=max(l,(b[0]+b2[2])//2)
                    ws.append((l+(1 if l>0 else 0),r-(1 if r<o.shape[1] else 0)))
                for (b,t),w,(fg,out) in zip(todo,ws,cs):
                    al='l' if cut or t.endswith(':') or len(ts)==1 and b[0]<=4 else 'c'
                    if b[3]-b[1]>20 and len(t)>1 and b[2]-b[0]<16: vert(a,[b[0]-1,b[1]-2,b[2]+1,b[3]+2],t,km,bgc,fg)
                    else: hbox(a,b,t,km,bgc,al,w,fg=fg,out=out,fn='ga' if i in GA else None,T=(lambda T:T and (T[0],ROW[tuple(b)],T[2],T[3]))(tgt('A',b,i)))
            R[i]=a
    return R
def main():
    R=run(); Q={}
    import imgkr2; E={}; imgkr2.extra(E); imgkr2.pngs()
    R.update({i:np.array(v).astype(float) for i,v in E.items()}); EX=set(E)
    for b in BAD: print('!!',b)
    cat=json.load(open('work/texcat.json',encoding='utf8')); byh=collections.defaultdict(list)
    for c in cat: byh[c[7]].append(c)
    files=collections.defaultdict(list)
    for i in R:
        for c in {(c[0],c[2]) for c in byh[U[i][7]]}|{(U[i][0],U[i][2])}: files[c[0]].append((c[1],i))
    for f,ls in files.items():
        raw=open(F0+f,'rb').read(); z=f.endswith(('.ZPC','.ZMP')); d=bytearray(zpc.unz(raw) if z else raw)
        for o,i in ls:
            t=Tim2(d,o)
            if t.it==3: # 32비트
                by=R[i].clip(0,255).astype(np.uint8).tobytes(); d[t.p:t.p+len(by)]=by; Q[i]=Image.fromarray(R[i].clip(0,255).astype(np.uint8)); continue
            p=t.pal(); q=quant(R[i],p); src=t.idx()
            keep=(np.abs(R[i]-np.array(t.img()).astype(float)).sum(-1)<1); q=np.where(keep,src,q)
            if i in EX: q=np.where(keep,src,quant2(R[i],p))
            Q[i]=Image.fromarray(p[q],'RGBA')
            if t.it==4:
                w2=(t.w+1)//2; e=np.zeros((t.h,w2*2),np.uint8); e[:,:t.w]=q; by=(e[:,0::2]|e[:,1::2]<<4).tobytes()
            else: by=q.tobytes()
            d[t.p:t.p+len(by)]=by
        out=B0+f; os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(zpc.rez(bytes(d)) if z else bytes(d))
    print('파일',len(files),'텍스처',len(R))
    # 확인 시트
    W,H=1500,1500;pg=0;x=y=rh=0;im=Image.new('RGB',(W,H),(70,40,90));dr=ImageDraw.Draw(im)
    for i in sorted(Q):
        t=Q[i].copy(); s=2 if t.width<=384 else 1; t=t.resize((t.width*s,t.height*s),0); A=np.array(t);A[...,3]=np.minimum(A[...,3].astype(int),255); t=Image.fromarray(A,'RGBA')
        w=max(t.width,40)+6;h=t.height+14
        if x+w>W:x=0;y+=rh;rh=0
        if y+h>H: im.save(f'work/q{pg:02d}.png');pg+=1;im=Image.new('RGB',(W,H),(70,40,90));dr=ImageDraw.Draw(im);x=y=rh=0
        dr.text((x,y),str(i),fill=(255,255,0));im.paste(t,(x,y+11),t);x+=w;rh=max(rh,h)
    im.save(f'work/q{pg:02d}.png');print('시트',pg+1)
F0='work/iso/PSP_GAME/USRDIR/DAT/';B0='work/build/PSP_GAME/USRDIR/DAT/'
if __name__=='__main__': main()
