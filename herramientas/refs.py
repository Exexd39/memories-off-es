"""refs.py : quién usa cada texto del programa (punteros en datos y parejas lui/addiu en código)"""
import os,sys,struct,re; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
B=0x8900000-0x54; FT=0x89b1970; DT=0x89b29cc; FD=0x8a158e0
def carga(): return open(R+'/trabajo/iso/PSP_GAME/SYSDIR/BOOT.BIN','rb').read()
def refs(d):
    """{dirección: [('d',posición) | ('c',lui,addiu)]}"""
    out={}; W=struct.unpack_from('<%dI'%((FD-0x8900000)//4),d,0x54)
    for i in range((DT-0x8900000)//4,len(W)):
        if DT<=W[i]<FD: out.setdefault(W[i],[]).append(('d',0x8900000+4*i))
    n=(FT-0x8900000)//4; reg={}; 
    def dest(w):
        op=w>>26
        if op==0:
            f=w&63
            return None if f in(8,24,25,26,27,17,19) else w>>11&31
        if op in(1,2,3,4,5,6,7,40,41,42,43,46,20,21,22,23,56,57,61,62,53,54,63): return 31 if op==3 else None
        return w>>16&31
    # objetivos de salto: ahí no se borra nada (se acepta el último lui del registro en 64 instrucciones)
    for i in range(n):
        w=W[i]; op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; s=im-65536 if im&0x8000 else im
        if op==15: reg[rt]=(im<<16,i); continue
        if op in(9,13) and rs in reg and i-reg[rs][1]<400:
            v,j=reg[rs]; a=(v+s)&0xffffffff if op==9 else v|im
            if DT<=a<FD: out.setdefault(a,[]).append(('c',0x8900000+4*j,0x8900000+4*i))
            if rt!=rs: reg.pop(rt,None)
            else: reg.pop(rt,None)
            continue
        if w==0x03e00008: # jr ra: la función termina (después del hueco de retardo)
            fin=i+1
        t=dest(w)
        if t and t in reg: reg.pop(t)
    return out
def funcion(d,a):
    """principio aproximado de la función que contiene a"""
    p=a-B
    while p>0x54:
        p-=4
        if struct.unpack_from('<I',d,p)[0]==0x03e00008: return p+B+8
    return 0x8900000
if __name__=='__main__':
    d=carga(); X=refs(d); pat=sys.argv[1] if len(sys.argv)>1 else '.'
    p=DT-B; seen=0; F={}
    while p<FD-B:
        e=d.index(b'\0',p); s=d[p:e]; a=p+B
        try: t=s.decode('cp932')
        except Exception: t=None
        if t and len(s)>3 and re.search('[\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]',t) and re.search(pat,t):
            r=X.get(a,[]); q=[]
            for y in r:
                if y[0]=='d': q.append('d%x'%y[1])
                else: q.append('c%x(f%x)'%(y[2],funcion(d,y[2])))
            print('%x|%s|%s'%(a,t[:70],' '.join(q[:4])+(' +%d'%(len(q)-4) if len(q)>4 else '')))
        p=e+1
