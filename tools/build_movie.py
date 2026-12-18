"""OP.PMF에 한글 자막을 입혀 다시 인코딩. 컨테이너·음성은 원본 그대로(op_mux)."""
import os,sys,subprocess,numpy as np,cv2,imageio_ffmpeg
sys.path.insert(0,'tools'); import op_mux
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='work/iso/PSP_GAME/USRDIR/DAT/OP.PMF'; O=S.replace('work/iso','work/build'); FF=imageio_ffmpeg.get_ffmpeg_exe()
C=[]
for l in open('translation/ko/movie.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    a=l.rstrip('\n').split(' ',8); C.append((*map(int,a[:4]),a[4],a[5],int(a[6]),int(a[7]),a[8]))
def layer(c,n,cache={}):
    k=(c,n)
    if k in cache: return cache[k]
    f=ImageFont.truetype('NanumSquareNeo-cBd.ttf',c[7]); im=Image.new('L',(480,272)); d=ImageDraw.Draw(im)
    x=(480-d.textlength(c[8],font=f))/2 if c[5]=='c' else int(c[5])
    d.text((x,c[6]),c[8][:n],font=f,fill=255)
    e=im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.6)); t=np.asarray(im,np.float32)/255
    cache[k]=(np.maximum(np.asarray(e,np.float32)/255*.85,t)[...,None],(t*255)[...,None]); return cache[k]
def draw(f,i):
    for c in C:
        a,b,s,e,m=c[:5]
        if not a<=i<e: continue
        n=len(c[8]); o=1.
        if i<b:
            if m=='fade': o=(i-a)/(b-a)
            else: n=max(1,round(n*(i-a+1)/(b-a)))
        elif i>=s: o=1-(i-s)/(e-s)
        A,T=layer(c,n); f=(f*(1-A*o)+T*A*o).astype(np.uint8)
    return f
def frames():
    c=cv2.VideoCapture('work/op.264'); i=0
    while 1:
        ok,f=c.read()
        if not ok: break
        yield draw(f,i); i+=1
if __name__=='__main__':
    p=open(S,'rb').read(); es=op_mux.video_es(p); open('work/op.264','wb').write(es); N=len(op_mux.frames(es)); k=op_mux.gop(es)[0]
    kb=int(len(es)*8/(N*1001/30000)/1000*.96)
    for t in range(8):
        for ps in (1,2):
            q=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','480x272','-r','30000/1001','-i','-','-an','-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-profile:v','main','-level','2.1','-b:v','%dk'%kb,'-maxrate','%dk'%(kb*3//2),'-bufsize','%dk'%(kb//2),'-x264opts','keyint=%d:no-scenecut:bframes=0:cabac=1:ref=1:no-open-gop:repeat-headers=1:aud=1:weightp=0:pic-struct:nal-hrd=vbr'%k,'-pass',str(ps),'-passlogfile','work/x264','-f','h264','work/op_ko.264' if ps==2 else os.devnull],stdin=subprocess.PIPE)
            for f in frames(): q.stdin.write(f.tobytes())
            q.stdin.close(); assert q.wait()==0
        try: r=op_mux.build(p,open('work/op_ko.264','rb').read())[0]; break
        except ValueError as e: print(e); kb=int(kb*.94)
    os.makedirs(os.path.dirname(O),exist_ok=True); open(O,'wb').write(r)
    print('OP.PMF',len(r)==len(p),kb,'kbps 프레임',N,len(op_mux.frames(op_mux.video_es(r))),'표기오류',op_mux.mislabelled(r))
