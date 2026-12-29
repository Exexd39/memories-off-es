import sys,glob,os
from PIL import Image,ImageDraw
d,sal,k0,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); W=11; L=[]
for p in sorted(glob.glob(d+'/*.png')):
    i=Image.open(p).convert('RGBA'); b=Image.new('RGB',i.size); b.paste(i,(0,0),i)
    if max(x[1] for x in b.getextrema())>40: L.append((p,b))
print(len(L)); L=L[k0:k0+n]
o=Image.new('RGB',(W*164,-(-len(L)//W)*102),(60,60,60)); q=ImageDraw.Draw(o)
for k,(p,i) in enumerate(L):
    x,y=k%W*164,k//W*102; o.paste(i,(x,y+10)); q.text((x,y-1),os.path.basename(p)[:-4],fill=(255,255,0))
o.save(sal)
