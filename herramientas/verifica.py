"""comprueba la ISO final contra la original: archivos, escenas, punteros"""
import sys,struct,os,subprocess,tempfile,hashlib,glob
sys.dont_write_bytecode=True; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas'); import dump,imagenes as I,letras,construye as C
from concurrent.futures import ThreadPoolExecutor
def arbol(p):
    f=open(p,'rb'); f.seek(0x8000); v=f.read(2048); o={}
    def d(lba,n,pre):
        f.seek(lba*2048); b=f.read(n); i=0
        while i<n:
            l=b[i]
            if not l: i=(i//2048+1)*2048; continue
            e,=struct.unpack_from('<I',b,i+2); t,=struct.unpack_from('<I',b,i+10); fl=b[i+25]; nm=b[i+33:i+33+b[i+32]]
            if nm not in(b'\0',b'\1'):
                nm=pre+'/'+nm.decode().split(';')[0]
                if fl&2: d(e,t,nm)
                else: o[nm]=(e,t)
            i+=l
    r=v[156:190]; d(struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0],''); return f,o,struct.unpack_from('<I',v,80)[0]
A,a,na=arbol(R+'/juego_og/original.iso'); B,b,nb=arbol(R+'/salida/Memories_Off_ES.iso')
print('archivos',len(a),len(b),set(a)==set(b),'sectores',na,nb,os.path.getsize(R+'/salida/Memories_Off_ES.iso')//2048)
def lee(f,o,k): e,t=o[k]; f.seek(e*2048); d=f.read(t); assert len(d)==t,k; return d
dif=[k for k in a if a[k][1]!=b[k][1] or (a[k][1]<50e6 and lee(A,a,k)!=lee(B,b,k))]
big=[k for k in a if a[k][1]>=50e6 and k not in dif]
def sh(f,o,k):
    h=hashlib.sha1(); e,t=o[k]; f.seek(e*2048)
    while t: d=f.read(min(t,1<<22)); h.update(d); t-=len(d)
    return h.digest()
dif+=[k for k in big if sh(A,a,k)!=sh(B,b,k)]
print('cambiados:',*sorted(dif),sep='\n  ')
s=sorted((e,t,k) for k,(e,t) in b.items()); print('solapes',[ (x[2],y[2]) for x,y in zip(s,s[1:]) if x[0]*2048+x[1]>y[0]*2048 and x[1] and y[1]])
d=lee(B,b,'/PSP_GAME/USRDIR/DATA/MAC_M1.AFS'); open(R+'/trabajo/v.afs','wb').write(d); T=I.tabla(R+'/trabajo/v.afs'); T0=I.tabla(C.DATA+'MAC_M1.AFS'); print('escenas',len(T),list(T)==list(T0))
def una(n):
    o=open(R+f'/trabajo/mac/{n}.SCN','rb').read(); x=I.bip('decompressbip',d[T[n+'.BIP'][0]:sum(T[n+'.BIP'])])
    if x==o: return n,'igual',0
    if n=='SHORTCUT01': return n,'atajos',0
    og,t,r=dump.escena(n); m=bytearray(og[:t]); y=bytearray(x[:t]); malos=0
    for q in r:
        for p in q[2]:
            v=struct.unpack_from('<H',x,p)[0]+((x[p-1]<<16) if q[3]=='t' else 0)
            if not t<=v<len(x) or (v>t and x[v-1]!=0): malos+=1
            m[p:p+2]=y[p:p+2]=b'\0\0'
            if q[3]=='t': m[p-1]=y[p-1]=0
    return n,'código igual' if m==y else 'CÓDIGO DISTINTO',malos
N=[x[:-4] for x in T if x.endswith('.BIP') and os.path.exists(R+f'/trabajo/mac/{x[:-4]}.SCN')]
import collections
with ThreadPoolExecutor(6) as ex: Z=list(ex.map(una,N))
print(collections.Counter(z[1] for z in Z),'punteros malos',sum(z[2] for z in Z),[z for z in Z if 'DIST' in z[1]])
os.remove(R+'/trabajo/v.afs')
