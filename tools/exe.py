"""BOOT.BIN 문자열/포인터 분석"""
import struct,re,collections
P='work/iso/PSP_GAME/SYSDIR/BOOT.BIN'
d=open(P,'rb').read()
BASE=0x54; MEM=0x22cb80
rel=[]
for off,sz in((0x22cf94,0xbbba0),(0x2e8d8c,0xd888)):
    for i in range(0,sz,8): rel.append(struct.unpack_from('<II',d,off+i))
w=lambda va:struct.unpack_from('<I',d,va+BASE)[0]
refs=collections.defaultdict(list)   # 대상 va -> [('32',va)|('hl',hi_va,lo_va)]
pend=[]
for va,info in rel:
    t=info&255
    if t==2: refs[w(va)].append(('32',va))
    elif t==5: 
        if pend and pend[-1][1]: pend=[]
        pend.append([va,False])
    elif t==6:
        for p in pend:
            hi=(w(p[0])&0xffff)<<16; lo=w(va)&0xffff; lo=lo-0x10000 if lo&0x8000 else lo
            refs[(hi+lo)&0xffffffff].append(('hl',p[0],va)); 
        for p in pend:p[1]=True
def cstr(va):
    e=d.index(b'\0',va+BASE); return d[va+BASE:e]
