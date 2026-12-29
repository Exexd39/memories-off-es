"""Pone el final de una escena (desde la última línea) en el lugar del prólogo, para ver los créditos: prueba_final.py ESCENA [iso_salida]"""
import os,sys,struct; sys.dont_write_bytecode=True
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import construye as C,dump
C.dump.MEM=dump.memoria(); n=sys.argv[1]; g=R+f'/texto/guion/{n}.txt'
b=bytearray(C.arma_escena(n,dump.leeguion(g))[0]); r=dump.escena(n)[2]; q=max(q for x in r for q in x[2])+6
struct.pack_into('<HH',b,8,3,q)      # salta a lo que va después de la última línea
T=R+'/trabajo/pruebaesc'; os.makedirs(T,exist_ok=True); open(T+'/PRO.SCN','wb').write(b); C.corre(R+'/bin/compressbip',T+'/PRO.SCN',T+'/PRO.BIP'); os.remove(T+'/PRO.SCN')
C.corre('python3',R+'/herramientas/afs_replace.py',C.S+'/MAC_M1.AFS',R+'/trabajo/prueba.afs',T)
o=R+'/trabajo/prueba.iso'; C.corre('cp','--reflink=auto',R+'/salida/Memories_Off_ES.iso',o); C.corre('python3',R+'/herramientas/iso_patch.py',o,'/PSP_GAME/USRDIR/DATA/MAC_M1.AFS',R+'/trabajo/prueba.afs')
