"""한글 <-> SJIS 한자 코드 배정 (KS X 1001 2350자 → 0x889F부터 순서대로, 고정)"""
HAN=[]
for h in range(0xB0,0xC9):
    for l in range(0xA1,0xFF):
        HAN.append(bytes([h,l]).decode('euc-kr'))
HAN+=list('슌먄됭')  # KS 밖 추가 글자는 뒤에만 덧붙일 것
CODES=[]
for hi in list(range(0x88,0xA0)):
    for lo in range(0x40,0xFD):
        if lo==0x7F: continue
        c=hi<<8|lo
        if c<0x889F: continue
        try: ch=c.to_bytes(2,'big').decode('cp932')
        except: continue
        CODES.append(c)
assert len(CODES)>=len(HAN),len(CODES)
K2C=dict(zip(HAN,CODES))
def enc(s,csv=False):
    o=bytearray()
    for ch in s:
        if ch in K2C: o+=K2C[ch].to_bytes(2,'big')
        elif ch=='·': o+=b'\x81\x45'
        elif ch==',' and csv: o+=b'\x81\x43'
        elif ch=='"' and csv: raise ValueError(s)
        else: o+=ch.encode('cp932')
    return bytes(o)
