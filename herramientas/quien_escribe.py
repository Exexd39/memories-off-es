"""quien_escribe.py DIR [tamaño] [w|r] botones... : para cuando el juego toca esa dirección y dice dónde"""
import sys,json,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); import pp
a=int(sys.argv[1],16); n=int(sys.argv[2]); rw=sys.argv[3]
pp.call('memory.breakpoint.add',address=a,size=n,enabled=True,log=False,read='r' in rw,write='w' in rw)
try:
    for b in sys.argv[4:]:
        if b.startswith('s:'): time.sleep(float(b[2:]))
        else: pp.press(b); time.sleep(.2)
    vistos=set(); t=time.time()
    while time.time()-t<6 and len(vistos)<12:
        r=pp.call('cpu.status')
        if r.get('stepping'):
            q=pp.call('cpu.getAllRegs')['categories'][0]; R=dict(zip(q['registerNames'],q['uintValues']))
            k=(R['pc'],R['ra'])
            if k not in vistos: print({x:hex(R[x]) for x in('pc','ra','a0','a1','a2','a3','v0','v1','s0','s1','s2','s3','s4','sp')}); vistos.add(k)
            pp.ws.send(json.dumps(dict(event='cpu.resume')))
        time.sleep(.03)
finally:
    pp.call('memory.breakpoint.remove',address=a,size=n); pp.ws.send(json.dumps(dict(event='cpu.resume')))
