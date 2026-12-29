"""dis.py INICIO [n] : desensambla el BOOT.BIN; dis.py -x DIR : quién usa esa dirección"""
import sys,struct
from capstone import *
P='trabajo/iso/PSP_GAME/SYSDIR/BOOT.BIN'
D=open(P,'rb').read(); B=0x8900000-0x54
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN); md.skipdata=True
def dis(a,n):
    for i in md.disasm(D[a-B:a-B+4*n],a): print(f'{i.address:x} {i.bytes.hex()} {i.mnemonic} {i.op_str}')
def xref(t):
    hi={}
    for a in range(0x8900000,0x89b1970,4):
        w=struct.unpack_from('<I',D,a-B)[0]; op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; s=im-0x10000 if im>32767 else im
        if op==15: hi[rt]=(im<<16,a)
        elif op in(9,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b,0x31,0x39) and rs in hi and a-hi[rs][1]<400:
            if hi[rs][0]+s&0xffffffff==t: print('ref',hex(a),'op',hex(op))
        elif op==13 and rs in hi and hi[rs][0]|im==t: print('ref ori',hex(a))
        elif op==3 and (w&0x3ffffff)<<2==t&0xfffffff: print('jal',hex(a))
        elif op==2 and (w&0x3ffffff)<<2==t&0xfffffff: print('j',hex(a))
    i=-1
    while (i:=D.find(struct.pack('<I',t),i+1))>=0: print('dato',hex(i+B))
if __name__=='__main__':
    if sys.argv[1]=='-x':
        for x in sys.argv[2:]: print('==',x); xref(int(x,16))
    else: dis(int(sys.argv[1],16),int(sys.argv[2]) if len(sys.argv)>2 else 60)
