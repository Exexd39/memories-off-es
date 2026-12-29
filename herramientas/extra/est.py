import sys,glob,collections,re; sys.path.insert(0,sys.argv[1]); from scn import *
C=collections.Counter(); T=collections.Counter(); U=set(); tot=0; ej={}; L=collections.Counter(); hk=collections.Counter(); noms=collections.Counter()
for f in sorted(glob.glob(sys.argv[2]+'/*.SCN')):
    n=f.split('/')[-1][:-4]
    if n.startswith('DBG'): continue
    d=open(f,'rb').read()
    if len(d)<400: continue
    t,r=lee(d)
    if t is None: continue
    e=r[-1][0]+len(r[-1][1])+1
    if len(d)-e!=12: print(n,'cola',len(d)-e,d[e:].hex())
    nt=struct.unpack('<3I',d[-12:]); ids={u16(d,p+2) for _,_,x,k in r if k=='t' for p in x}-{0xffff}
    if nt[0]!=len(ids) or nt[1]!=sum(k=='o' for *_,k in r): print(n,nt,len(ids))
    for o,s,x,k in r:
        s=s.decode('cp932','replace'); 
        if s in U: L['rep']+=1; L['repc']+=len(s)
        U.add(s); tot+=len(s)
        for m in re.findall(r'%(?:TS\d+|FS|FE|TE|[LX][A-Z]?\d*|C\w{4}|[A-Za-z]\d*)',s): C[re.sub(r'\d','0',m)]+=1
        m=re.search(r'((?:%[KNPVOWpD]|%T\d\d?\d?)*)$',s); T[re.sub(r'\d','0',m[1])]+=1; ej.setdefault(re.sub(r'\d','0',m[1]),(n,s[-60:]))
        b=s[:m.start()]
        for q in ('%P','%K','%O','%V','%p'):
            if q in b: L['int'+q]+=1; ej.setdefault('int'+q,(n,s[:150]))
        L['nN%d'%b.count('%N')]+=1
        for c in b:
            if 'ｦ'<=c<='ﾟ' or 0x20<=ord(c)<0x7f and c!='%': hk[c]+=1
        m=re.match(r'^([^「『（%]{1,12})([「『（])',b)
        if m: noms[m[1]+m[2]]+=1
print(C); print(T.most_common(40)); print(L,tot,len(U)); print(hk.most_common(60))
for k,v in ej.items(): print(k,v)
print(len(noms),noms.most_common(200))
