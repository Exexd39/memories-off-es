import sys,time,json; sys.path.insert(0,'herramientas'); from pp import call,ws
r=call('hle.thread.list'); print([(t['name'],t['status'],hex(t['pc'])) for t in r['threads']][2:8])
