"""resiste.py SEGUNDOS : juega solo con salto forzado, eligiendo decisiones al azar; avisa si la pantalla se queda parada. Capturas en trabajo/img/r/"""
import sys,time,random,os,io,hashlib; sys.path.insert(0,__file__.rsplit('/',1)[0]); import pp
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/trabajo/img/r'; os.makedirs(R,exist_ok=True)
for f in os.listdir(R): os.remove(R+'/'+f)
t0=time.time(); n=0; ult=None; iguales=0
L=lambda v: pp.call('input.buttons.send',buttons={'ltrigger':v})     # L = salto forzado; con L apretado no se puede elegir
try:
    while time.time()-t0<float(sys.argv[1]):
        L(True); time.sleep(2.5); L(False); time.sleep(.3)
        for _ in range(random.randint(1,3)): pp.press('down'); time.sleep(.15)
        pp.press('circle'); time.sleep(.4)
        if n%4==3: pp.press('start'); time.sleep(.3); pp.press('start')     # por si es un vídeo
        f=f'{R}/{n:03}.png'; pp.shot(f); im=Image.open(f).convert('RGB').resize((480,272)); im.save(f); h=hashlib.md5(im.tobytes()).hexdigest()
        iguales=iguales+1 if h==ult else 0; ult=h; n+=1
        if iguales>5: print('parada en',f,round(time.time()-t0)); break
finally: L(False)
print('capturas',n,'en',round(time.time()-t0),'s')
