import zipfile,io,urllib.request,sys
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;s.n=int(urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),timeout=30).headers["Content-Length"])
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=[0,s.p,s.n][w]+o;return s.p
    def readinto(s,b):
        if s.p>=s.n:return 0
        e=min(s.n,s.p+len(b))-1
        d=urllib.request.urlopen(urllib.request.Request(s.u,headers={"Range":f"bytes={s.p}-{e}"}),timeout=60).read()
        b[:len(d)]=d;s.p+=len(d);return len(d)
z=zipfile.ZipFile(io.BufferedReader(R(sys.argv[1]),1<<20))
for i in z.infolist():print(i.filename,i.file_size,i.compress_size,i.header_offset,i.compress_type)
