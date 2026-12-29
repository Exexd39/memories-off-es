"""dibujos.py : quita el japonés escrito a mano de los dibujos y lo escribe en español  (og/ -> es/)"""
import os; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=os.path.dirname(os.path.abspath(__file__)); K=4
F={'g':A+'/fuentes/GochiHand-Regular.ttf','p':A+'/fuentes/PatrickHand-Regular.ttf'}
def dil(m,r):
    i=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)); return np.array(i)>0
def caja(v,r):
    """media de una caja de 2r+1 píxeles de lado"""
    for eje in (0,1):
        q=np.pad(v,[(r+1,r) if e==eje else (0,0) for e in (0,1)],mode='edge').cumsum(eje); n=v.shape[eje]
        v=(np.take(q,range(2*r+1,2*r+1+n),eje)-np.take(q,range(0,n),eje))/(2*r+1)
    return v
def borra(a,m,semilla=1):
    """rellena la zona m con lo que la rodea (difusión) y le pone grano de papel"""
    a=a.astype(float); s=a.copy(); w=(~m).astype(float)
    # arranque: medias cada vez más anchas
    f=np.zeros_like(a); ok=np.zeros(m.shape,bool)
    for r in (3,6,12,24,48):
        W=caja(w,r)
        for c in range(3):
            v=caja(a[...,c]*w,r)
            q=(W>.02)&~ok&m; f[...,c][q]=(v/np.maximum(W,1e-6))[q]
        ok|=(W>.02)&m
    s[m]=f[m]
    for _ in range(400):
        p=np.pad(s,((1,1),(1,1),(0,0)),mode='edge'); n=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4; s[m]=n[m]
    g=np.random.default_rng(semilla).normal(0,1,m.shape); g=(g+caja(g,1)*2); g=g/g.std()*3.2
    s[m]+=g[m][:,None]; return np.clip(s,0,255).round().astype(np.uint8)
def letrero(im,xy,txt,t,color,fu='g',giro=0,grueso=0,borde=None,alfa=255,sep=.92,centro=False):
    """texto a mano, dibujado a 4x y girado un poco"""
    f=ImageFont.truetype(F[fu],int(t*K)); L=txt.split('\n'); h=int(t*K*sep)
    W=max(int(f.getlength(l)) for l in L)+40+4*grueso; H=h*len(L)+60; c=Image.new('RGBA',(W,H),color+(0,)); d=ImageDraw.Draw(c)
    for k,l in enumerate(L):
        x=20+((W-40-f.getlength(l))/2 if centro else 0)
        if borde: d.text((x,10+k*h),l,font=f,fill=borde+(255,),stroke_width=grueso+int(3.2*K),stroke_fill=borde+(255,))
        d.text((x,10+k*h),l,font=f,fill=color+(255,),stroke_width=grueso,stroke_fill=color+(255,))
    c=c.rotate(giro,expand=True,resample=Image.BICUBIC); c=c.resize((c.width//K,c.height//K),Image.LANCZOS)
    if alfa<255: c.putalpha(c.getchannel('A').point(lambda v:v*alfa//255))
    im.alpha_composite(c,xy)
def abre(n): return np.array(Image.open(f'{A}/og/{n}.png').convert('RGB'))
def rect(m,*R):
    q=np.zeros(m.shape,bool)
    for x0,y0,x1,y1 in R: q[y0:y1,x0:x1]=True
    return m&q
NEG=(18,18,20)
def pinta(n,a): im=Image.fromarray(a).convert('RGBA'); return im
def guarda(n,im): im.save(f'{A}/es/{n}.png')
if __name__=='__main__':
    os.makedirs(A+'/es',exist_ok=True)
    osc=lambda a,t=120: a.max(2)<t
    # A: presentación
    a=abre('SBG26A'); m=rect(osc(a,150),(123,26,142,76),(50,55,72,125),(205,193,224,243)); m=dil(m,2)
    mor=rect((a[...,1]<118)&(a[...,0]>105)&(a[...,2]>105),(186,2,352,48)); m|=dil(mor,2)
    im=pinta('SBG26A',borra(a,m)); letrero(im,(188,6),'Casa de Daimonji',25,(133,62,125),giro=4,grueso=2)
    letrero(im,(106,42),'Tomoya',17,NEG,giro=-4); letrero(im,(24,84),'Yue-chan',17,NEG,giro=-5); letrero(im,(200,200),'Yo',20,NEG,giro=3); guarda('SBG26A',im)
    # B: el estanque
    a=abre('SBG26B'); m=dil(rect(osc(a,150),(222,18,243,79),(236,10,266,62)),2)
    mor=rect((a[...,1]<118)&(a[...,0]>120)&(a[...,2]>110),(42,4,190,44)); m|=dil(mor,2)&~dil(osc(a,105),1)
    im=pinta('SBG26B',borra(a,m)); letrero(im,(38,8),'Casa de Daimonji',22,(150,85,140),giro=3,grueso=1)
    letrero(im,(217,20),'Yue-chan,\nqueriendo\nimitarlo',15,NEG,giro=-3,sep=.86); guarda('SBG26B',im)
    # C: se queda el garabato y se añade la traducción
    a=abre('SBG26C'); im=pinta('SBG26C',a); letrero(im,(20,186),'¿Real?',36,(196,58,52),giro=8,grueso=5,alfa=215); guarda('SBG26C',im)
    # D: el golpe
    a=abre('SBG26D'); r,g,b=[a[...,k].astype(int) for k in range(3)]
    am=((r>185)&(g>185)&(b<140))|((r<125)&(g<115)&(b<60)&(r-b>22))
    m=dil(rect(am,(50,0,214,84),(200,48,246,82),(214,48,250,100)),3); m&=~((np.indices(m.shape)[0]>93))
    t=dil(rect(osc(a,150),(38,202,85,253),(240,180,262,230)),2)
    im=pinta('SBG26D',borra(a,m|t)); letrero(im,(50,0),'¡ZAS!',78,(240,238,60),giro=6,grueso=8,borde=(66,62,14))
    letrero(im,(26,203),'Yue-chan, a lo\nsuyo, comiendo\ndango',15,NEG,giro=2,sep=.86); letrero(im,(207,186),'Un señor\nque parece\nmuy fuerte',14,NEG,giro=2,sep=.86); guarda('SBG26D',im)
    # retrato pintarrajeado
    a=abre('SBG26'); m=dil(rect(a.max(2)<26,(164,196,302,264)),2)
    im=pinta('SBG26',borra(a,m)); letrero(im,(166,198),'¡GUAU!',46,(4,4,4),giro=-7,grueso=7); guarda('SBG26',im)
