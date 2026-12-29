"""rotulos.py : rótulos de los menús en español  (og/ -> es/)"""
import os; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=os.path.dirname(os.path.abspath(__file__)); K=4
Z='/usr/share/fonts/OTF/Z003-MediumItalic.otf'; N=B=None
for d in ('/usr/share/fonts/TTF','/usr/share/fonts/truetype','/usr/share/fonts/liberation-fonts-ttf','/usr/share/fonts'):
    for r,_,f in os.walk(d):
        for x in f:
            if x=='LiberationSansNarrow-Regular.ttf': N=r+'/'+x
            if x=='LiberationSansNarrow-Bold.ttf': B=r+'/'+x
def og(n): return Image.open(f'{A}/og/{n}.png').convert('RGBA')
def guarda(n,im): im.save(f'{A}/es/{n}.png')
def ancho(t,f,s): return ImageFont.truetype(f,s*K).getlength(t)/K
def capa(tam,x,base,t,f,s,maxw=None,centro=None,trazo=0):
    """máscara (0-255) con el texto; base = línea de apoyo. Si no cabe en maxw lo encoge a lo ancho"""
    F=ImageFont.truetype(f,s*K); w=F.getlength(t)/K; m=Image.new('L',(tam[0]*K,tam[1]*K),0)
    c=Image.new('L',(int(w*K)+8*K,tam[1]*K),0); ImageDraw.Draw(c).text((4*K,base*K),t,font=F,fill=255,anchor='ls',stroke_width=trazo)
    if maxw and w>maxw: e=maxw/w; c=c.resize((int(c.width*e),c.height),Image.LANCZOS); w=maxw
    else: e=1
    if centro is not None: x=centro-w/2
    m.paste(c,(round((x-4*e)*K),0)); return m.resize(tam,Image.LANCZOS)
def pega(im,m,color,fuerza=1.0):
    c=Image.new('RGBA',im.size,color+(0,)) if isinstance(color,tuple) else color; c.putalpha(m.point(lambda v:min(255,int(v*fuerza)))); im.alpha_composite(c)
def sombra(m,dx=1,dy=1,r=.8): 
    s=Image.new('L',m.size,0); s.paste(m,(dx,dy)); return s.filter(ImageFilter.GaussianBlur(r))
def degradado(tam,x0,x1,c0,c1):
    t=np.clip((np.arange(tam[0])-x0)/max(1,x1-x0),0,1)[None,:,None]; a=np.array(c0)*(1-t)+np.array(c1)*t
    return Image.fromarray(np.dstack([np.repeat(a,tam[1],0),np.zeros(tam[::-1])]).round().astype(np.uint8),'RGBA')

def controles():
    im=og('HE_BG'); d=ImageDraw.Draw(im)
    C=[((9,25,229,42),['Salto forzado / Mover el cursor en las opciones']),((236,25,469,42),['Avance rápido / Mover el cursor en opciones y menús']),
       ((130,67,348,96),['Mover el cursor en las opciones','Desplazar el historial']),((130,101,348,113),['Abrir el historial']),((130,118,348,130),['Abrir el menú del sistema']),
       ((130,135,348,161),['Avanzar el texto','Elegir una opción (activa el modo automático)']),((130,166,348,179),['Cancelar / Ocultar la ventana de texto']),
       ((130,184,348,211),['Mover el cursor en las opciones','Desplazar el historial']),((50,247,186,265),['Igual que el botón START']),((199,247,428,265),['Empezar el juego / Avance rápido SÍ / NO'])]
    a=np.array(im)
    for (x0,y0,x1,y1),L in C:
        a[y0:y1+1,x0:x1+1]=(255,255,255,255)
    im=Image.fromarray(a)
    for (x0,y0,x1,y1),L in C:
        alto=13; y=(y0+y1+1)/2-alto*len(L)/2
        for k,t in enumerate(L): pega(im,capa(im.size,x0+5,y+k*alto+10.2,t,N,12.5,x1-x0-9),(0,0,0),1.25)
    # título: "Control Manual" en negrita, a la derecha del cuadradito
    t=np.array(im); t[5:19,37:140]=t[12,200]; im=Image.fromarray(t); im2=capa(im.size,38,16.6,'Controles','/usr/share/fonts/TTF/LiberationSans-Bold.ttf' if os.path.exists('/usr/share/fonts/TTF/LiberationSans-Bold.ttf') else B,12)
    pega(im,im2,(60,50,70),1.1); guarda('HE_BG',im)
TT=['Primeros recuerdos','Segundos recuerdos','Tus recuerdos','Sistema','???','Primeros recuerdos','Segundos recuerdos','Tus recuerdos','Sistema','Continuar','Nueva partida','Primera historia','Segunda historia','Historia Pure','Continuar','Carga rápida','Atajos','Historias extra','Álbum','Música','Resultados','Guardar sistema','Cargar sistema','???','Opciones','Epílogos']
def titulo():
    im=Image.new('RGBA',(384,624),(0,0,0,0))
    for k,t in enumerate(TT):
        for col in (0,1):
            if 5<=k<=9 and col: continue
            color=(9,127,208) if not col else (66,114,156)
            if 5<=k<=9: color=(83,82,80)
            r=Image.new('RGBA',(192,24),(0,0,0,0)); m=capa((192,24),0,16.7,t,Z,23,160,centro=96+2*col); pega(r,sombra(m,2,2,1.1),(110,115,125),.55); pega(r,m,color,1.25)
            if 5<=k<=9:
                b=np.where(np.array(m)>40)[1]; ImageDraw.Draw(r).line([(b.min(),20),(b.max(),20)],fill=color+(255,))
            im.paste(r,(192*col,24*k))
    guarda('TT_MENU',im)
    im=og('TT_PRESS'); a=np.array(im); a[0:44]=0; im=Image.fromarray(a); m=capa(im.size,0,30,'Pulsa START',Z,24,190,centro=192); g=capa(im.size,0,30,'Pulsa START',Z,24,190,centro=192,trazo=6)
    pega(im,g,(88,112,214),1.2); pega(im,m,(214,226,255),1.25); guarda('TT_PRESS',im)
def raya(im,y,x0=20,x1=166,c0=(84,170,236)):
    a=np.array(im).astype(float); H=[(17,.55),(18,1),(19,1),(20,1),(21,.55)]
    for x in range(x0,x1):
        t=(x-x0)/(x1-x0); c=np.array(c0)*(1-min(1,t*2.2))+np.array((255,255,255))*min(1,t*2.2); al=1 if t<.6 else (1-t)/.4
        for h,f in H:
            if x==x0 and h in(17,21): continue
            f2=f if t<.35 else max(0,f-(t-.35)*1.4*abs(h-19)); a[y+h,x]=(*c,255*al*f2)
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
def cabecera(im,y,t,x=25,c0=(66,150,222),c1=(58,78,196),maxw=150):
    im=raya(im,y); r=Image.new('RGBA',(192,24),(0,0,0,0)); m=capa((192,24),x,17.6,t,Z,25,maxw); w=min(maxw,ancho(t,Z,25)); pega(r,sombra(m,1,1,.6),(24,34,70),.75); pega(r,m,degradado((192,24),x,x+w,c0,c1),1.25)
    im.alpha_composite(r,(0,y)); return im
def cabeceras():
    im=Image.new('RGBA',(192,192),(0,0,0,0))
    for k,t in enumerate(['Guardar','Cargar','Opciones','Historias extra','Carga rápida','Atajos','Historial']): im=cabecera(im,24*k,t)
    guarda('OP_TITLE',im)
    for n,t,x in (('AL_TITLE','Álbum',14),('CL_TITLE','Resultados',14),('MU_TITLE','Música',14)): guarda(n,cabecera(Image.new('RGBA',(192,24),(0,0,0,0)),0,t,x,(52,140,200),(56,96,200)))
def cajas(n,L,x0,x1,alto=18,f=Z,s=17,color=(56,128,200),base=13.6,sombra_=(90,100,110)):
    """cajitas de ayuda: limpia desde x0 (a la derecha del botón) y escribe; L = {fila: (texto, x0 propio)}"""
    im=og(n); a=np.array(im)
    for k,v in L.items():
        t,xa=v if isinstance(v,tuple) else (v,x0)
        for y in range(alto*k+(1 if n!='SV_PARTS2' else 3),alto*k+(17 if n!='SV_PARTS2' else 16)):      # el fondo es lo más claro de cada línea
            q=a[y,xa:x1]; a[y,xa:x1]=q[np.argsort(q[:,:3].astype(int).sum(1),kind='stable')[int(len(q)*.85)]] if n!='SV_PARTS2' else (255,255,255,255)
    im=Image.fromarray(a)
    for k,v in L.items():
        t,xa=v if isinstance(v,tuple) else (v,x0)
        r=Image.new('RGBA',(im.width,alto),(0,0,0,0)); m=capa(r.size,0,base,t,f,s,x1-xa-3,centro=(xa+x1)/2)
        if sombra_: pega(r,sombra(m,1,1,.4),sombra_,.55)
        pega(r,m,color,1.25); im.alpha_composite(r,(0,alto*k))
    return im
def ayudas():
    guarda('RD_HELP',cajas('RD_HELP',{0:'Voces',1:'Volver',2:'Oír una',3:'Oír todas',4:'Parar'},17,81))
    guarda('MU_PARTS',cajas('MU_PARTS',{5:'Normal',6:'Intro',7:'Ocultar',8:'Fijo',9:'Marcadas',10:'Todas'},18,69))
    guarda('AL_PARTS',cajas('AL_PARTS',{0:'Siguiente',1:'Volver',2:'Volver',3:'Tamaño',4:'Sin menú',5:'Mover',6:'Zoom',7:'Marcar',8:('Todas',21),9:('Página',31),10:'Tamaño',11:'Original'},18,74))
    im=cajas('SV_PARTS2',{0:'Cambiar título',1:'Ocultar'},17,81,f=B,s=12,color=(40,46,60),base=13,sombra_=None); o=og('SV_PARTS2')
    # L Guardar <> Cargar : se conservan el botón y las flechas del original
    fl=o.crop((43,36,55,54)); d=np.array(im); d[39:52,14:82]=(255,255,255,255); im=Image.fromarray(d); im.paste(fl,(45,36),fl)
    for t,x,w in (('Guardar',15,30),('Cargar',57,25)): pega(im,capa(im.size,x,36+13,t,B,11,w),(40,46,60),1.25)
    guarda('SV_PARTS2',im)
    im=og('CSAVED'); a=np.array(im)
    for y in range(4,21): a[y,10:110]=a[y,9]
    im=Image.fromarray(a); m=capa(im.size,0,16.5,'Guardado rápido',Z,19,102,centro=59.5); pega(im,sombra(m,1,1,.5),(14,18,50),.9); pega(im,m,(255,255,255),1.25); guarda('CSAVED',im)
    im=og('OP_PARTS'); a=np.array(im); q=a[74:92,266:286].reshape(-1,4); a[75:91,266:286]=q[q[:,:3].astype(int).sum(1).argmax()]; im=Image.fromarray(a)      # iconito タイトル -> T
    m=capa(im.size,0,88.5,'T',B,16,centro=276,trazo=2); pega(im,sombra(m,1,1,.4),(30,50,80),.8); pega(im,m,(45,140,215),1.2)
    guarda('OP_PARTS',im)
if __name__=='__main__':
    os.makedirs(A+'/es',exist_ok=True); assert N and B; controles(); titulo(); cabeceras(); ayudas()
