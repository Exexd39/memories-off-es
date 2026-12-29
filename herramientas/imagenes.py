"""imagenes.py : mete los PNG de imagenes/es en sus archivos (ETC_MEM1.AFS, BG_M1.AFS…).
Uso:  python3 herramientas/imagenes.py sacar NOMBRE [salida.png]   |   construye.py llama a aplica()"""
import os,sys,struct,glob,subprocess,tempfile,hashlib; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AFS=('ETC_MEM1.AFS','BG_M1.AFS','EV_M1.AFS')
def bip(prog,d):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a','wb').write(d); subprocess.run([f'{R}/bin/{prog}',t+'/a',t+'/b'],check=True,capture_output=True); return open(t+'/b','rb').read()
def tabla(p):
    f=open(p,'rb'); n=struct.unpack('<4sI',f.read(8))[1]; T=struct.unpack(f'<{2*n+2}I',f.read(8*n+8)); o,t=T[-2:]
    if not o: f.seek(min(x for x in T[:-2:2] if x)-8); o,t=struct.unpack('<2I',f.read(8))
    f.seek(o); b=f.read(t); return {b[48*i:48*i+32].split(b'\0')[0].decode():(T[2*i],T[2*i+1]) for i in range(n)}
def busca(datos,nom):
    """-> (archivo AFS, nombre dentro, datos descomprimidos, posición de la imagen)"""
    for a in AFS:
        T=tabla(datos+a)
        for x in ((nom+'.T2P',nom+'.BIP') if a[:3]=='ETC' else (nom+'.BIP',)):   # en BG y EV el .T2P es solo la miniatura
            if x in T and T[x][1]>64:
                with open(datos+a,'rb') as f: f.seek(T[x][0]); d=bip('decompressbip',f.read(T[x][1]))
                i=d.find(b'MIG.00.1PSP')
                if i>=0: return a,x,d,i
    raise SystemExit('no encuentro la imagen '+nom)
def aplica(datos,sal):
    """-> lista de AFS cambiados (los deja en sal/)"""
    import numpy as np,gim; from PIL import Image
    P=sorted(glob.glob(R+'/imagenes/es/*.png')); H=hashlib.sha1(open(__file__,'rb').read()+b''.join(open(p,'rb').read() for p in P)).hexdigest(); m=sal+'/imagenes.sha'
    if os.path.exists(m):
        h,*L=open(m).read().split()
        if h==H and all(os.path.exists(sal+'/'+a) for a in L): return L
    C={}
    for p in P:
        a,x,d,i=busca(datos,os.path.basename(p)[:-4]); v=gim.read(d[i:])[0]; n=np.array(Image.open(p).convert('RGBA'))
        assert n.shape==v.shape,f'{p}: debe medir {v.shape[1]}x{v.shape[0]}'
        C.setdefault(a,{})[x]=bip('compressbip',d[:i]+gim.write(d[i:],n))
    for a,D in C.items():
        with tempfile.TemporaryDirectory() as t:
            for x,b in D.items(): open(t+'/'+x,'wb').write(b)
            print(subprocess.run(['python3',R+'/herramientas/afs_replace.py',datos+a,sal+'/'+a,t],check=True,capture_output=True,text=True).stdout.strip())
    open(m,'w').write(' '.join([H,*C])); return list(C)
if __name__=='__main__' and sys.argv[1:2]==['sacar']:
    import gim; from PIL import Image
    a,x,d,i=busca(R+'/trabajo/iso/PSP_GAME/USRDIR/DATA/',sys.argv[2]); s=sys.argv[3] if len(sys.argv)>3 else sys.argv[2]+'.png'; Image.fromarray(gim.read(d[i:])[0]).save(s); print(a,x,'->',s)
