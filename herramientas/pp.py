"""control de PPSSPP por websocket: pp.py cmd...   s:N espera, shot:archivo, boton[xN], hold:boton:seg"""
import sys,json,base64,time,websocket
ws=websocket.create_connection('ws://127.0.0.1:47321/debugger',subprotocols=['debugger.ppsspp.org'],timeout=20)
def call(ev,**k):
    t=str(time.time()); ws.send(json.dumps(dict(event=ev,ticket=t,**k)))
    while True:
        r=json.loads(ws.recv())
        if r.get('ticket')==t or r.get('event')=='error': return r
def press(b,d=4): return call('input.buttons.press',button=b,duration=d)
def shot(f):
    ws.send(json.dumps(dict(event='cpu.stepping')))
    for _ in range(60):
        if call('cpu.status').get('stepping'): break
        time.sleep(.03)
    r=call('gpu.buffer.screenshot',type='uri')
    ws.send(json.dumps(dict(event='cpu.resume')))
    if 'uri' not in r: print(r); return
    open(f,'wb').write(base64.b64decode(r['uri'].split(',',1)[1]))
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a.startswith('s:'): time.sleep(float(a[2:]))
        elif a.startswith('shot:'): shot(a[5:])
        elif a.startswith('hold:'):
            _,b,s=a.split(':'); B=b.split('+'); call('input.buttons.send',buttons={q:True for q in B}); time.sleep(float(s)); call('input.buttons.send',buttons={q:False for q in B})
        elif a.startswith('ev:'): print(str(call(a[3:]))[:600])
        else:
            b,_,n=a.partition('x') if a.rpartition('x')[2].isdigit() and a!='x' else (a,'','1')
            for _ in range(int(n)): press(b); time.sleep(.3)
