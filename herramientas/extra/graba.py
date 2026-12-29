import sys,time,os; sys.path.insert(0,'herramientas'); import pp
from PIL import Image
R='trabajo/img/r'
for f in os.listdir(R): os.remove(R+'/'+f)
pp.press('circle'); time.sleep(.8); pp.press('circle'); t=time.time(); n=0
while time.time()-t<float(sys.argv[1]):
    f=f'{R}/{n:03}.png'; pp.shot(f); Image.open(f).convert('RGB').resize((480,272)).save(f); n+=1; time.sleep(float(sys.argv[2]))
print(n)
