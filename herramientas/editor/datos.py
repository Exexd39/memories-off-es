"""Textos de Memories Off en español: leer, revisar, guardar y deshacer.

Usa las mismas funciones que arman la ISO (corte de línea, letra, límites): lo que enseña la vista previa es lo
que se escribe en el juego. Los archivos son los de siempre: texto/guion/*.txt (historia y decisiones),
nombres.txt, titulos.txt, menus.txt, atajos.txt e imagenes/es/*.png.
"""
import collections,glob,json,os,re,shutil,struct,sys,threading,time
RAIZ=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,RAIZ+'/herramientas')
import construye as C, dump, letras, menus, refs   # noqa: E402
TX=RAIZ+'/texto/'; ESTADO=RAIZ+'/trabajo/editor'; HIST=ESTADO+'/historial.jsonl'; VISTOS=TX+'revisados.json'
IMG=RAIZ+'/imagenes/'
candado=threading.RLock()
class Conflicto(Exception): pass
RUTAS=[('PRO','Prólogo'),('PURE','Historia Pure'),('MO','Ruta común'),('YU','Ruta de Yue'),('MI','Ruta de Minamo'),('KA','Ruta de Kaoru'),('SI','Ruta de Shion'),('KO','Ruta de Koyomi'),
 ('AF','Epílogos'),('AP','Historia extra'),('BAD','Final corto')]
QUE={'%K':'espera a que pulses ○','%P':'ventana nueva','%O':'página nueva','%V':'espera a que termine la voz','%W':'espera','%p':'ventana nueva','%LC':'texto centrado','%LR':'texto a la derecha','%LL':'texto a la izquierda',
 '%FS':'empieza el texto que sale de golpe','%FE':'termina el texto que sale de golpe','%s':'aquí el juego pone un dato'}
def que(v): return QUE.get(v) or ('pausa' if v[1]=='T' else 'color de la letra' if v[1]=='C' else 'código del juego')
VAR=re.compile(r'%(?:T\d\d|LC|LR|LL|FS|FE|C[0-9A-F]{4}|[KPVOWps])')
JP=re.compile('[\u3040-\u30fa\u30fc-\u30ff\u4e00-\u9fff]')

def leer(p): return open(p,encoding='utf-8').read().split('\n')
def escribir(p,s):
    with open(p+'.tmp','w',encoding='utf-8') as f: f.write(s)
    os.replace(p+'.tmp',p); _fechas.clear()

# ---- modelo fijo (sale del juego original) ----
LIN={}      # escena -> líneas
def _clave(L): return (L[1],L[2],L[3],L[4])
def _pares(p):
    """[(n.º de línea del archivo, original, español)] de los archivos original=español"""
    return [(n,*l.split('=',1)) for n,l in enumerate(leer(p)) if '=' in l and l[0]!='#']
KV={'men':'menus.txt','tit':'titulos.txt','nom':'nombres.txt','ata':'atajos.txt'}
def _modelo():
    docs=collections.OrderedDict(); filas={}
    def doc(i,grupo,titulo): return docs.setdefault(i,dict(id=i,grupo=grupo,titulo=titulo,lugar='',ks=collections.OrderedDict()))
    # menús: una parte por cada encabezado del archivo
    tit='Menús'; P={n:(a,b) for n,a,b in _pares(TX+'menus.txt')}; h=0
    for n,l in enumerate(leer(TX+'menus.txt')):
        if n and l[:1]=='#': h+=1; tit=l.strip('# ').split('(')[0].strip().split(':')[0]; tit=tit[:1].upper()+tit[1:]
        elif n in P: doc(f'men:{h}','menus',tit)['ks'][str(n)]=1; filas['men',str(n)]=dict(tipo='menu',jp=P[n][0],quien='')
    for c,t in (('tit','Títulos de capítulo y finales'),('nom','Nombres de personajes'),('ata','Lista de atajos')):
        o=None
        if c=='ata':
            d=open(RAIZ+'/trabajo/mac/SHORTCUT01.SCN','rb').read(); o=[]
            for k in range(34): p=struct.unpack_from('<H',d,k%17*48+k//17*2)[0]; o.append(d[p:d.index(b'\0',p)].decode('cp932'))
        for n,a,b in _pares(TX+KV[c]):
            doc(c+':0','menus',t)['ks'][str(n)]=1
            filas[c,str(n)]=dict(tipo={'tit':'titulo','nom':'nombre'}.get(c) or ('titulo' if int(a)<17 else 'descripcion'),jp=o[int(a)] if o else a,quien='')
    # lo que se queda como en el original: equipo y letras de las canciones
    og=refs.carga(); T=menus.lee(); vis=set()
    for a,(s,n) in sorted(menus.cadenas(og).items()):
        if (0x89fbf80<=a<0x89fe800 or 0x8a12f00<=a<0x8a14600) and s not in T and s not in vis and len(JP.findall(s))>1 and '\x1b' not in s and not re.search('[｡-ﾟ]',s):
            vis.add(s); k=str(len(vis)); doc('fijo:0','menus','No se toca')['ks'][k]=1; filas['fijo',k]=dict(tipo='fijo',jp=s,quien='')
    doc('img:0','menus','Dibujos y letreros')
    # escenas
    orden=[]
    for p in glob.glob(RAIZ+'/trabajo/mac/*.SCN'):
        n=os.path.basename(p)[:-4]
        if n.startswith(('DBG','SHORTCUT','ROLL')) or os.path.getsize(p)<400 or dump.escena(n)[1] is None: continue
        r=next((i for i,(x,_) in enumerate(RUTAS) if n.startswith(x)),99); orden.append((r,n))
    for r,n in sorted(orden):
        LIN[n]=dump.lineas(n); d=None
        for L in LIN[n]:
            if not L[4] or dump.vacia(L[4]): continue
            d=doc('esc:'+n,'escenas',n); d['lugar']=RUTAS[r][1] if r<99 else ''; k=f'{n}.{L[0]}'; d['ks'][k]=1
            filas['esc',k]=dict(tipo='opcion' if L[1]=='o' else 'novela' if n[:3] in C.NOVELA else 'dialogo',jp=L[7],quien=L[2],L=L)
    return docs,filas
DOCS,FILAS=_modelo(); DOCS.move_to_end('fijo:0')
ORDEN=sorted(LIN)

# ---- textos en español, con la hora de cada archivo para notar cambios hechos a mano ----
_cache={}
_fechas={}; FRESCO=.5      # las fechas de los archivos se miran como mucho dos veces por segundo; al guardar, enseguida
def _hora(F):
    q=F if type(F) is tuple else tuple(F); t=time.monotonic(); v=_fechas.get(q)
    if not v or t-v[0]>FRESCO: v=_fechas[q]=(t,tuple(os.stat(f).st_mtime_ns if os.path.exists(f) else 0 for f in q))
    return v[1]
def guion(n):
    p=TX+f'guion/{n}.txt'; m=_hora([p])
    if _cache.get(n,(0,))[0]!=m: _cache[n]=(m,dump.leeguion(p) if m[0] else {})
    return _cache[n][1]
_or=[None,{},{}]; _todos=[]
def origenes():
    """de qué línea escrita sale cada texto (las frases repetidas se escriben una sola vez)"""
    if not _todos: _todos.append(tuple(TX+f'guion/{n}.txt' for n in ORDEN))
    m=_hora(_todos[0])
    if _or[0]!=m:
        M={}; O={}; V=collections.Counter()
        for n in ORDEN:
            G=guion(n)
            for L in LIN[n]:
                if L[0] in G: M.setdefault(_clave(L),(n,L[0]))
        for n in ORDEN:
            G=guion(n); vis={}
            for L in LIN[n]:
                q=_clave(L); o=(n,L[0]) if L[0] in G else vis.get(q) or M.get(q)
                if o: vis[q]=o; O[f'{n}.{L[0]}']=o; V[o]+=1
        _or[:]=[m,O,V]
    return _or[1],_or[2]
def pares(c):
    p=TX+KV[c]; m=_hora([p])
    if _cache.get(c,(0,))[0]!=m: _cache[c]=(m,{str(n):b for n,a,b in _pares(p)})
    return _cache[c][1]
def crudo(c,k):
    if c in('fijo','img'): return ''
    if c=='esc': o=origenes()[0].get(k); return guion(o[0])[o[1]] if o else ''
    return pares(c).get(k,'')
def veces(c,k): return origenes()[1][origenes()[0][k]] if c=='esc' and k in origenes()[0] else 1
def a_ventana(s): return s.replace('%N','\n').replace('\\n','\n')
def a_archivo(c,k,s):
    s=s.replace('\r','')
    if c=='men' and '\\n' in FILAS[c,k]['jp']: return s.replace('\n','\\n')
    return s.replace('\n','%N')

# ---- revisión y vista previa ----
LETRAS=set(map(chr,range(32,127)))|set(letras.ESP)|{'\n'}
def arma(c,k,arch):
    """-> líneas tal como las arma el constructor, ancho disponible, máximo de líneas"""
    f=FILAS[c,k]; t=f['tipo']; tr=C.PCT.sub('％',arch) if c!='men' else arch; C.AV.clear()
    if t in('dialogo','novela'):
        _,_,nom,ab,cu,ci,fi,s=f['L']; a,z=(ab,ci) if ab else ('','')
        if (ab=='『' and (tr[:1]=='"' or not ci)) or (ab=='（' and (tr[:1]=='(' or not ci)): a=z=''
        tr=a+C.comillas(tr,bool(a))+z; L=C.corta(tr) if '%LC' not in cu else tr.split('%N')
        # lo que sigue en la misma ventana cuenta para las 3 líneas
        return [x.translate(BONITO) for x in L],C.W,C.PAG if t=='novela' else C.MAXL
    tr=C.comillas(tr,False)
    if t=='descripcion': return C.corta(tr,C.ATAJO),C.ATAJO,4
    if t=='opcion': return [tr],400,1
    if t=='titulo': return tr.split('%N'),340,1
    if t=='nombre': return [tr],145,1
    jp=re.split(r'%N|\\n',f['jp']); w=max(sum(letras.T81[0x40] if x in '　⑳' else 14 if ord(x)>255 else letras.mide(x) for x in l) for l in jp)
    return re.split(r'%N|\\n',tr),w,len(jp)
BONITO=str.maketrans({'「':'“','」':'”','『':'“','』':'”','（':'(','）':')'})
def mide(l): return letras.mide(re.sub('%s','000',C.limpio(l)))
_rev={}; _uno=threading.RLock()
def revisa(c,k,es):
    """-> (líneas que se verán, ancho, máximo de líneas, ancho mayor, problemas[(nivel, mensaje)])"""
    q=(c,k,es)
    if q not in _rev:
        with _uno:                      # el constructor guarda sus avisos en una lista común: de a uno
            if len(_rev)>90000: _rev.clear()
            r=_rev[q]=_revisa(c,k,es)
    else: r=_rev[q]
    L,col,mx,an,P=r
    if P and all(n=='aviso' for n,_ in P) and vistos().get(f'{c}:{k}')==a_archivo(c,k,es): P=[]
    return L,col,mx,an,P
def _tanda(Q): return [(q,_revisa(*q)) for q in Q]
def calienta():
    """revisa todo el juego al abrir, repartido entre los núcleos, para que la página no espere"""
    import multiprocessing as mp
    Q=[(c,k,a_ventana(crudo(c,k))) for c,k in DUENO]; n=max(1,min(8,(os.cpu_count() or 2)-1))
    with mp.get_context('fork').Pool(n) as p:
        for r in p.imap_unordered(_tanda,[Q[i:i+600] for i in range(0,len(Q),600)]): _rev.update(r)
def _revisa(c,k,es):
    f=FILAS[c,k]; t=f['tipo']; P=[]; arch=a_archivo(c,k,es)
    if t=='fijo': return [f['jp']],None,None,None,[]
    if not es.strip() and f['jp'].strip('　 '): return [''],None,None,0,[('error','Está vacío.')]
    raras=[]
    for ch in dict.fromkeys(es):
        if ch in LETRAS or ch in f['jp']: continue
        try: ch.encode('cp932'); japo=True
        except UnicodeEncodeError: japo=False
        raras.append((ch,japo))
    x=' '.join(ch for ch,j in raras if not j)
    if x: return [es],None,None,None,[('error','El juego no tiene estas letras: '+x)]
    if raras: P.append(('aviso','Letras japonesas en el texto: '+' '.join(ch for ch,_ in raras)))
    if c=='esc' and re.match(r'\d+\|',es): P.append(('error','No puede empezar con un número y |.'))
    va,vb=collections.Counter(VAR.findall(f['L'][4] if c=='esc' else f['jp'])),collections.Counter(VAR.findall(es))
    for v in dict.fromkeys([*va,*vb]):
        if va[v]!=vb[v]: P.append(('error' if v in('%s','%LC','%LR','%LL','%FS','%FE') or v[1]=='C' else 'aviso',f'{"Falta" if vb[v]<va[v] else "Sobra"} {v} ({que(v)}). En el original sale {va[v]} {"vez" if va[v]==1 else "veces"}.'))
    try: L,col,mx=arma(c,k,arch)
    except Exception as e: return [es],None,None,None,[('error',f'No se puede armar: {e}')]
    if any('comilla' in a for a in C.AV): P.append(('aviso','Hay una comilla " sin pareja.'))
    an=max(map(mide,L))
    if t=='dialogo' and len(L)>mx: P.append(('aviso',f'Ocupa {len(L)} líneas y caben {mx}: el juego lo mostrará en {-(-len(L)//mx)} ventanas.'))
    if t=='novela' and len(L)>mx: P.append(('error',f'Ocupa {len(L)} líneas y en la página caben {mx}.'))
    if t in('opcion','titulo','nombre','descripcion') and len(L)>mx: P.append(('error',f'Ocupa {len(L)} líneas y {"cabe" if mx==1 else "caben"} {mx}.'))
    if t=='menu':
        if ('%N' in f['jp'] or '%N' in arch) and len(L)!=mx: P.append(('error' if '%Nはい%N' in f['jp'] or f['jp'].startswith('－') else 'aviso',f'Tiene {len(L)} líneas y el original {mx}.'))
        if an>max(col*1.45,col+90) and an>300: P.append(('aviso','Es bastante más ancho que el original: puede salirse del recuadro.'))
    elif an>col: P.append(('error',f'Se pasa del ancho: mide {an} y caben {col}.'))
    s=C.limpio(es)
    if s.count('¿')!=s.count('?') or s.count('¡')!=s.count('!'):
        if t!='menu' and not re.search(r'¡¿[^?!]*[?!]+|¿¡[^?!]*[?!]+|[?!]{2}|\?\?',s) and not (c=='esc' and '%K%N' in f['L'][6]): P.append(('aviso','Los signos ¿? o ¡! no están en pareja.'))
    return L,col,mx,an,P
_v=[None,{}]
def vistos():
    m=_hora([VISTOS])[0]
    if _v[0]!=m: _v[:]=[m,json.load(open(VISTOS,encoding='utf-8')) if m else {}]
    return _v[1]
def dar_por_bueno(c,k):
    with candado: v=dict(vistos()); v[f'{c}:{k}']=crudo(c,k); escribir(VISTOS,json.dumps(v,ensure_ascii=False,indent=0))
def original(f):
    s=f['jp']
    if 'L' in f: s=f['L'][3]+f['L'][4]+f['L'][5]
    return re.sub(r'%N|\\n','\n',re.sub(r'%(?:T\d\d|[KPVOWp])','',s)).replace('⑳',' ').strip('\n')
def fila(c,k):
    f=FILAS[c,k]; es=a_ventana(crudo(c,k)); P=revisa(c,k,es)[4]; j=f['L'][4] if 'L' in f else f['jp']
    return dict(k=k,en=original(f),es=es,tipo=f['tipo'],fija=f['tipo']=='fijo',veces=veces(c,k),problemas=P,
        quien=C.NOMES.get(f['quien'],f['quien']) if f['quien'] else '',vars=[[v,que(v)] for v in dict.fromkeys(VAR.findall(j))] if f['tipo']!='fijo' else [])
def vista(c,k,es):
    L,col,mx,an,P=revisa(c,k,es); f=FILAS[c,k]; n=C.NOMES.get(f['quien'],f['quien']) if f['quien'] else ''
    return dict(lineas=[C.limpio(l) for l in L],col=col,max=mx,ancho=an,problemas=P,tipo=f['tipo'],quien=n)
def partir(i):
    if i not in DOCS: raise KeyError(i)
    return i.split(':')[0]
def abrir(i): c=partir(i); d=DOCS[i]; return dict(id=i,grupo=d['grupo'],titulo=d['titulo'],lugar=d['lugar'],filas=[fila(c,k) for k in d['ks']])
def resumen():
    r=[]
    for i,d in DOCS.items():
        c=i.split(':')[0]; a=e=0
        for k in d['ks']:
            P=revisa(c,k,a_ventana(crudo(c,k)))[4]
            if any(n=='error' for n,_ in P): e+=1
            elif P: a+=1
        r.append(dict(id=i,grupo=d['grupo'],titulo=d['titulo'],lugar=d['lugar'],n=len(d['ks']) or len(imagenes()),avisos=a,errores=e))
    return r
DUENO={(i.split(':')[0],k):i for i,d in DOCS.items() for k in d['ks']}
def titulo(i): d=DOCS[i]; return (d['lugar']+' · ' if d['lugar'] else '')+d['titulo']
def problemas():
    o=[]
    for (c,k),i in DUENO.items():
        P=revisa(c,k,a_ventana(crudo(c,k)))[4]
        if P: o.append(dict(fila(c,k),id=i,titulo=titulo(i),nivel=min((n for n,_ in P),key=lambda n:n!='error'),msg=' '.join(m for _,m in P)))
    return dict(total=len(o),filas=sorted(o,key=lambda x:x['nivel']!='error')[:600])
def buscar(q,donde,mayus,palabra,por):
    if not q: return dict(total=0,filas=[])
    r=re.compile((r'\b%s\b' if palabra else '%s')%re.escape(q),0 if mayus else re.I); o=[]; ya=set()
    for (c,k),i in DUENO.items():
        if c=='fijo': continue
        s=a_ventana(crudo(c,k)); t=s if donde=='es' else original(FILAS[c,k])
        if r.search(t if por is not None and donde=='es' else re.sub(r'%(?:T\d\d|K)','',t).replace('\n',' ')):
            u=origenes()[0].get(k) if c=='esc' else (c,k)     # las repetidas salen una sola vez
            if u in ya: continue
            ya.add(u); x=dict(id=i,titulo=titulo(i),c=c,k=k)
            if por is not None: x['nuevo']=r.sub(lambda m:por,s)
            o.append(x)
    return dict(total=len(o),filas=[dict(fila(x.pop('c'),x['k']),**x) for x in o[:600]])

# ---- guardar y deshacer ----
def _pon(c,k,arch):
    if c=='esc': n,i=origenes()[0][k]; p=TX+f'guion/{n}.txt'; L=leer(p); j=next(j for j,l in enumerate(L) if l.startswith(f'{i}|')); L[j]=f'{i}|{arch}'
    else: p=TX+KV[c]; L=leer(p); L[int(k)]=L[int(k)].split('=',1)[0]+'='+arch
    escribir(p,'\n'.join(L))
    if c=='nom': C.NOMES[L[int(k)].split('=',1)[0]]=arch
def _apunta(x):
    os.makedirs(ESTADO,exist_ok=True)
    with open(HIST,'a',encoding='utf-8') as f: f.write(json.dumps(x,ensure_ascii=False)+'\n')
def guardar(cambios,motivo=''):
    with candado:
        H=[]
        for x in cambios:
            c=partir(x['id']); k=str(x['k'])
            if (c,k) not in FILAS or c=='fijo': raise KeyError(k)
            viejo=crudo(c,k)
            if a_ventana(viejo)!=x['antes']: raise Conflicto('Ese texto cambió mientras lo editabas. Vuelve a abrirlo.')
            if x['es']==x['antes']: continue
            malo=[m for n,m in revisa(c,k,x['es'])[4] if n=='error']
            if malo:
                if len(cambios)==1: raise ValueError(malo[0])
                continue     # en un reemplazo grande, lo que no cabe se deja como estaba
            H.append([c,k,viejo,a_archivo(c,k,x['es']),x['id']])
        for c,k,v,n,i in H: _pon(c,k,n)
        if H: _apunta(dict(t=time.time(),motivo=motivo,c=H))
        return len(H)
def historial(): return [l for l in leer(HIST) if l] if os.path.exists(HIST) else []
def deshacer():
    with candado:
        L=historial()
        if not L: return None
        h=json.loads(L[-1])
        for c,k,v,n,i in h['c']:
            if c=='img': 
                if not os.path.exists(v): raise Conflicto('No está la copia anterior de ese dibujo.')
            elif crudo(c,k)!=n: raise Conflicto('Ese archivo se cambió a mano después; no se puede deshacer solo.')
        for c,k,v,n,i in reversed(h['c']):
            if c=='img': shutil.copy(v,IMG+f'es/{k}.png')
            else: _pon(c,k,v)
        escribir(HIST,''.join(l+'\n' for l in L[:-1])); c,k,v,n,i=h['c'][0]; return dict(n=len(h['c']),id=i,k=k)

# ---- dibujos ----
QUEIMG=dict(TT_MENU='Letreros del menú principal',TT_PRESS='Aviso de la portada',HE_BG='Página de controles',OP_TITLE='Título de Opciones',OP_PARTS='Iconos de Opciones',AL_TITLE='Título del álbum',AL_PARTS='Botones del álbum',CL_TITLE='Título de Resultados',
 MU_TITLE='Título de Música',MU_PARTS='Botones de Música',RD_HELP='Ayuda del historial',SV_PARTS2='Botones de las partidas',CSAVED='Aviso de guardado rápido')
def medidas(p):
    with open(p,'rb') as f: b=f.read(26)
    if b[:8]!=b'\x89PNG\r\n\x1a\n': raise ValueError('Tiene que ser un archivo PNG.')
    return struct.unpack('>2I',b[16:24])
def imagenes():
    return [dict(n=os.path.basename(p)[:-4],que=QUEIMG.get(os.path.basename(p)[:-4],'Dibujo de la historia'),spoiler=os.path.basename(p)[:-4] not in QUEIMG,med=medidas(p),t=os.stat(p).st_mtime_ns) for p in sorted(glob.glob(IMG+'es/*.png'))]
def cambia_imagen(n,b):
    p=IMG+f'es/{n}.png'
    if n not in [x['n'] for x in imagenes()]: raise KeyError(n)
    with candado:
        os.makedirs(ESTADO,exist_ok=True); t=ESTADO+'/nueva.png'; open(t,'wb').write(b); a,z=medidas(t),medidas(p)
        if a!=z: raise ValueError(f'El dibujo tiene que medir {z[0]}×{z[1]} y este mide {a[0]}×{a[1]}.')
        from PIL import Image
        try: Image.open(t).convert('RGBA').load()
        except Exception: raise ValueError('Ese PNG está dañado.')
        v=ESTADO+f'/{n}.{int(time.time()*1000)}.png'; shutil.copy(p,v); shutil.copy(t,p+'.tmp'); os.replace(p+'.tmp',p); os.remove(t)
        _apunta(dict(t=time.time(),motivo='dibujo',c=[['img',n,v,'','img:0']]))
