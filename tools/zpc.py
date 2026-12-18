"""ZPC = [u32be csize][u32be usize][zlib]. payload = pack of TIM2"""
import struct,zlib
def unz(b):
    c,u=struct.unpack_from('>II',b,0); r=zlib.decompress(b[8:8+c]); assert len(r)==u,(len(r),u); return r
def rez(r):
    z=zlib.compress(r,9); return struct.pack('>II',len(z),len(r))+z
