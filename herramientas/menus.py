"""Textos del programa (menús, opciones, avisos, álbum, créditos).
El juego los dibuja de dos en dos bytes. Para que quepan se guardan compactos (un byte por letra) en el hueco
que dejan los textos japoneses, y al arrancar se despliegan a pares (letra, espacio) en la memoria MENU."""
import os,sys,struct,re; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import refs,letras; from mips import arma
B=refs.B; MENU=0x9B70000; FIN=0x9B80000
HIST=0x9B7C000                  # líneas del historial desplegadas: 11 de 0x238 bytes
OPC=0x9B7E000                   # opciones desplegadas: 12 de 256 bytes
ANCHOS=0x9B80000; TOPE=0x9BA0000   # ancho de cada letra dibujada (16 tamaños x 8192 casillas)
CORTOS={0x8a156ac:'/',0x8a156b0:' ',0x8a15694:':',0x8a15440:'/',0x8a15444:' ',0x8a1571c:'/',0x8a15720:' ',0x8a1583c:'h ',0x8a1584c:'m',   # fechas y horas: se cambian en su sitio
    0x8a15644:'dom',0x8a1564c:'lun',0x8a15654:'mar',0x8a1565c:'mié',0x8a15664:'jue',0x8a1566c:'vie',0x8a15674:'sáb',
    0x8a145dc:'Eternity',0x8a0f0b8:'Vacío',0x8a15810:'?',0x8a1585c:'?',0x8a158b8:'?'}
def lee(p=R+'/texto/menus.txt'):
    T={}
    for l in open(p,encoding='utf-8').read().split('\n'):
        if '=' in l and not l.startswith('#'):
            a,b=l.split('=',1); T[a.replace('\\n','\n')]=b.replace('\\n','\n')
    return T
def cadenas(d):
    """{dirección: (japonés, bytes que ocupa con su relleno)}"""
    out={}; p=refs.DT-B; f=refs.FD-B
    while p<f:
        if d[p]==0: p+=1; continue
        e=d.index(b'\0',p); q=e
        while q<f and d[q]==0 and (q+B)%4!=0 or q==e: q+=1
        try: out[p+B]=(d[p:e].decode('cp932'),q-p)
        except UnicodeDecodeError: pass
        p=e+1
    return out
def norm(s): return s.replace('⑳','⑳')
class Pozo:
    def __init__(s): s.h=[]
    def pon(s,a,n):
        s.h.append([a,a+n]); s.h.sort(); r=[]
        for x in s.h:
            if r and x[0]<=r[-1][1]: r[-1][1]=max(r[-1][1],x[1])
            else: r.append(x)
        s.h=r
    def saca(s,n,al=1,rango=(0,1<<32)):
        c=[(b-a,a,b) for a,b in s.h if (a+al-1)//al*al+n<=b and a>=rango[0] and b<=rango[1]]
        if not c: raise MemoryError(n)
        _,a,b=min(c); x=(a+al-1)//al*al; s.h.remove([a,b])
        if x>a: s.h.append([a,x])
        if x+n<b: s.h.append([x+n,b])
        s.h.sort(); return x
    def libre(s): return sum(b-a for a,b in s.h)
UNO="""
        addiu t8,{c},-0x20
        sltiu t8,t8,0x5f
        addiu t9,{c},-0xa0
        sltiu t9,t9,0x40
        or t8,t8,t9"""
def parcha(d,avisa=print):
    """d: bytearray del BOOT ya parcheado por boot_es"""
    og=refs.carga(); X=refs.refs(og); C=cadenas(og); T=lee(); P=Pozo(); usados=set()
    for a in X:      # textos pegados detrás de una tabla, sin separación
        if a in C or og[a-B-1]==0: continue
        e=og.index(b'\0',a-B)
        try: jp=og[a-B:e].decode('cp932')
        except UnicodeDecodeError: continue
        if jp in T:
            q=e+1
            while og[q]==0 and (q+B)%4: q+=1
            C[a]=(jp,q-a+B)
    w=lambda a:struct.unpack_from('<I',d,a-B)[0]
    def ponw(a,v): struct.pack_into('<I',d,a-B,v&0xffffffff)
    luis={}
    for a,r in X.items():
        for y in r:
            if y[0]=='c': luis.setdefault(y[1],set()).add(a)
    crudos=[]; pares=[]
    for a,(jp,n) in sorted(C.items()):
        es=T.get(jp)
        if es is None and jp[:6]=='ここからゲ': es=T['ここからゲームを再開しますか？%Nはい%Nいいえ']
        if es is None: continue
        if jp.endswith('⑳⑳⑳'):      # resultados: los números en columna
            while letras.mide(es)<218: es+=' '
        usados.add(jp); r=X.get(a)
        if not r: avisa('menú sin referencia',hex(a),jp[:30]); continue
        P.pon(a,n)
        (crudos if 0x8a0c170<=a<0x8a0c414 else pares).append((a,es,r))
    for jp in T:
        if jp not in usados and not jp.startswith('ここからゲ'): avisa('menú que no está en el programa:',jp[:40])
    for a,_,_ in crudos+pares: d[a-B:a-B+C[a][1]]=bytes(C[a][1])
    # --- código ---
    hi=lambda x:(x+0x8000)>>16
    lo=lambda x:(x&0xffff)-(0x10000 if x&0x8000 else 0)
    def rutina(txt):
        n=4*len(arma(txt,0x8900000)); a=P.saca(n,4); b=arma(txt,a); struct.pack_into('<%dI'%len(b),d,a-B,*b); return a
    # despliega(a0 destino, a1 origen): letras sueltas -> pares (%N queda igual); solo usa v0 v1 t8 t9
    DES=rutina("""
        bucle:
        lbu v0,0(a1)
        addiu a1,a1,1
        beq v0,zero,fin
        sb v0,0(a0)"""+UNO.format(c='v0')+"""
        beq t8,zero,doble
        addiu t9,zero,0x25
        bne v0,t9,pon
        addiu v1,zero,0x20
        lbu t8,0(a1)
        addiu t9,zero,0x4e
        beq t8,t9,doble
        addiu t9,zero,0x73
        bne t8,t9,pon
        nop
        doble:
        lbu v1,0(a1)
        addiu a1,a1,1
        pon:
        sb v1,1(a0)
        beq zero,zero,bucle
        addiu a0,a0,2
        fin:
        sb zero,1(a0)
        jr ra
        addiu a0,a0,2""")
    # compacta(a0 destino, a1 origen en pares, a2 letras): como mucho 70 bytes
    COM=rutina("""
        addiu t0,a0,69
        sll t1,a2,1
        addu t1,a1,t1
        bucle:
        sltu v0,a1,t1
        beq v0,zero,fin
        sltu v0,a0,t0
        beq v0,zero,fin
        lbu v0,0(a1)
        beq v0,zero,fin
        lbu v1,1(a1)
        sb v0,0(a0)
        addiu a0,a0,1"""+UNO.format(c='v0')+"""
        bne t8,zero,bucle
        addiu a1,a1,2
        sb v1,0(a0)
        beq zero,zero,bucle
        addiu a0,a0,1
        fin:
        jr ra
        sb zero,0(a0)""")
    # 1) historial: se guarda compacto...
    assert w(0x892ea04)==0x24060044 and w(0x892ea08)>>26==3
    ponw(0x892ea04,arma('move a2,s4',0)[0]); ponw(0x892ea08,arma(f'jal {COM}',0x892ea08)[0])
    #    ... y se despliega al mostrarlo (s0 = línea*0x238)
    VER=rutina(f"""
        addiu sp,sp,-0x20
        sw ra,0x1c(sp)
        sw a0,0(sp)
        sw a1,4(sp)
        sw a2,8(sp)
        sw a3,0xc(sp)
        lw a1,0(a0)
        lui v0,{hi(HIST)}
        addiu v0,v0,{lo(HIST)}
        addu v0,v0,s0
        sw v0,0(a0)
        jal {DES}
        move a0,v0
        lw a0,0(sp)
        lw a1,4(sp)
        lw a2,8(sp)
        lw a3,0xc(sp)
        lw ra,0x1c(sp)
        j 0x89477c4
        addiu sp,sp,0x20""")
    for a in (0x892f1b0,0x892f350,0x892fc48):
        assert w(a)==arma('jal 0x89477c4',a)[0]; ponw(a,arma(f'jal {VER}',a)[0])
    #    72 casillas de letras por línea (antes 35)
    assert w(0x892fa7c)==arma('addu s2,s2,v0',0)[0]; ponw(0x892fa7c,arma('addiu s2,s2,72',0)[0])
    assert w(0x892e730)==0x00023140; ponw(0x892e730,0x00023180)    # y 64 por opción (antes 32)
    # 2) opciones: sitio propio de 256 bytes por opción (antes 64)
    COP=rutina(f"""
        lw v1,-0x74e8(gp)
        lw v1,0xdc(v1)
        sll v1,v1,8
        lui s0,{hi(OPC)}
        addiu s0,s0,{lo(OPC)}
        addu s0,s0,v1
        j {DES}
        move a0,s0""")
    assert w(0x892e70c)==arma('jal 0x8911bfc',0x892e70c)[0]; ponw(0x892e70c,arma(f'jal {COP}',0x892e70c)[0])
    HOP=rutina(f"""
        lw v1,-0x74e8(gp)
        lb v1,6(v1)
        sll v1,v1,8
        lui a0,{hi(OPC)}
        addiu a0,a0,{lo(OPC)}
        j 0x892ee04
        addu a0,a0,v1""")
    assert w(0x892e7d8)==arma('jal 0x892ee04',0x892e7d8)[0]; ponw(0x892e7d8,arma(f'jal {HOP}',0x892e7d8)[0])
    SOP=rutina(f"""
        srl a2,s0,1
        j {COM}
        nop""")
    assert w(0x892ee54)==arma('jal 0x890ef5c',0x892ee54)[0]; ponw(0x892ee54,arma(f'jal {SOP}',0x892ee54)[0])
    #    título de la escena en los datos guardados: sin espacios entre letras
    TIT=rutina(f"""
        addiu sp,sp,-0x10
        sw ra,0xc(sp)
        jal 0x8991ae8
        nop
        move a1,v0
        lui a0,{hi(FIN)}
        addiu a0,a0,-0x100
        jal {COM}
        addiu a2,zero,70
        lui v0,{hi(FIN)}
        addiu v0,v0,-0x100
        lw ra,0xc(sp)
        jr ra
        addiu sp,sp,0x10""")
    assert w(0x898f170)==arma('jal 0x8991ae8',0x898f170)[0]; ponw(0x898f170,arma(f'jal {TIT}',0x898f170)[0])
    #    y el tiempo de juego con cifras normales
    TIE=rutina(f"""
        addiu sp,sp,-0x10
        sw ra,0xc(sp)
        jal 0x89983ac
        nop
        lui t0,{hi(FIN)}
        addiu t0,t0,-0x180
        otro:
        lbu t8,0(v0)
        lbu v1,1(v0)
        beq t8,zero,ya
        addiu v0,v0,2
        addiu t9,zero,0x81
        beq t8,t9,otro
        addiu t9,zero,0x82
        bne t8,t9,una
        nop
        addiu t8,v1,-0x1f
        una:
        sb t8,0(t0)
        beq zero,zero,otro
        addiu t0,t0,1
        ya:
        sb zero,0(t0)
        lui v0,{hi(FIN)}
        addiu v0,v0,-0x180
        lw ra,0xc(sp)
        jr ra
        addiu sp,sp,0x10""")
    assert w(0x898f178)==arma('jal 0x89983ac',0x898f178)[0]; ponw(0x898f178,arma(f'jal {TIE}',0x898f178)[0])
    # 2b) listas y fichas: cada letra avanza lo que mide (antes: paso fijo). El ancho se apunta al preparar el texto
    #     casilla = (tamaño de letra & 15) * 8192 + número de letra
    PON=rutina(f"""
        addiu sp,sp,-0x20
        sw ra,0x1c(sp)
        sw a0,0(sp)
        sw a1,4(sp)
        lbu v0,0(a1){UNO.format(c='v0')}
        beq t8,zero,guarda
        lbu v1,8(s5)
        addiu a0,sp,8
        jal 0x893df80
        move a2,a1
        lbu v1,9(sp)
        guarda:
        lw a0,0(sp)
        srl t8,a0,16
        andi t8,t8,15
        sll t8,t8,13
        andi t9,a0,0x1fff
        addu t9,t9,t8
        lui t8,{hi(ANCHOS)}
        addu t8,t8,t9
        sb v1,0(t8)
        lw a1,4(sp)
        lw ra,0x1c(sp)
        j 0x898ca44
        addiu sp,sp,0x20""")
    AVA={r:rutina(f"""
        lbu t8,4({r})
        andi t8,t8,15
        sll t8,t8,13
        andi a0,s0,0x1fff
        addu a0,a0,t8
        lui t8,{hi(ANCHOS)}
        addu a0,a0,t8
        jr ra
        lbu a0,0(a0)""") for r in ('s3','s4')}
    assert w(0x8947824)==arma('jal 0x898ca44',0x8947824)[0]; ponw(0x8947824,arma(f'jal {PON}',0x8947824)[0])
    for a in (0x8947968,0x8947a10,0x8947abc,0x8947b78):
        assert w(a)&0xfc1fffff==0x90040008 and w(a+4)&0xffff0000==0x8fa30000,hex(a); ponw(a,arma(f"jal {AVA['s3' if w(a)>>21&31==19 else 's4']}",a)[0])
    # 2c) fechas: día/mes en vez de mes月día日
    for a,t in CORTOS.items():
        b=b''.join(bytes([c,0x20]) for c in letras.codifica(t)); e=d.index(b'\0',a-B); assert len(b)<=e-(a-B),hex(a); d[a-B:e]=b.ljust(e-(a-B),b'\0')
    assert w(0x8932a78)==arma('move a0,s1',0)[0] and w(0x8932a7c)==arma('move a1,s0',0)[0]
    ponw(0x8932a78,arma('move a0,s0',0)[0]); ponw(0x8932a7c,arma('move a1,s1',0)[0])
    assert w(0x89a0814)&0xffff==0x6008 and w(0x89a0868)&0xffff==0x6009; ponw(0x89a0814,w(0x89a0814)+1); ponw(0x89a0868,w(0x89a0868)-1)
    assert w(0x8998ad4)&0xffff==0xe9 and w(0x8998afc)&0xffff==0xe8; ponw(0x8998ad4,w(0x8998ad4)-1); ponw(0x8998afc,w(0x8998afc)+1)   # lista de partidas
    # 2c) créditos: cada letra avanza su ancho real (lo ya avanzado se guarda en FIN-0x900)
    AVC=rutina(f"""
        lui t9,{hi(FIN)}
        addiu t9,t9,-0x900
        beq a0,zero,cero
        addu t8,zero,zero
        lbu t8,4(s0)
        andi t8,t8,15
        sll t8,t8,13
        addiu a0,s1,-1
        andi a0,a0,0x1fff
        addu a0,a0,t8
        lui t8,{hi(ANCHOS)}
        addu a0,a0,t8
        lbu a0,0(a0)
        lw t8,0(t9)
        addu t8,t8,a0
        cero:
        sw t8,0(t9)
        lw v1,0(s4)
        jr ra
        addu v1,v1,t8""")
    assert w(0x898c734)==arma('sw v1,0x20(sp)',0)[0] and w(0x898c72c)==0x2012
    for k,t in enumerate((f'jal {AVC}','move a0,s2','addiu v0,zero,1','nop','nop','nop')): ponw(0x898c71c+4*k,arma(t,0x898c71c+4*k)[0])
    # 2d) título de capítulo: sitio propio (el original solo admite 31 letras)
    TB=FIN-0x400
    for l,o,m,dst,src in ((0x8991bd0,0x8991bd4,0x8991be0,'a0','v0'),(0x8991bec,0x8991bf8,0x8991c0c,'a0','a0'),(0x8991c14,0x8991c18,0x8991c24,'a0','v0'),(0x8991c2c,0x8991c34,0x8991c38,'v1','a0')):
        assert w(l)==arma('lui at,0xa',0)[0] and w(o)&0xffff==0xbe30 and w(m)==arma(f'addu {dst},{src},at',0)[0],hex(m)
        ponw(l,arma(f'lui at,{TB>>16}',0)[0]); ponw(o,arma(f'ori at,at,{TB&0xffff}',0)[0]); ponw(m,arma(f'move {dst},at',0)[0])
    #     y "ARCHIVO 10": más casillas para el número (usa de medida un texto más largo)
    assert w(0x8a0c858)==0x8a0c798; ponw(0x8a0c858,0x8a0c818)
    # 2e) descripción de los atajos: hueco para 200 letras (el original reserva 100)
    RES=rutina(f"""
        lui t8,{hi(FIN)}
        addiu t8,t8,-0x1000
        sw t8,0xa0(a0)
        lui v0,0x4081
        ori v0,v0,0x4081
        addiu t9,t8,400
        mas:
        sw v0,0(t8)
        addiu t8,t8,4
        bne t8,t9,mas
        nop
        sw zero,0(t8)
        j 0x8947870
        nop""")
    assert w(0x8997e24)==arma('jal 0x8947870',0x8997e24)[0]; ponw(0x8997e24,arma(f'jal {RES}',0x8997e24)[0])
    # 3) textos: crudos (los convierte la consola) en la misma ventana de 64 KB
    faltan=[]
    def cambia(a,r,n):
        for y in r:
            if y[0]=='d': ponw(y[1],n)
            else:
                _,l,q=y; assert w(q)>>26==9,hex(q)
                if hi(n)!=(w(l)&0xffff):
                    if len(luis[l])>1: avisa('lui compartido',hex(l),hex(a)); continue
                    ponw(l,w(l)&0xffff0000|hi(n))
                ponw(q,w(q)&0xffff0000|n&0xffff)
    for a,es,r in crudos:
        b=letras.codifica(es)+b'\0'; n=P.saca(len(b),1,(0x8a08000,0x8a18000)); d[n-B:n-B+len(b)]=b; cambia(a,r,n)
    #    pares: textos compactos repartidos por los huecos + despliegue al arrancar
    L={}
    for a,es,r in pares: L.setdefault(letras.codifica(es)+b'\0',[]).append((a,r))
    def desplegado(b):
        k=0; i=0
        while b[i]: i+=1 if (0x20<=b[i]<0x7f or 0xa0<=b[i]<0xe0) and b[i:i+2] not in (b'%N',b'%s') else 2; k+=2
        return k+2
    # se reparten de mayor a menor en los huecos: [origen,fin,destino]*
    TR=[]; tn=P.saca(12*48+4,4); dst=MENU
    INI=rutina(f"""
        addiu sp,sp,-0x20
        sw ra,0x1c(sp)
        sw s0,0x18(sp)
        lui s0,{hi(tn)}
        addiu s0,s0,{lo(tn)}
        trozo:
        lw a1,0(s0)
        beq a1,zero,listo
        lw a0,8(s0)
        texto:
        jal {DES}
        nop
        lw v0,4(s0)
        bne a1,v0,texto
        nop
        beq zero,zero,trozo
        addiu s0,s0,12
        listo:
        lw s0,0x18(sp)
        lw ra,0x1c(sp)
        j 0x898e6d0
        addiu sp,sp,0x20""")
    Q=sorted(L,key=len,reverse=True)
    for n,a in sorted(((b-a,a) for a,b in P.h),reverse=True):
        p=a; ini=dst; k=0
        while k<len(Q):
            b=Q[k]
            if p+len(b)>a+n: k+=1; continue
            d[p-B:p-B+len(b)]=b; p+=len(b); Q.pop(k)
            for x,r in L[b]: cambia(x,r,dst)
            dst+=desplegado(b)
        if p>a:
            TR.append((a,p,ini)); P.h.remove([a,a+n])
            if p<a+n: P.h.append([p,a+n])
    assert not Q,('no caben los menús',len(Q),sum(map(len,Q)),'libre',P.libre()); assert len(TR)<=48,len(TR); assert dst<HIST,hex(dst)
    struct.pack_into('<%dI'%(3*len(TR)+1),d,tn-B,*[x for t in TR for x in t],0)
    P.h.sort()
    assert w(0x893e3f0)==arma('jal 0x898e6d0',0x893e3f0)[0]; ponw(0x893e3f0,arma(f'jal {INI}',0x893e3f0)[0])
    return dst-MENU,P.libre()
