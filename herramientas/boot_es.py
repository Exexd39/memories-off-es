"""Parches del programa (BOOT.BIN): letra proporcional con tildes y escenas de más de 64 KB."""
import os,sys,struct; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import letras,menus; from mips import arma
B=0x8900000-0x54
BUF=0x9B50000                 # zona nueva para la escena (128 KB), detrás de la memoria del programa
TAB=0x89b4730                 # tablas de anchos, sobre mensajes de error del video que no se usan
def pon(d,a,txt,antes=None):
    w=arma(txt,a); o=a-B
    if antes is not None:
        v=struct.unpack_from('<%dI'%len(antes),d,o); assert list(v)==antes,(hex(a),[hex(x) for x in v])
    struct.pack_into('<%dI'%len(w),d,o,*w); return a+4*len(w)
def parcha(d,avisa=print):
    d=bytearray(d); w=lambda a:struct.unpack_from('<I',d,a-B)[0]
    # 1) los bytes A0-DF también son letras de un byte
    pon(d,0x893df50,"""
        andi v1,a0,0xff
        addiu v0,v1,-0x20
        sltiu v0,v0,0x5f
        addiu v1,v1,-0xa0
        sltiu v1,v1,0x40
        jr ra
        or v0,v0,v1""")
    # 2) ancho de cada letra según la tabla (antes: 15 fijo)
    hi=(TAB+0x8000)>>16; lo=(TAB&0xffff)-(0x10000 if TAB&0x8000 else 0)
    f=pon(d,0x893df80,f"""
        lbu v1,0(a2)
        lbu a3,1(a2)
        sb zero,0(a0)
        lui v0,{hi}
        addiu a1,zero,0x81
        bne v1,a1,lee
        nop
        addiu v1,a3,0x100
        lee:
        addiu a1,zero,0x82
        bne v1,a1,tabla
        addiu a1,a3,-0x4f
        sltiu a1,a1,10
        bne a1,zero,cifra
        addiu v0,zero,12
        lui v0,{hi}
        tabla:
        addu v0,v0,v1
        lbu v0,{lo}(v0)
        cifra:
        jr ra
        sb v0,1(a0)""")
    tb=letras.T+letras.T81
    v=d[TAB-B:TAB-B+len(tb)]; assert all(x<0x7f for x in v) and TAB-B+len(tb)<0x89b4915-B
    d[TAB-B:TAB-B+len(tb)]=tb
    # 3) siempre la fuente incluida en el juego (la de la consola puede no tener tildes)
    assert w(0x893e6ec)==0x00031880; pon(d,0x893e6ec,'addiu v1,zero,4')
    assert w(0x893e444)==0x00a08021; pon(d,0x893e444,'addiu s0,zero,1')
    x=w(0x893e7e8); assert x>>16==0x1680; struct.pack_into('<I',d,0x893e7e8-B,x&0xffff|0x10000000)   # sin encoger la letra
    # 4) el byte libre de la instrucción de texto guarda los 64 KB de más
    ay=f; f=pon(d,ay,"""
        lbu a1,1(s0)
        sll a1,a1,16
        addu v1,v1,a1
        jr ra
        addu v1,v1,a0"""); assert f<=0x893e004
    assert w(0x8935c24)==0x96030002 and w(0x8935c30)==0x00831821
    pon(d,0x8935c24,f"""
        lw v0,-0x7504(gp)
        lw a0,0xc(a0)
        jal {ay}
        lhu v1,2(s0)""")
    # 5) la escena se copia a una zona de 128 KB
    for a in (0x8920338,0x892034c,0x8924670,0x8924ce0,0x893384c,0x89359a0,0x8937580,0x8937644,0x89377c8):
        x=w(a); assert x>>26==9 and x&0xffff==0x3220,hex(a)
        struct.pack_into('<I',d,a-B,15<<26|x&0x1f0000|BUF>>16)
    assert w(0x8920328)==0x3c060001; pon(d,0x8920328,'lui a2,2')
    assert struct.unpack_from('<I',d,52+20)[0]==0x123e780
    struct.pack_into('<I',d,52+20,menus.TOPE-0x8900000)
    # 6) menús, historial y opciones
    menus.parcha(d,avisa)
    return bytes(d)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(parcha(open(sys.argv[1],'rb').read()))
