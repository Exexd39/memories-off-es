"""busca.py TÉRMINO… : cómo se tradujo ya un término japonés (hasta 4 ejemplos por término)."""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dump
G={}
for p in sorted(glob.glob(dump.R+'/texto/guion/*.txt')):
    n=os.path.basename(p)[:-4]; g=dump.leeguion(p)
    G[n]=[(L[0],L[7],g[L[0]]) for L in dump.lineas(n) if L[0] in g]
for t in sys.argv[1:]:
    print('##',t); k=0
    for n in G:
        for i,j,e in G[n]:
            if t in j and k<4: k+=1; print(f'  {n} {i}: {j[:60]} -> {e[:90]}')
