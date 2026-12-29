import sys,struct; sys.path.insert(0,'herramientas'); from mem import mem
c,=struct.unpack('<I',mem(0x8a1ce40-0x7494,4))
for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 6):
    q=mem(c+0x44094+0x21c*i,0x21c); s,n,b,k=struct.unpack_from('<4I',q,0); w,adv,sc=struct.unpack_from('<iii',q,0x210)
    if not(0x8800000<s<0xa000000): break
    t=mem(s,16); p,=struct.unpack_from('<I',t); print(i,k,w,adv,sc,t[4:9].hex(),mem(p,60).split(b'\0')[0])
