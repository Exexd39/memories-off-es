"""Enseña textos sueltos sin buscar la escena: los pone en los primeros textos del prólogo de trabajo/prueba.iso
Uso: prueba_textos.py ESCENA:n,n-n ESCENA:n ..."""
import os,sys,struct; sys.dont_write_bytecode=True
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import construye as C,dump
def escena(n):
    g=R+f'/texto/guion/{n}.txt'; b,_,_=C.arma_escena(n,dump.leeguion(g) if os.path.exists(g) else {}); return b,dump.escena(n)[2]
def texto(b,r,i):
    q=r[i][2][0]; p=struct.unpack_from('<H',b,q)[0]+(b[q-1]<<16 if r[i][3]=='t' else 0); return b[p:b.index(b'\0',p)]
if __name__=='__main__':
    C.dump.MEM=dump.memoria(); L=[]
    for a in sys.argv[1:]:
        n,x=a.split(':'); b,r=escena(n)
        for y in x.split(','):
            u,_,v=y.partition('-')
            for i in range(int(u),int(v or u)+1): L.append((n,i,texto(b,r,i)))
    b,r=escena('PRO'); T=[i for i in range(len(r)) if r[i][3]=='t']; b=bytearray(b); cola=b[-12:]; b=b[:-12]
    for i,(n,k,s) in zip(T,L):
        p=len(b); b+=s+b'\0'
        for q in r[i][2]: struct.pack_into('<H',b,q,p&0xffff); b[q-1]=p>>16
        print(i,n,k,s.decode('latin1')[:70].encode('ascii','replace').decode())
    T_=R+'/trabajo/pruebaesc'; os.makedirs(T_,exist_ok=True); open(T_+'/PRO.SCN','wb').write(b+cola); C.corre(R+'/bin/compressbip',T_+'/PRO.SCN',T_+'/PRO.BIP'); os.remove(T_+'/PRO.SCN')
    C.corre('python3',R+'/herramientas/afs_replace.py',C.S+'/MAC_M1.AFS',R+'/trabajo/prueba.afs',T_)
    o=R+'/trabajo/prueba.iso'; C.corre('cp','--reflink=auto',R+'/salida/Memories_Off_ES.iso',o); C.corre('python3',R+'/herramientas/iso_patch.py',o,'/PSP_GAME/USRDIR/DATA/MAC_M1.AFS',R+'/trabajo/prueba.afs')
