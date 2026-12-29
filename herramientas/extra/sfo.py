import struct,glob,os
for n in sorted(glob.glob(os.path.expanduser('~/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/SAVEDATA/*'))):
    d=open(n+'/PARAM.SFO','rb').read(); k,v,c=struct.unpack_from('<III',d,8)
    for i in range(c):
        ko,f,l,m,o=struct.unpack_from('<HHIII',d,20+16*i); name=d[k+ko:d.index(b'\0',k+ko)].decode()
        if name in('TITLE','SAVEDATA_TITLE','SAVEDATA_DETAIL'): print(n[-8:],name,repr(d[v+o:v+o+l].split(b'\0')[0].decode('utf8','replace')))
