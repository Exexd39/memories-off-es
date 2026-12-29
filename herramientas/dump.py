"""dump.py ESCENA [desde [hasta]] : muestra el japonés para traducir.
n|texto   (sin el cierre ni los códigos finales); '+' al final = la línea siguiente sigue en la misma ventana;
'=' delante = frase ya traducida en otra escena (se copia sola, se muestra para dar contexto); 'op' = opción"""
import sys,os,re,json,glob; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
from scn import lee
FIN=re.compile(r'((?:%[KNPVOWpD]|%T\d\d)*)$')
def escena(n):
    d=open(f'{R}/trabajo/mac/{n}.SCN','rb').read(); t,r=lee(d); return d,t,r
def lineas(n):
    """[(i, tipo, nombre, abre, cuerpo, cierra, códigos finales, japonés)]"""
    out=[]
    for i,(o,b,x,k) in enumerate(escena(n)[2]):
        s=b.decode('cp932'); m=FIN.search(s); c=s[:m.start()]; f=m[1]; nom=ab=ci=''
        q=re.match(r'^([^「『（%、。……ー]{1,10}?)?([「『（])',c)
        if k=='t' and q and (q[1] is None or q[1] in NOM):
            nom,ab=q[1] or '',q[2]; c=c[q.end():]; z={'「':'」','『':'』','（':'）'}[ab]
            if c.endswith(z): c,ci=c[:-1],z
        out.append((i,k,nom,ab,c,ci,f,s))
    return out
def nombres():
    d=open(R+'/trabajo/init.dec','rb').read(); i=0x5760; r=[]
    for _ in range(163): e=d.index(b'\0',i); r.append(d[i:e].decode('cp932')); i=e+1
    return r
NOM=nombres()
def leeguion(p):
    r={}
    for l in open(p,encoding='utf-8').read().split('\n'):
        m=re.match(r'^(\d+)\|(.*)$',l)
        if m: r[int(m[1])]=m[2]
    return r
def vacia(c): return not re.search(r'[^\s　⑳%N…―ー、。！？!?・♪～〜]',re.sub(r'%(?:LC|LR|LL|FS|FE|N)','',c))
def memoria(sin=None):
    M={}
    for p in sorted(glob.glob(R+'/texto/guion/*.txt')):
        n=os.path.basename(p)[:-4]
        if n==sin: continue
        g=leeguion(p)
        for L in lineas(n):
            if L[0] in g: M.setdefault((L[1],L[2],L[3],L[4]),g[L[0]])
    return M
if __name__=='__main__':
    n=sys.argv[1]; a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else 10**6
    M=memoria(n); vis=set(); u=None
    for i,k,nom,ab,c,ci,f,s in lineas(n):
        if not a<=i<b or not c: continue
        cl=(k,nom,ab,c); eq=cl in M or cl in vis; vis.add(cl)
        t=c.replace('%N','').replace('……','…')
        if eq: t=t[:14]
        print(('=' if eq else '')+('op' if k=='o' else '')+f'{i}|'+(nom+ab if ab else '')+t+(('+' if f.endswith('N') else '') if k=='t' else ''))
