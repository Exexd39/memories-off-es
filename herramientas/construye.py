"""Arma la ISO en español:  python3 herramientas/construye.py [--solo-textos]"""
import os,sys,re,glob,subprocess,struct,shutil,json; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
from concurrent.futures import ThreadPoolExecutor
import letras,boot_es,dump,imagenes; from letras import codifica,mide; from scn import u16
S=R+'/salida/partes'; ISO=R+'/trabajo/iso/PSP_GAME/'; DATA=ISO+'USRDIR/DATA/'
W=452; MAXL=3; AV=[]
def avisa(*a): AV.append(' '.join(map(str,a)))
def comillas(t,dentro):
    a,c=('‘','’') if dentro else ('“','”'); o='';ab=False
    for ch in t:
        if ch=='"': o+=c if ab else a; ab=not ab
        else: o+=ch
    if ab and t.count('"')==1 and t.endswith('"'): return t[:-1]+c   # cierra una cita abierta antes
    if ab and t.count('"')==1 and t[0]=='"': return o   # cita que se cierra en la línea siguiente
    if ab: avisa('comilla sin cerrar:',t)
    return o
CODS=r'T\d\d|LC|LR|LL|FS|FE|C[0-9A-F]{4}|[KNPVOWp]'; COD=re.compile('%(?:'+CODS+')'); PCT=re.compile('%(?!'+CODS+')')   # un % suelto se escribe con el signo ancho
def limpio(s): return COD.sub('',s)
def corta(t,w=W,pri=0):
    """reparte en líneas de w píxeles; respeta los %N puestos a mano"""
    L=[]
    for par in t.split('%N'):
        l=''
        for p in par.split(' '):
            q=l+' '+p if l else p
            if l and mide(limpio(q).replace('％%','％'))+(pri if not L else 0)>w: L.append(l); l=p
            else: l=q
        L.append(l)
    return L
def equilibra(L): return L
def puntos(c): return c.replace('…','...').replace('―','—').replace('ー','—').replace('、',',').replace('。','.').replace('！','!').replace('？','?').replace('・','·').replace('〜','～').replace('　',' ')
NOMES={}
for l in open(R+'/texto/nombres.txt',encoding='utf-8').read().split('\n'):
    if '=' in l: a,b=l.split('=',1); NOMES[a]=b
NOVELA=('AF0',); PAG=10
def alto(x,g): return max(1,x.count('%N')+(1 if limpio(x.replace('%N','')).strip() else 0)) if limpio(x.replace('%N','')).strip() else (x+g).count('%N')
def paginas(n,LS,nuevos):
    """After Story: texto a pantalla completa (10 líneas). Centra cada página y la parte en dos si no cabe"""
    def margen(k): return {1:5,2:4,3:3,4:3,5:2,6:2,7:1,8:1}.get(k,0)
    g=[]
    for (i,k,nom,ab,c,ci,f,s) in LS:
        x,z=nuevos[i]
        if k=='o' or z is None or '%LC' in s or 'P' in f: g=[]; continue
        g.append(i)
        if '%O' not in f: continue
        esp=[j for j in g if not limpio(nuevos[j][0].replace('%N','')).strip()]; tx=[j for j in g if j not in esp]
        h={j:alto(*nuevos[j]) for j in g}; pad=g[0] if g[0] in esp else None; cu=g[1:] if pad is not None else g
        t=sum(h[j] for j in cu)
        if t<=PAG:
            if pad is not None: m=margen(t); nuevos[pad]=('%N'*m,'')
        elif tx:
            # se parte por el texto que deje las dos mitades más parejas
            m,q=min((abs(t-2*sum(h[j] for j in cu[:q])),q) for q in range(1,len(cu)) if cu[q-1] in tx) if len(cu)>1 else (0,0)
            if not q or max(sum(h[j] for j in cu[:q]),sum(h[j] for j in cu[q:]))>PAG: avisa(n,g[0],'página muy larga:',t,'líneas'); g=[]; continue
            A,B=cu[:q],cu[q:]; ta=sum(h[j] for j in A)
            while B and B[0] in esp: nuevos[B[0]]=('',''); B=B[1:]
            tb=sum(h[j] for j in B); u=A[-1]
            if pad is not None: nuevos[pad]=('%N'*margen(ta),'')
            y,z=nuevos[u]; nuevos[u]=(y,z.replace('%N','%O')); y,z=nuevos[B[0]]; nuevos[B[0]]=('%N'*margen(tb)+y,z)
            CORTES.append((n,u,ta,tb))
        g=[]
CORTES=[]
def arma_escena(n,G):
    """-> bytes de la escena nueva"""
    d,t,r=dump.escena(n); LS=dump.lineas(n); M=dump.MEM; vis={}
    nuevos={}; falta=0; cur=0; prev=None; ig=None
    for (i,k,nom,ab,c,ci,f,s) in LS:
        if i in G: tr=G[i]; vis[(k,nom,ab,c)]=tr
        elif (k,nom,ab,c) in vis: tr=vis[(k,nom,ab,c)]
        elif (k,nom,ab,c) in M: tr=M[(k,nom,ab,c)]
        elif dump.vacia(c): tr=puntos(c)
        else: falta+=1; tr=None
        if tr: tr=PCT.sub('％',tr)
        if k=='o':
            nuevos[i]=(s if tr is None else re.match(r'[○×△]?',s)[0]+comillas(tr,False),''); continue
        if tr is None: nuevos[i]=(s,None); cur=0; prev=None; continue
        if tr=='' and not c: nuevos[i]=(s,None); continue
        if COD.findall(re.sub(r'%N','',tr))!=[x for x in COD.findall(c) if x!='%N']: avisa(n,i,'códigos distintos:',c,'|',tr)
        nvl='O' in f or '%LC' in c or 'O' in (ig or '')
        a,z=(ab,ci) if ab else ('','')
        # pensamientos y citas: si la traducción ya trae sus comillas o paréntesis no se repiten
        if (ab=='『' and (tr[:1]=='"' or not ci)) or (ab=='（' and (tr[:1]=='(' or not ci)): a=z=''
        tr=comillas(tr,bool(a))
        if nom and nom not in NOMES and n!='SHORTCUT': avisa('nombre sin traducir',nom)
        L=corta(a+tr+z)
        if '%LC' in c: nuevos[i]=((NOMES.get(nom,nom) if nom else '')+a+tr+z,f); continue
        nl=len(L)
        if n[:3] in NOVELA and 'P' not in f:   # página completa: la reparte paginas()
            nuevos[i]=((NOMES.get(nom,nom) if nom else '')+'%N'.join(L),f); cur=0; prev=None; continue
        if cur+nl>MAXL and prev is not None and cur:
            x,g=nuevos[prev]; nuevos[prev]=(x,g.replace('%N','%P')); cur=0
        if nl>MAXL:      # demasiado para una ventana: se parte por la última frase que quepa
            txt=[]; 
            while len(L)>MAXL:
                j=' '.join(L[:MAXL]); q=max(j.rfind(x) for x in('. ','! ','? ','; '))
                if q>len(j)*.4: resto=j[q+2:]+' '+' '.join(L[MAXL:]); txt.append('%N'.join(corta(j[:q+1])))
                else:
                    q=j.rfind(', ')
                    if q<len(j)*.4: q=j.rfind(' ')-1
                    resto=j[q+2:]+' '+' '.join(L[MAXL:]); txt.append('%N'.join(corta(j[:q+1])))
                L=corta(resto)
            avisa(n,i,'partido en',len(txt)+1,'ventanas:',tr[:60])
            nuevos[i]=((NOMES.get(nom,nom) if nom else '')+'%K%P'.join(txt+['%N'.join(L)]),f); nl=len(L)
        else: nuevos[i]=((NOMES.get(nom,nom) if nom else '')+'%N'.join(L),f)
        cur=0 if 'P' in f or 'O' in f else cur+nl
        prev=i if f.endswith('%K%N') else None
    if n[:3] in NOVELA: paginas(n,LS,nuevos)
    # armado: primero las opciones (su posición es de 16 bits), después el texto
    code=bytearray(d[:t]); out=bytearray(); orden=[i for i in range(len(r)) if r[i][3]=='o']+[i for i in range(len(r)) if r[i][3]!='o']
    for i in orden:
        x,g=nuevos[i]; b=codifica(x+(g or '')) if g is not None else r[i][1]
        p=t+len(out)
        for q in r[i][2]:
            struct.pack_into('<H',code,q,p&0xffff)
            if r[i][3]=='t': assert code[q-2]==0x1f; code[q-1]=p>>16
            else: assert p<65536
        out+=b+b'\0'
    assert t+len(out)+12<0x20000,n
    return bytes(code+out+d[-12:]),falta,len(LS)
def corre(*a): subprocess.run(a,check=True,stdout=subprocess.DEVNULL)
def init():
    d=bytearray(open(R+'/trabajo/init.dec','rb').read())
    ps=struct.unpack_from('<%dI'%(len(d)//4),d,0)
    # nombres y títulos: van al final, y se cambian los punteros
    T={}
    for l in open(R+'/texto/titulos.txt',encoding='utf-8').read().split('\n') if os.path.exists(R+'/texto/titulos.txt') else []:
        if '=' in l and not l.startswith('#'): a,b=l.split('=',1); T[a]=b
    i=0x5760; n=0; fin=0x7a99; fin2=0xdeb2
    while i<fin2:
        e=d.index(b'\0',i); s=d[i:e].decode('cp932')
        x=NOMES.get(s) if n<163 else T.get(s)
        if x is not None:
            q=[4*k for k,v in enumerate(ps) if v==i and 4*k<0x5760]
            b=codifica(x)+b'\0' if n<163 else b''.join(bytes([c,0x20]) if c<0x80 or 0xa0<=c<0xe0 else bytes([c]) for c in codifica(x))+b'\0'
            while len(d)%4: d.append(0)
            for k in q: struct.pack_into('<I',d,k,len(d))
            if q: d+=b
            else: avisa('sin puntero',s)
        i=e+1; n+=1
        if fin<=i<0xdb4c: i=0xdb4c      # nombres de los finales
    while len(d)%4: d.append(0)
    return bytes(d)
def atajos():
    """lista de atajos: 17 fichas de 48 bytes (título, descripción, guion); los textos nuevos van al final"""
    d=bytearray(open(R+'/trabajo/mac/SHORTCUT01.SCN','rb').read()); cola=d[-12:]; d=d[:-12]; T={}
    for l in open(R+'/texto/atajos.txt',encoding='utf-8').read().split('\n'):
        if '=' in l and not l.startswith('#'): a,b=l.split('=',1); T[int(a)]=b
    doble=lambda x:b''.join(bytes([c,0x20]) if c<0x80 or 0xa0<=c<0xe0 else bytes([c]) for c in codifica(x))
    for n in range(34):
        x=comillas(PCT.sub('％',T.get(n,'')),False)
        if not x: avisa('atajo sin traducir',n); continue
        L=[x] if n<17 else corta(x,ATAJO)
        if len(L)>4 or max(mide(y) for y in L)>(340 if n<17 else ATAJO): avisa('atajo demasiado largo',n,len(L),[mide(y) for y in L])
        struct.pack_into('<H',d,n%17*48+n//17*2,len(d)); d+=b'%N'.join(doble(y) for y in L)+b'\0'
    assert len(d)<65000
    return bytes(d+cola)
ATAJO=305
def main():
    os.makedirs(S+'/mac',exist_ok=True)
    for f in os.listdir(S+'/mac'): os.remove(S+'/mac/'+f)
    dump.MEM=dump.memoria(); F=T=0; hechas=[]
    for p in sorted(glob.glob(R+'/trabajo/mac/*.SCN')):
        n=os.path.basename(p)[:-4]
        if n.startswith('DBG') or os.path.getsize(p)<400 or dump.escena(n)[1] is None: continue
        g=R+f'/texto/guion/{n}.txt'; G=dump.leeguion(g) if os.path.exists(g) else {}
        b,fa,tt=arma_escena(n,G); F+=fa; T+=tt
        open(S+f'/mac/{n}.SCN','wb').write(b); hechas.append((n,len(b)))
    open(S+'/mac/SHORTCUT01.SCN','wb').write(atajos()); hechas.append(('SHORTCUT01',0))
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda x:corre(R+'/bin/compressbip',S+f'/mac/{x[0]}.SCN',S+f'/mac/{x[0]}.BIP'),hechas))
    for n,_ in hechas: os.remove(S+f'/mac/{n}.SCN')
    corre('python3',R+'/herramientas/afs_replace.py',DATA+'MAC_M1.AFS',S+'/MAC_M1.AFS',S+'/mac')
    open(S+'/INIT.dec','wb').write(init()); corre(R+'/bin/compressbip',S+'/INIT.dec',S+'/INIT_M1.BIN')
    open(S+'/BOOT.BIN','wb').write(boot_es.parcha(open(ISO+'SYSDIR/BOOT.BIN','rb').read(),avisa))
    open(S+'/JIS2UCS.BIN','wb').write(letras.jis2ucs(open(DATA+'CCC/JIS2UCS.BIN','rb').read()))
    open(S+'/JP8.PGF','wb').write(letras.pgf(open(DATA+'FONT/JP8.PGF','rb').read()))
    D='/PSP_GAME/USRDIR/DATA/'; IM=[x for a in imagenes.aplica(DATA,S) for x in (D+a,S+'/'+a)]
    o=R+'/salida/Memories_Off_ES.iso'; corre('cp','--reflink=auto',R+'/juego_og/original.iso',o+'.nueva')
    corre('python3',R+'/herramientas/iso_patch.py',o+'.nueva',D+'MAC_M1.AFS',S+'/MAC_M1.AFS',D+'INIT_M1.BIN',S+'/INIT_M1.BIN','/PSP_GAME/SYSDIR/BOOT.BIN',S+'/BOOT.BIN','/PSP_GAME/SYSDIR/EBOOT.BIN',S+'/BOOT.BIN',D+'CCC/JIS2UCS.BIN',S+'/JIS2UCS.BIN',D+'FONT/JP8.PGF',S+'/JP8.PGF',*IM)
    os.replace(o+'.nueva',o)
    print(f'{T-F} de {T} textos en español ({100*(T-F)/T:.1f} %), {len(AV)} avisos; escena más grande {max(hechas,key=lambda x:x[1])}')
    open(R+'/salida/avisos.txt','w').write('\n'.join(AV))
if __name__=='__main__': main()
