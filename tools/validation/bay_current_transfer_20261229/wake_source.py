"""Read just the central directory and the declared Run24 member from UWA."""
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request,urlopen
from zipfile import ZipFile

URL = "https://publiclargefiles.it.uwa.edu.au/public/CENTRAL-RPDS_REPOSITORY_LARGE_DATA_ACCESS-001/Laboratory3DVelocityFieldsOfShallowIslandWakesInOscillatoryFlow.zip"
MEMBER = "Run24_G0_dt2.0_de0.5_ne5_velocity.nc"
FILE = Path("raw")/MEMBER


class Archive(io.RawIOBase):
    """Server supports explicit start-end requests. Avoid a full archive fetch."""
    def __init__(self):
        self.pos = self.size = 0
        self.cache = b""
        self.base = 0
        self.etag = None
        self.block(0,0)

    def block(self,start,end):
        request = Request(URL,headers={"User-Agent":"FischerDeltaNotebook/physical-study",
                                      "Range":f"bytes={start}-{end}",
                                      "Accept-Encoding":"identity"})
        with urlopen(request,timeout=130) as r:
            assert r.status==206
            content,n = r.headers["Content-Range"].split("/")
            assert content==f"bytes {start}-{end}"
            assert self.size in (0,int(n))
            self.size = int(n)
            assert self.etag in (None,r.headers["ETag"])
            self.etag = r.headers["ETag"]
            data = r.read(end-start+2)
            assert len(data)==end-start+1
            return data

    def seekable(self):
        return True

    def seek(self,k,whence=0):
        self.pos = [0,self.pos,self.size][whence]+k
        assert 0<=self.pos<=self.size
        return self.pos

    def tell(self):
        return self.pos

    def read(self,n=-1):
        p = self.pos
        if n<0:
            n = self.size-p
        n = min(n,self.size-p)
        if not n:
            return b""
        assert n <= 24*1024*1024
        if not (self.base<=p and p+n<=self.base+len(self.cache)):
            self.base = p
            self.cache = self.block(p,min(self.size,p+max(131072,n))-1)
        self.pos += n
        return self.cache[p-self.base:p-self.base+n]


if __name__=="__main__":
    proof = Path("wake-source.json")
    if FILE.is_file():
        assert hashlib.sha256(FILE.read_bytes()).hexdigest()==json.loads(proof.read_text())["sha256"]
    else:
        remote = Archive()
        with ZipFile(remote) as z:
            items = [i for i in z.infolist() if i.filename.endswith("/"+MEMBER) or i.filename==MEMBER]
            print([i.filename for i in z.infolist() if "Run24" in i.filename][:12],flush=True)
            assert len(items)==1
            item = items[0]
            assert item.file_size<150000000
            print(item.filename,item.file_size,item.compress_size,flush=True)
            with z.open(item) as src:
                h = hashlib.sha256()
                temp = FILE.with_suffix(".partial")
                with temp.open("wb") as fp:
                    while buf:=src.read(8*1024*1024):
                        h.update(buf)
                        fp.write(buf)
            assert temp.stat().st_size==item.file_size
            doc = dict(url=URL,etag=remote.etag,total=remote.size,path=item.filename,
                       size=item.file_size,crc=item.CRC,sha256=h.hexdigest())
            if proof.exists():
                assert json.loads(proof.read_text())==doc
            else:
                proof.write_text(json.dumps(doc,indent=2)+"\n")
            temp.rename(FILE)
