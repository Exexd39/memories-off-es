"""velocidad.py : a qué velocidad corre el emulador (59.94 vps = normal)"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); import pp
r=pp.call('gpu.stats.get'); print({k:(round(v,1) if isinstance(v,float) else v) for k,v in r.items() if k in('fps','vblanksPerSecond','cpuTime','info')} or r)
