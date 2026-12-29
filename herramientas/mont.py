import sys; from PIL import Image
o,*f=sys.argv[1:]; n=len(f); c=min(n,int(3)); W,H=480,272
m=Image.new('RGB',(W*c,H*((n+c-1)//c)))
for i,x in enumerate(f): m.paste(Image.open(x).convert('RGB').resize((W,H)),(W*(i%c),H*(i//c)))
m.save(o)
