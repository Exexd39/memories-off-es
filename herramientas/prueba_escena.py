"""Pone una escena en el lugar del prólogo para verla en pantalla enseguida:  prueba_escena.py ESCENA [jp] [desde]
desde: índice de texto en que empieza (opcional). Escribe trabajo/prueba.iso"""
import os,sys,subprocess,shutil,struct; sys.dont_write_bytecode=True
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import construye as C,dump
n=sys.argv[1]; jp='jp' in sys.argv; T=R+'/trabajo/pruebaesc'; os.makedirs(T,exist_ok=True)
C.dump.MEM=dump.memoria(); D='/PSP_GAME/USRDIR/DATA/'
if jp: b=open(R+f'/trabajo/mac/{n}.SCN','rb').read()
else:
    g=R+f'/texto/guion/{n}.txt'; b,f,t=C.arma_escena(n,dump.leeguion(g) if os.path.exists(g) else {}); print('\n'.join(C.AV)); print('faltan',f,'de',t)
open(T+'/PRO.SCN','wb').write(b); C.corre(R+'/bin/compressbip',T+'/PRO.SCN',T+'/PRO.BIP'); os.remove(T+'/PRO.SCN')
C.corre('python3',R+'/herramientas/afs_replace.py',C.S+'/MAC_M1.AFS',R+'/trabajo/prueba.afs',T)
o=R+'/trabajo/prueba.iso'; C.corre('cp','--reflink=auto',R+'/salida/Memories_Off_ES.iso',o)
C.corre('python3',R+'/herramientas/iso_patch.py',o,D+'MAC_M1.AFS',R+'/trabajo/prueba.afs')
