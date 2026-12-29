"""Small public 4TU supplements only. No unpacking to disk or execution."""
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

import pypdf
import requests
from dutch_catalogue import AGENT
from marsh import MC,HERE,sha,save

WORK=MC/"sill"
SOURCE=HERE/"dutch-catalogue.json"
ITEMS=json.loads(SOURCE.read_bytes())["data"]["waal"]
SELECT=["RF0_index.pdf","RF1_scripts.tar.gz","RF2_scripts.tar.gz","RF3_scripts.tar.gz","RF5_data.tar.gz"]


def item(name):
    info=next(f for f in ITEMS["files"] if f["name"]==name)
    path=WORK/name
    assert "/" not in name and name.startswith("RF")
    assert info["size"]<25_000_000 and info["download_url"].startswith("https://data.4tu.nl/file/")
    if not path.exists():
        with requests.get(info["download_url"],headers=AGENT,timeout=40,stream=True) as stream:
            stream.raise_for_status()
            content=io.BytesIO()
            for chunk in stream.iter_content(32768):
                content.write(chunk)
                assert content.tell()<=info["size"]
            assert content.tell()==info["size"]
            with path.open("xb") as f:f.write(content.getvalue())
    assert path.stat().st_size==info["size"]
    assert hashlib.md5(path.read_bytes(),usedforsecurity=False).hexdigest()==info["computed_md5"]
    log=dict(name=name,bytes=path.stat().st_size,sha256=sha(path),archive=[])
    print(name,path.stat().st_size,log["sha256"])
    if name.endswith(".pdf"):
        pdf=pypdf.PdfReader(path)
        (WORK/"index.txt").write_text("\n".join(p.extract_text() for p in pdf.pages))
        log["pages"]=len(pdf.pages)
    else:
        with tarfile.open(path,mode="r:gz") as f:
            for i,m in enumerate(f):
                assert i<5000 and m.size<200_000_000
                if m.isfile():log["archive"].append(dict(name=m.name,bytes=m.size))
        print(len(log["archive"]),str(log["archive"][:3])[:205])
    return log


def piece(prefix,number):
    name=SELECT[prefix]
    info=item(name)
    entry=info["archive"][number]
    assert entry["bytes"]<8_000_000
    with tarfile.open(WORK/name,mode="r:gz") as t:
        return t.extractfile(entry["name"]).read()


if __name__=="__main__":
    WORK.mkdir(exist_ok=True)
    if len(sys.argv)>1:
        assert sys.argv[1]=="figures"
        save("sill-figures.json",item("RF4_figures.tar.gz"))
    else:
        out=dict(doi=ITEMS["doi"],catalogue=sha(SOURCE),date=dt.datetime.now(dt.timezone.utc).date().isoformat(),
                 data=[item(name) for name in SELECT])
        save("sill-receipts.json",out)
