"""Request the registered UWA control through the earlier range reader."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from wake_source import Archive,URL

NAME = "Run21_G0_dt1.0_de0.10_ne5_velocity.nc"
FILE = Path("raw")/NAME


def main():
    proof = Path("run21-source.json")
    FILE.parent.mkdir(exist_ok=True)
    if not FILE.exists():
        remote = Archive()
        with ZipFile(remote) as z:
            items = [i for i in z.infolist() if i.filename.split("/")[-1]==NAME]
            assert len(items)==1
            entry = items[0]
            assert 0<entry.file_size<300000000
            temp = FILE.with_suffix(".partial")
            h = hashlib.sha256()
            with z.open(entry) as f,temp.open("wb") as fp:
                while buf:=f.read(8*1024*1024):
                    h.update(buf)
                    fp.write(buf)
            assert temp.stat().st_size==entry.file_size
            doc = dict(url=URL,etag=remote.etag,total=remote.size,path=entry.filename,
                       size=entry.file_size,crc=entry.CRC,sha256=h.hexdigest())
            if proof.exists():
                assert json.loads(proof.read_text())==doc
            else:
                proof.write_text(json.dumps(doc,indent=2)+"\n")
            temp.rename(FILE)
    with FILE.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==json.loads(proof.read_text())["sha256"]


if __name__=="__main__":
    main()
