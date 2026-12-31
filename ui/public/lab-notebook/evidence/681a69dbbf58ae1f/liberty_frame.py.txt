"""Read a single historic orthophoto over the Liberty Island channel network."""
import hashlib
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from aerial import SERVICES

# NAD83 UTM 10. Covers Liberty Island, the stairsteps and the Toe Drain.
FRAME = (613000,4232000,619500,4245000)
SIZE = (1300,2600)


def link():
    params = dict(bbox=",".join(map(str,FRAME)),bboxSR=26910,imageSR=26910,
                  size=",".join(map(str,SIZE)),format="jpg",f="image")
    return SERVICES["wildlife"]+"/exportImage?"+urlencode(params)


def fetch(folder):
    folder.mkdir(mode=0o700,exist_ok=True)
    path = folder/"liberty.jpg"
    if not path.exists():
        request = Request(link(),headers={"User-Agent":"Sturgeon watershed research"})
        with urlopen(request,timeout=40) as stream:
            frame = stream.read(8000000)
        assert len(frame)<8000000 and frame.startswith(b"\xff\xd8")
        with path.open("xb") as f:
            f.write(frame)
    print(hashlib.sha256(path.read_bytes()).hexdigest(),path.stat().st_size)


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
