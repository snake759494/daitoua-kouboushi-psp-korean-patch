# 시험용: 맵의 진영별 부대 수를 바꾼 ISO. 인자: 살려둘 진영 번호(0~7)
import struct,sys,shutil,glob
src=glob.glob('*Korean*.iso')[0]; keep=int(sys.argv[1]); out=sys.argv[2]
b=bytearray(open(src,'rb').read()); i=0;n=0
while 1:
    i=b.find(b'GEAWAR2',i)
    if i<0: break
    c=[struct.unpack_from('<I',b,i+0x14+12*k+8)[0] for k in range(6,14)]; sz=[struct.unpack_from('<I',b,i+0x14+12*k+4)[0] for k in range(6,14)]
    if n<45: print(n,hex(i),c,sz[0])
    if sz[0]==0xaa:
        for f in range(8):
            if f!=keep: struct.pack_into('<I',b,i+0x14+12*(6+f)+8,0)
    n+=1; i+=8
open(out,'wb').write(b)
# 근거지 점령내구 1, 첫 맵 보병을 적 근거지 위에, (엔딩용) 분기 바꾸기
import re
l=open('work/build/PSP_GAME/USRDIR/DAT/LAND.DAT','rb').read(); a=b.find(l[:3000]); n=0
for m in re.finditer(rb'(,\d+,150,)(60|\d\d)(,)',l):
    if n==0: print(l[m.start()-30:m.end()+20])
    b[a+m.start(2):a+m.end(2)]=b'01'; n+=1
print('근거지',hex(a),n)
o=b.find(open('work/iso/PSP_GAME/USRDIR/DAT/MAP/DDT001.GES','rb').read()[0x2fac+0x30:0x2fac+0x4a])-0x2fac-0x30
m=open('work/build/PSP_GAME/USRDIR/DAT/MAP/DDT001.GES','rb').read(); i=0xb540000; assert b[i:i+16]==m[:16]
u=i+0x4524+0xaa*3; print(b[u+0x24:u+0x2e].hex(' '))
k=b.index(b'\xd9\x0e\x00\x0e\x01\x00',u)
b[k+3]=0;b[k+4]=12
if len(sys.argv)>3:
    g=open('work/build/PSP_GAME/USRDIR/DAT/MAP/JC.GEC','rb').read() if glob.glob('work/build/PSP_GAME/USRDIR/DAT/MAP/JC.GEC') else open('work/iso/PSP_GAME/USRDIR/DAT/MAP/JC.GEC','rb').read()
    j=b.find(g[:2000]); print('GEC',hex(j))
    for q in range(5): b[j+0x134+1+4*q:j+0x134+5+4*q]=bytes([1,0,0,0])
open(out,'wb').write(b)
