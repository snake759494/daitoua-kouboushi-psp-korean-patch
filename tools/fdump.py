import numpy as np
from PIL import Image
d=open('work/iso/PSP_GAME/USRDIR/DAT/FONT.DAT','rb').read()
P=[]
for n,o in enumerate((0x275a0,0x47620)):
    b=d[o+0x40:o+0x40+0x20000]
    a=np.frombuffer(b,np.uint8).reshape(512,256)
    p=np.zeros((512,512),np.uint8);p[:,0::2]=a&15;p[:,1::2]=a>>4
    P.append(p); print(np.bincount(p.ravel()))
    Image.fromarray((p*17).astype(np.uint8)).save(f'work/f{n}.png')
Image.fromarray((np.hstack([P[0][150:280,0:200],P[1][150:280,0:200]])*17).astype(np.uint8)).resize((1600,520),0).save('work/z.png')
# glyph tables after map?
