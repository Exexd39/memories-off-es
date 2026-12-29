#!/usr/bin/env python3
"""Editor de Memories Off en español. Se abre en el navegador, pero todo funciona en este PC, sin internet.

  editor.py                  abrir el editor          --sin-navegador   solo el servidor
  editor.py --problemas      listar avisos (con --con-texto muestra también los textos)
  editor.py --deshacer       deshacer el último guardado
"""
import http.server,json,os,re,struct,subprocess,sys,threading,time,traceback,urllib.parse,webbrowser,zlib
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQUI)
RAIZ=os.path.dirname(os.path.dirname(AQUI)); PUERTO=int(os.environ.get('MO_PUERTO','7709')); ISO=RAIZ+'/salida/Memories_Off_ES.iso'
if not os.path.exists(RAIZ+'/trabajo/mac/PRO.SCN'): sys.exit('Falta la carpeta trabajo/ con los archivos sacados del juego.')
import datos as D
CASILLA=22
def png(w,h,rgba):
    tr=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+tr(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+tr(b'IDAT',zlib.compress(b''.join(b'\0'+rgba[y*w*4:(y+1)*w*4] for y in range(h))))+tr(b'IEND',b'')
def fuente():
    """la letra del juego en una hoja de 24 por fila, y el ancho con que avanza cada una"""
    X=D.letras; let=[chr(c) for c in range(33,127)]+list(X.ESP); m={' ':[None,X.ancho(' ')]}; q=CASILLA; w,h=24*q,(len(let)//24+1)*q; a=bytearray(w*h*4)
    for n,c in enumerate(let):
        m[c]=[n,X.ancho(c)]; g=X.F.glifo(ord(c))
        if not g: m[c][0]=None; continue
        l=0 if c in X.IZQ else max(0,g['l'])
        for y,f in enumerate(X.F.dibujo(g)):
            for x,v in enumerate(f):
                Y,Z=y+16-g['t'],x+l
                if v and 0<=Y<q and Z<q: p=((n//24*q+Y)*w+n%24*q+Z)*4; a[p:p+4]=bytes((255,255,255,v*17))
    return png(w,h,bytes(a)),m
FUENTE=fuente()

class Obra: corriendo,ok,log,t0,t1=False,None,'',0,0
def compilar():
    if Obra.corriendo: return
    Obra.corriendo,Obra.ok,Obra.log,Obra.t0=True,None,'',time.time()
    def ir():
        try:
            p=subprocess.Popen([sys.executable,'-u',RAIZ+'/herramientas/construye.py'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
            for l in p.stdout: Obra.log=(Obra.log+l)[-20000:]
            Obra.ok=p.wait()==0
        except Exception as e: Obra.ok,Obra.log=False,Obra.log+str(e)
        Obra.corriendo,Obra.t1=False,time.time()
    threading.Thread(target=ir,daemon=True).start()
def estado():
    x=os.path.exists(ISO)
    return dict(corriendo=Obra.corriendo,ok=Obra.ok,log=Obra.log,seg=round((time.time() if Obra.corriendo else Obra.t1)-Obra.t0) if Obra.t0 else 0,iso=ISO if x else None)
def probar():
    if not os.path.exists(ISO): raise ValueError('Primero crea la ISO.')
    if Obra.corriendo: raise ValueError('Espera a que termine de crearse la ISO.')
    subprocess.Popen(['flatpak','run','--user','org.ppsspp.PPSSPP',ISO],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)

class Pagina(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def responder(s,b,tipo='application/json; charset=utf-8',cod=200):
        if not isinstance(b,bytes): b=json.dumps(b,ensure_ascii=False).encode()
        s.send_response(cod); s.send_header('Content-Type',tipo); s.send_header('Content-Length',str(len(b)))
        s.send_header('Cache-Control','no-store'); s.send_header('X-Content-Type-Options','nosniff'); s.end_headers(); s.wfile.write(b)
    def atender(s,f):
        # solo esta misma página, abierta en este PC
        if s.headers.get('Host') not in(f'127.0.0.1:{PUERTO}',f'localhost:{PUERTO}'): return s.responder(dict(error='no permitido'),cod=403)
        try: f()
        except D.Conflicto as e: s.responder(dict(error=str(e)),cod=409)
        except KeyError: s.responder(dict(error='No existe'),cod=400)
        except ValueError as e: s.responder(dict(error=str(e)),cod=400)
        except(BrokenPipeError,ConnectionResetError): pass
        except Exception as e: traceback.print_exc(); s.responder(dict(error=f'Fallo interno: {e}'),cod=500)
    def do_GET(s): s.atender(s.get)
    def do_POST(s): s.atender(s.post)
    def get(s):
        u=urllib.parse.urlsplit(s.path); q=dict(urllib.parse.parse_qsl(u.query)); r=u.path
        if r=='/': return s.responder(open(AQUI+'/editor.html','rb').read(),'text/html; charset=utf-8')
        if r=='/fuente.png': return s.responder(FUENTE[0],'image/png')
        if r=='/api/fuente': return s.responder(dict(letras=FUENTE[1],casilla=CASILLA))
        if r=='/api/docs': return s.responder(D.resumen())
        if r=='/api/doc': return s.responder(D.abrir(q['id']))
        if r=='/api/estado': return s.responder(estado())
        if r=='/api/problemas': return s.responder(D.problemas())
        if r=='/api/imagenes': return s.responder(D.imagenes())
        m=re.fullmatch(r'/imagen/(es|og)/([A-Z0-9_]+)\.png',r)
        if m and os.path.exists(D.IMG+f'{m[1]}/{m[2]}.png'): return s.responder(open(D.IMG+f'{m[1]}/{m[2]}.png','rb').read(),'image/png')
        s.responder(dict(error='No existe'),cod=404)
    def post(s):
        n=int(s.headers.get('Content-Length') or 0)
        if s.headers.get('X-Editor')!='mo' or n>20_000_000: return s.responder(dict(error='no permitido'),cod=403)
        b=s.rfile.read(n); u=urllib.parse.urlsplit(s.path); r=u.path
        if r=='/api/imagen': D.cambia_imagen(dict(urllib.parse.parse_qsl(u.query))['n'],b); return s.responder(dict(ok=True))
        j=json.loads(b or b'{}')
        if r=='/api/vista': return s.responder(D.vista(D.partir(j['id']),j['k'],j['es']))
        if r=='/api/guardar': return s.responder(dict(ok=True,n=D.guardar(j['cambios'],j.get('motivo',''))))
        if r=='/api/bueno': D.dar_por_bueno(D.partir(j['id']),j['k']); return s.responder(dict(ok=True))
        if r=='/api/deshacer': return s.responder(dict(ok=True,hecho=D.deshacer()))
        if r=='/api/buscar': return s.responder(D.buscar(j['q'],j.get('donde','es'),j.get('mayus'),j.get('palabra'),j.get('por')))
        if r=='/api/compilar': compilar(); return s.responder(dict(ok=True))
        if r=='/api/probar': probar(); return s.responder(dict(ok=True))
        s.responder(dict(error='No existe'),cod=404)

def main():
    a=sys.argv[1:]
    if '--problemas' in a:
        D.calienta()
        P=D.problemas()['filas']
        for x in P: print(f'{x["id"]} {x["k"]}: {x["msg"]}'+(f'\n    {x["es"]}' if '--con-texto' in a else ''))
        return print(len(P),'avisos')
    if '--deshacer' in a: return print(D.deshacer() or 'No hay nada que deshacer')
    url=f'http://127.0.0.1:{PUERTO}/'
    try: srv=http.server.ThreadingHTTPServer(('127.0.0.1',PUERTO),Pagina)
    except OSError: print('El editor ya estaba abierto:',url); return webbrowser.open(url) if '--sin-navegador' not in a else None
    D.calienta()
    print(f'Editor de Memories Off abierto en {url}\nPara cerrarlo: Ctrl+C')
    if '--sin-navegador' not in a: threading.Timer(.4,webbrowser.open,[url]).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: print()
if __name__=='__main__': main()
