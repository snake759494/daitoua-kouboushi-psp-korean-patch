import struct
d=open('work/iso/PSP_GAME/SYSDIR/BOOT.BIN','rb').read()
e,ph,sh=struct.unpack_from('<III',d,24); pe,pn,se,sn,si=struct.unpack_from('<HHHHH',d,42)
print(hex(e))
for i in range(pn): print([hex(x) for x in struct.unpack_from('<8I',d,ph+i*pe)])
S=[struct.unpack_from('<10I',d,sh+i*se) for i in range(sn)]
for s in S:
    n=d[S[si][4]+s[0]:].split(b'\0',1)[0].decode(); print(n,s[1],hex(s[2]),'addr',hex(s[3]),'off',hex(s[4]),'sz',hex(s[5]),s[6:])
