"""prepara.py [original.iso] : saca del juego original lo que hace falta para trabajar (carpetas trabajo/, bin/ e imagenes/og/).
Solo hay que hacerlo una vez. Sin argumento usa la ISO que haya en juego_og/. Necesita 7z, gcc, numpy y Pillow."""
import os,sys,glob,shutil,subprocess; from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas'); sys.dont_write_bytecode=True
def main():
    L=sys.argv[1:] or sorted(glob.glob(R+'/juego_og/*.iso'))
    if len(L)!=1: sys.exit('Pon la ISO japonesa de Memories Off (ULJM-05334) en juego_og/, o escribe su ruta.')
    iso=os.path.abspath(L[0]); fija=R+'/juego_og/original.iso'; os.makedirs(R+'/juego_og',exist_ok=True)
    if not os.path.exists(fija): os.symlink(iso,fija)      # construye.py parte siempre de este nombre
    print('programas'); os.makedirs(R+'/bin',exist_ok=True); c=R+'/herramientas/c/'
    for p in('compressbip','decompressbip'): subprocess.run(['gcc','-O2','-w','-o',f'{R}/bin/{p}',c+p+'.c',c+'lzss.c'],check=True)
    print('archivos de la ISO'); d=R+'/trabajo/iso'; os.makedirs(d,exist_ok=True)
    subprocess.run([shutil.which('7z') or '7zz','x','-y','-o'+d,iso],check=True,stdout=subprocess.DEVNULL)
    import imagenes as I
    D=d+'/PSP_GAME/USRDIR/DATA/'; print('guion'); os.makedirs(R+'/trabajo/mac',exist_ok=True); T=I.tabla(D+'MAC_M1.AFS'); a=open(D+'MAC_M1.AFS','rb').read()
    def una(x): o,t=T[x]; open(f'{R}/trabajo/mac/{x[:-4]}.SCN','wb').write(I.bip('decompressbip',a[o:o+t]))
    with ThreadPoolExecutor(8) as ex: n=len(list(ex.map(una,[x for x in T if x.endswith('.BIP')])))
    open(R+'/trabajo/init.dec','wb').write(I.bip('decompressbip',open(D+'INIT_M1.BIN','rb').read()))
    print(n,'escenas; imágenes'); import gim; from PIL import Image; os.makedirs(R+'/imagenes/og',exist_ok=True)
    for p in sorted(glob.glob(R+'/imagenes/es/*.png')):
        b=os.path.basename(p); _,_,x,i=I.busca(D,b[:-4]); Image.fromarray(gim.read(x[i:])[0]).save(R+'/imagenes/og/'+b)
    print('Listo. Ahora: python3 herramientas/construye.py')
if __name__=='__main__': main()
