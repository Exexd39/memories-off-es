"""falta.py ESCENA... : frases sin traducir y avisos de códigos"""
import sys,re; sys.path.insert(0,__file__.rsplit('/',1)[0]); import dump,construye as c,os
dump.MEM=dump.memoria()
for n in sys.argv[1:]:
    p=dump.R+f'/texto/guion/{n}.txt'; G=dump.leeguion(p) if os.path.exists(p) else {}; c.AV.clear()
    LS=dump.lineas(n); vis=set(); f=[]
    for i,k,nom,ab,cu,ci,fi,s in LS:
        key=(k,nom,ab,cu)
        if i in G: vis.add(key)
        elif not(key in vis or key in dump.MEM or dump.vacia(cu)): f.append((i,s[:40]))
    ids={L[0] for L in LS}; b=c.arma_escena(n,G)
    print(n,'faltan',len(f),f[:12],'| sobran',[i for i in G if i not in ids][:5],'|',len(b[0]),'bytes, avisos',len(c.AV))
    for a in c.AV[:int(os.environ.get('A','6'))]: print('  ',a[:170])
