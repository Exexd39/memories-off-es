"""Lee y vuelve a armar las escenas (.SCN) de Memories Off.
Cada escena: código (instrucciones de 16 bits) + textos terminados en 0 + 12 bytes de cola (n.º de textos, n.º de opciones, 0).
La instrucción de texto es 1F 00 <posición u16> <id u16> <voz u16>; las opciones guardan la posición igual."""
import struct
u16=lambda d,p:d[p]|d[p+1]<<8
def lee(d):
    """-> (inicio del texto, [(posición, bytes, [referencias], tipo)])"""
    ops=[]; k=0; p=0
    for p in range(0,len(d)-8,2):
        if d[p]==0x1f and d[p+1]==0 and u16(d,p+4)==k and p<u16(d,p+2)<len(d): ops.append((p,u16(d,p+2))); k+=1
    if not ops: return None,[]
    t=min(o for _,o in ops)
    # puede haber textos antes del primero (opciones, líneas vacías con id FFFF)
    while True:
        c=[u16(d,p+2) for p in range(0,t-8,2) if d[p]==0x1f and d[p+1]==0 and u16(d,p+4)==0xffff and p<u16(d,p+2)<t and d[u16(d,p+2)-1]==0 and d[u16(d,p+2)]==0x25]
        if not c: break
        t=min(c)
    fin=len(d)-12; R={}
    for p in range(0,t-1,2): R.setdefault(u16(d,p),[]).append(p)
    out=[]; o=t
    while o<fin:
        e=d.index(b'\0',o); refs=R.get(o,[])
        tx=[p for p in refs if d[p-2]==0x1f and d[p-1]==0 and (u16(d,p+2)<4096 or u16(d,p+2)==0xffff)]
        op=[p for p in refs if d[p+2:p+6]==b'\xff\xff\x01\0' and p not in tx]
        out.append((o,d[o:e],tx or op or refs,'t' if tx else 'o' if op else '?')); o=e+1
    return t,out
