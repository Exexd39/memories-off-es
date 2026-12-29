import base64,sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from pp import call
def mem(a,n):
    r=b''
    while n:
        k=min(n,1<<20); r+=base64.b64decode(call('memory.read',address=a,size=k)['base64']); a+=k; n-=k
    return r
