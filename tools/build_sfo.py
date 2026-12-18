import struct
b=bytearray(open('work/iso/PSP_GAME/PARAM.SFO','rb').read()); k,d,n=struct.unpack_from('<III',b,8)
for i in range(n):
    o=20+16*i; ko,f,l,m,do=struct.unpack_from('<HHIII',b,o)
    if b[k+ko:k+ko+6]==b'TITLE\0':
        t='대전략 대동아흥망사 ~토라·토라·토라 우리 기습에 성공했노라~'.encode()+b'\0'; assert len(t)<=m,len(t)
        b[d+do:d+do+m]=t.ljust(m,b'\0'); struct.pack_into('<I',b,o+4,len(t)); print(len(t),m)
open('work/build/PSP_GAME/PARAM.SFO','wb').write(b)
