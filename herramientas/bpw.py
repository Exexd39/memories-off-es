"""bp.py DIR TAM : para cuando algo lee esa memoria y dice desde dónde"""
import sys,json,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); import pp
from pp import call,ws
a,n=int(sys.argv[1],16),int(sys.argv[2])
print(call('memory.breakpoint.add',address=a,size=n,enabled=True,log=False,read=False,write=True))
for b in sys.argv[3:]: 
    ws.send(json.dumps(dict(event='input.buttons.press',button=b,duration=3))); time.sleep(.25)
t=time.time(); hits=[]
while time.time()-t<float(__import__('os').environ.get('BPT','4')):
    s=call('cpu.status')
    if s.get('stepping'):
        r=call('cpu.getAllRegs'); g={k:v for k,v in zip(r['categories'][0]['registerNames'],r['categories'][0]['uintValues'])}
        print('pc',hex(g.get('pc',s['pc'])),'ra',hex(g['ra']),{k:hex(g[k]) for k in('a0','a1','a2','v0','v1','s0','s1','s2','s3','s4')}); hits.append(1)
        if len(hits)>=4: break
        ws.send(json.dumps(dict(event='cpu.resume'))); time.sleep(.05)
    time.sleep(.02)
call('memory.breakpoint.remove',address=a,size=n)
if call('cpu.status').get('stepping'): ws.send(json.dumps(dict(event='cpu.resume')))
