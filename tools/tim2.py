import struct,numpy as np
from PIL import Image
class Tim2:
    """one picture inside buffer b at offset o (TIM2 file header incl.)"""
    def __init__(s,b,o):
        s.o=o; h=o+16
        s.total,s.csz,s.isz,s.hsz,s.ncol,s.fmt,s.mip,s.ct,s.it,s.w,s.h=struct.unpack_from('<IIIHHBBBBHH',b,h)
        s.p=h+s.hsz; s.c=s.p+s.isz; s.end=s.c+s.csz
        s.pix=bytes(b[s.p:s.c]); s.clut=bytes(b[s.c:s.end])
    def idx(s):
        a=np.frombuffer(s.pix,np.uint8)
        if s.it==4:
            a=a[:((s.w+1)//2)*s.h].reshape(s.h,-1); r=np.zeros((s.h,a.shape[1]*2),np.uint8); r[:,0::2]=a&15; r[:,1::2]=a>>4; return r[:,:s.w]
        return a[:s.w*s.h].reshape(s.h,s.w)
    def npal(s): return (s.csz//4)//(16 if s.it==4 else 256) if s.it in(4,5) else 0
    def pal(s,n=0):
        k=16 if s.it==4 else 256
        c=np.frombuffer(s.clut,np.uint8).reshape(-1,4)[n*k:n*k+k]
        if len(c)<k: c=np.vstack([c,np.zeros((k-len(c),4),np.uint8)])
        if k==256: # PS2 CSM1 팔레트 순서
            c=c.copy(); q=c.copy()
            for b in range(0,256,32): c[b+8:b+16]=q[b+16:b+24]; c[b+16:b+24]=q[b+8:b+16]
        return c
    def img(s,n=0):
        if s.it in(4,5): return Image.fromarray(s.pal(n)[s.idx()],'RGBA')
        a=np.frombuffer(s.pix,np.uint8)
        if s.it==3: return Image.fromarray(a[:s.w*s.h*4].reshape(s.h,s.w,4),'RGBA')
        if s.it==2: return Image.fromarray(a[:s.w*s.h*3].reshape(s.h,s.w,3),'RGB').convert('RGBA')
        v=np.frombuffer(s.pix,'<u2')[:s.w*s.h].reshape(s.h,s.w); r=np.stack([(v&31)*8,(v>>5&31)*8,(v>>10&31)*8,(v>>15)*255],-1).astype(np.uint8); return Image.fromarray(r,'RGBA')
def find(b):
    o=0;r=[]
    while (o:=b.find(b'TIM2',o))>=0:
        try:
            t=Tim2(b,o)
            if t.hsz in(48,) and t.w and t.h and t.end<=len(b)+64 and t.it in(1,2,3,4,5): r.append(t)
        except Exception: pass
        o+=4
    return r
