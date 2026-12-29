"""Read limited public Zenodo workbooks as untrusted numeric data in isolated scratch."""
from datetime import datetime,timezone
from hashlib import md5
from io import BytesIO
import json
from pathlib import Path
import re
import zipfile

import openpyxl
import requests

from dutch_catalogue import AGENT
from marsh import MC,save,sha

ROOT=MC/"canopy"
CODES=dict(andong=19063367,square=3871773,woody=15676704)


def request(path,url,limit):
    if path.exists():return
    assert url.startswith("https://zenodo.org/")
    with requests.get(url,headers=AGENT,timeout=30,stream=True) as r:
        r.raise_for_status()
        assert int(r.headers.get("content-length",0))<=limit
        data=BytesIO()
        for line in r.iter_content(16384):
            assert data.tell()+len(line)<=limit
            data.write(line)
    with path.open("xb") as buf:buf.write(data.getvalue())


def profile(path):
    # Private inventory only. Exclude any supplied formulas, hyperlinks or macros.
    data=path.read_bytes()
    with zipfile.ZipFile(BytesIO(data)) as z:
        assert len(z.namelist())<1500 and sum(v.file_size for v in z.infolist())<50_000_000
    book=openpyxl.load_workbook(BytesIO(data),data_only=True,read_only=True,keep_links=False)
    assert len(book.worksheets)<=100
    return [[q.title,q.max_row,q.max_column] for q in book.worksheets]


def stage(key,code):
    root=ROOT/key
    root.mkdir(exist_ok=True,parents=True)
    record=root/"metadata.json"
    url="https://zenodo.org/api/records/"+str(code)
    request(record,url,2_000_000)
    d=json.loads(record.read_bytes())
    assert d["id"]==code and d["metadata"]["access_right"]=="open"
    files=d["files"]
    note=dict(doi=d["doi"],url=url,sha256=sha(record),
              license=d["metadata"].get("license"),date=d["metadata"]["publication_date"],
              title=d["metadata"]["title"],archive=[])
    assert any(s in note["title"].lower() for s in ("vegetation","cylinders"))
    for i,f in enumerate(files):
        name=f["key"]
        entry=dict(name=name,bytes=f["size"],expected=f["checksum"])
        note["archive"].append(entry)
        if not name.lower().endswith(".xlsx") or f["size"]>10_000_000:
            entry["skipped"]="outside registered format or size"
            continue
        path=root/("workbook_"+str(i)+".bin")
        source=f["links"]["self"]
        assert entry["expected"].startswith("md5:")
        try:
            request(path,source,10_000_000)
            assert path.stat().st_size==f["size"]
            assert "md5:"+md5(path.read_bytes(),usedforsecurity=False).hexdigest()==entry["expected"]
            entry.update(url=source,sha256=sha(path),local=path.name,sheets=profile(path))
        except (ValueError,KeyError,AssertionError,zipfile.BadZipFile,requests.RequestException) as err:
            entry.update(error=type(err).__name__,message=str(err)[:128])
    return note


def collect():
    out={}
    for key,code in CODES.items():
        try:
            out[key]=stage(key,code)
        except (ValueError,KeyError,AssertionError,requests.RequestException) as err:
            out[key]=dict(error=type(err).__name__,message=str(err)[:128])
        print(key,out[key].get("error",len(out[key]["archive"]) if "archive" in out[key] else None),flush=True)
    save("vegetation-receipts.json",dict(at_utc=datetime.now(timezone.utc).isoformat(),data=out))


if __name__=="__main__":collect()
