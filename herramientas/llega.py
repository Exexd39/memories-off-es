"""espera el arranque, pasa el aviso de cargar y llega al menú del título"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0])
from PIL import Image
t0=time.time()
while True:
    try: import pp; break
    except Exception:
        if time.time()-t0>25: raise
        time.sleep(.4)
V='trabajo/img/v.png'
def ve(): pp.shot(V); return Image.open(V).convert('RGB')
def px(im,x,y): return im.getpixel((int(im.width*x),int(im.height*y)))
aviso=0
while time.time()-t0<45:
    try: im=ve()
    except Exception: time.sleep(.4); continue
    a=px(im,.5,.02)
    if all(28<v<50 for v in a): pp.press('cross',3); aviso=1; time.sleep(.6); continue
    if aviso:
        # menú: logo + letras azules a la izquierda (New Game)
        L=im.crop((int(im.width*.12),int(im.height*.53),int(im.width*.36),int(im.height*.88))).resize((60,60)); n=sum(1 for r,g,b in list(L.getdata()) if b>r+40 and b>g+10 and r<140)
        c=px(im,.2,.15)
        if n>60 and ve() and px(ve(),.02,.5)!=None and min(px(im,.06,.95))>200: print('menú',round(time.time()-t0,1)); break
        pp.press('start',3); time.sleep(.7)
    else: time.sleep(.4)
