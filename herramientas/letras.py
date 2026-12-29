"""Letras españolas: ocupan los códigos de un byte A1-DF (katakana de medio ancho, que el juego no usa)."""
import os,sys,struct; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
from pgf import PGF
DATA=R+'/trabajo/iso/PSP_GAME/USRDIR/DATA/'
ESP='áéíóúüñÁÉÍÓÚÜÑ¿¡«»“”‘’…—ªº°♪♥☆★～·×→←○●△□◎※％àèìòùâêîôûçÇ'
COD={c:0xA1+i for i,c in enumerate(ESP)}; assert len(ESP)<=63 and len(set(ESP))==len(ESP)
F=PGF(DATA+'FONT/JP8.PGF')
IZQ={'“':0,'‘':0,'「':0}   # estas se dibujan pegadas a la izquierda
def ancho(c):
    if c==' ': return 4
    g=F.glifo(ord(c))
    if not g: return 14
    if c in IZQ: return g['w']+1
    if c in '”’': return g['w']+1
    return max(g['l']+g['w']+(0 if c in 'fr' else 1),round(g['adv'][0]/64))
def tabla():
    """ancho de cada byte 00-FF (de los de dos bytes, el del carácter entero)"""
    t=bytearray([14]*256)
    for b in range(0x20,0x7f): t[b]=ancho(chr(b))
    for c,b in COD.items(): t[b]=ancho(c)
    return bytes(t)
T=tabla()
# signos japoneses que el juego necesita en su código original pero que se ven a la española
VER={'「':'“','」':'”','『':'“','』':'”','（':'(','）':')','　':' ','⑳':' '}
def tabla81():
    t=bytearray([14]*0xc0)
    for c,v in VER.items():
        e=c.encode('cp932')
        if e[0]==0x81: t[e[1]]=ancho(v)
    return bytes(t)
T81=tabla81()
def codifica(s):
    o=bytearray()
    for c in s:
        if c in COD: o.append(COD[c])
        elif 0x20<=ord(c)<0x7f: o.append(ord(c))
        else: o+=c.encode('cp932')
    return bytes(o)
def mide(s):
    n=0; b=codifica(s) if isinstance(s,str) else s; i=0
    while i<len(b):
        if b[i]<0x80 or 0xa0<=b[i]<0xe0: n+=T[b[i]]; i+=1
        else: n+=T81[b[i+1]] if b[i]==0x81 and b[i+1]<len(T81) else 14; i+=2
    return n
def jis2ucs(d):
    t=list(struct.unpack('<65536H',d))
    for c,b in COD.items(): t[b]=ord(c)
    jis=lambda c:(lambda e:((e[0]&0x7f)<<8)|(e[1]&0x7f))(c.encode('euc_jp'))
    for c,v in VER.items():
        if c!='⑳': t[jis(c)]=ord(v)
    return struct.pack('<65536H',*t)
def pgf(d):
    """pega a la izquierda las comillas que abren (en japonés van al lado derecho de su casilla)"""
    d=bytearray(d)
    for c in '“‘':
        b=F.glifo(ord(c)); q=(b['ptr']*8)+14+14
        for k in range(7): p=q+k; d[p>>3]&=~(1<<(p&7))
    return bytes(d)
if __name__=='__main__':
    for c in ' '+ESP+'aeiourstlnmwAEIMW.,;:!?()-0123456789': print(c,ancho(c),end='  ')
    print(); print(mide('Todos los días eran iguales, pero nunca me cansé de caminar a su lado.'))
