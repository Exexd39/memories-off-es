"""Lee las letras de una fuente PGF (medidas y dibujo)."""
import struct
class PGF:
    def __init__(s,p):
        d=s.d=open(p,'rb').read()
        s.off,s.hsz=struct.unpack_from('<HH',d,0)
        s.rev,s.ver,s.cmlen,s.cplen,s.cmb,s.cpb=struct.unpack_from('<6i',d,8)
        o=0x20+4+16+1+64+64+1
        s.first,s.last=struct.unpack_from('<HH',d,o); o+=4+26
        s.asc=struct.unpack_from('<6i',d,o); o+=24+8+8
        s.maxg=struct.unpack_from('<HH',d,o); o+=4+2
        s.nd,s.nx,s.ny,s.na=d[o:o+4]; o+=4+102
        s.shlen,s.shb=struct.unpack_from('<ii',d,o)
        p=s.off+s.hsz
        def tab(n):
            nonlocal p
            r=[struct.unpack_from('<ii',d,p+8*i) for i in range(n)]; p+=8*n; return r
        s.dim,s.xa,s.ya,s.adv=tab(s.nd),tab(s.nx),tab(s.ny),tab(s.na)
        al=lambda n:((n+31)&~31)//8
        s.sh=p; p+=al(s.shlen*s.shb); s.cm=p; p+=al(s.cmlen*s.cmb); s.cp=p; p+=al(s.cplen*s.cpb); s.gd=p
    def bits(s,base,pos,n):
        b=base*8+pos; a=b>>3; return int.from_bytes(s.d[a:a+8],'little')>>(b&7)&((1<<n)-1)
    def glifo(s,c):
        if not s.first<=c<=s.last: return None
        i=s.bits(s.cm,(c-s.first)*s.cmb,s.cmb)
        if i>=s.cplen: return None
        q=[s.bits(s.cp,i*s.cpb,s.cpb)*32]
        def g(n,sg=False):
            v=s.bits(s.gd,q[0],n); q[0]+=n
            return v-(1<<n) if sg and v>>(n-1) else v
        r=dict(idx=i,ptr=q[0]//8+s.gd); g(14); r['w']=g(7); r['h']=g(7); r['l']=g(7,1); r['t']=g(7,1); f=r['f']=g(6); g(7); g(9)
        def m(bit,tab): return tab[g(8)] if f&bit else (g(32,1),g(32,1))
        r['dim']=m(4,s.dim); r['x']=m(8,s.xa); r['y']=m(16,s.ya); r['adv']=m(32,s.adv); r['data']=q[0]//8+s.gd
        return r
    def dibujo(s,g):
        w,h=g['w'],g['h']; px=[];pos=g['data']*8-0; b=0
        n=w*h
        while len(px)<n:
            k=s.bits(0,pos,4); pos+=4
            if k<8:
                v=s.bits(0,pos,4); pos+=4; px+= [v]*(k+1)
            else:
                for _ in range(16-k): px.append(s.bits(0,pos,4)); pos+=4
        px=px[:n]
        if g['f']&3==1: return [px[y*w:(y+1)*w] for y in range(h)]
        return [[px[x*h+y] for x in range(w)] for y in range(h)]
