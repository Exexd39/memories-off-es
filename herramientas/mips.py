"""Ensamblador mínimo de MIPS para los parches."""
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
I={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14,'lb':32,'lh':33,'lw':35,'lbu':36,'lhu':37,'sb':40,'sh':41,'sw':43}
F={'addu':33,'subu':35,'and':36,'or':37,'xor':38,'slt':42,'sltu':43}
def num(x): return int(x,0)
def arma(txt,base):
    L={}; ls=[]
    for l in txt.strip().split('\n'):
        l=l.split(';')[0].strip()
        if not l: continue
        if l.endswith(':'): L[l[:-1]]=base+4*len(ls); continue
        ls.append(l)
    dst=lambda x:L[x] if x in L else num(x)
    out=[]
    for k,l in enumerate(ls):
        pc=base+4*k; op,_,a=l.partition(' '); a=[x.strip() for x in a.replace('(',',').replace(')','').split(',')] if a else []
        if op=='nop': w=0
        elif op=='jr': w=R[a[0]]<<21|8
        elif op in('j','jal'): w=({'j':2,'jal':3}[op]<<26)|(dst(a[0])>>2&0x3ffffff)
        elif op in('beq','bne'): w=({'beq':4,'bne':5}[op]<<26)|R[a[0]]<<21|R[a[1]]<<16|((dst(a[2])-pc-4)>>2&0xffff)
        elif op=='lui': w=15<<26|R[a[0]]<<16|num(a[1])&0xffff
        elif op in('sll','srl'): w=R[a[1]]<<16|R[a[0]]<<11|num(a[2])<<6|{'sll':0,'srl':2}[op]
        elif op=='move': w=R[a[1]]<<21|R[a[0]]<<11|33
        elif op in F: w=R[a[1]]<<21|R[a[2]]<<16|R[a[0]]<<11|F[op]
        elif op in('lb','lh','lw','lbu','lhu','sb','sh','sw'): w=I[op]<<26|R[a[2]]<<21|R[a[0]]<<16|num(a[1])&0xffff
        elif op in I: w=I[op]<<26|R[a[1]]<<21|R[a[0]]<<16|num(a[2])&0xffff
        else: raise ValueError(l)
        out.append(w)
    return out
