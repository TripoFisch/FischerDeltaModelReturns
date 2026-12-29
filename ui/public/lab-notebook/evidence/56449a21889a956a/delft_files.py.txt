"""Public technical proceedings, with size checks and private inspection only."""
import json
import requests
from marsh import MC,sha,save
from dutch_catalogue import AGENT
BASE=MC/"curved"
PAPERS=dict(proceedings="https://backoffice.biblio.ugent.be/download/4238392/4238452",
            second="https://www.tuflow.com/media/5020/2020-application-of-higher-order-bathymetry-representation-in-fixed-grid-shallow-water-solvers-gao-et-al-iahr-apd-japan.pdf")
ALTERNATE=dict(proceedings="https://www.vliz.be/imisdocs/publications/ocrd/255326.pdf")
LIMIT=50_000_000


def fetch(name,url):
    path=BASE/(name+".pdf")
    receipt=BASE/(name+".json")
    if path.exists():
        out=json.loads(receipt.read_bytes())
        assert out["sha256"]==sha(path)
        return out
    try:
        with requests.get(url,timeout=45,stream=True,headers=AGENT) as r:
            r.raise_for_status()
            assert int(r.headers.get("content-length",0))<=LIMIT
            work=path.with_suffix(".part")
            with work.open("wb") as f:
                for buf in r.iter_content(16384):
                    assert f.tell()+len(buf)<=LIMIT
                    if f.tell()==0:assert b"%PDF" in buf[:63]
                    f.write(buf)
        out=dict(url=url,bytes=work.stat().st_size,sha256=sha(work))
        receipt.write_text(json.dumps(out))
        work.rename(path)
        return out
    except (requests.RequestException,AssertionError,ValueError) as e:
        return dict(url=url,problem=type(e).__name__,message=str(e)[:120])


if __name__=="__main__":
    BASE.mkdir(exist_ok=True)
    archive={}
    for k,url in PAPERS.items():
        row=fetch(k,url)
        if "problem" in row and k in ALTERNATE:
            alt=fetch(k,ALTERNATE[k])
            if "problem" not in alt:row=alt
            else:row["secondary"]=alt
        archive[k]=row
        print(k,row)
    save("delft-files.json",archive)
