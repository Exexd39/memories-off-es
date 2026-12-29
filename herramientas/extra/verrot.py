from PIL import Image
o=Image.new('RGB',(1500,1300),(70,90,120)); D='imagenes/es/'
def p(n,b,pos,k,bg=None):
    c=Image.open(D+n+'.png').convert('RGBA'); c=c.crop(b) if b else c; c=c.resize((c.width*k,c.height*k),Image.LANCZOS)
    if bg: o.paste(bg,(*pos,pos[0]+c.width,pos[1]+c.height))
    o.paste(c,pos,c)
p('HE_BG',None,(0,0),2); p('TT_MENU',(0,0,384,312),(0,550),1,(250,250,250)); p('TT_MENU',(0,312,384,624),(0,870),1,(250,250,250)); p('OP_TITLE',None,(400,550),2); p('TT_PRESS',None,(400,940),2)
p('RD_HELP',None,(980,0),2); p('MU_PARTS',(0,80,96,220),(980,200),2); p('AL_PARTS',None,(1200,0),3); p('CSAVED',None,(980,660),3); p('SV_PARTS2',None,(980,740),4); p('AL_TITLE',None,(800,550),2);
p('OP_PARTS',(192,48,384,96),(800,1150),3); p('CL_TITLE',None,(400,1140),2); p('MU_TITLE',None,(400,1200),2); o.save('trabajo/img/zoom.png')
