"""Project fixed points against the historical network without a fitted offset."""
from pathlib import Path
import hashlib
import json
import math
import sys
import tomllib
import zipfile

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/"bay_port_20261227"))
import position
REG=position.REG/"overlays.toml"
SITES=("381142122015801","FFFC1","RYEC1")


def sha(p):
    with p.open("rb")as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def points():
    sites=tomllib.loads(REG.read_text("utf-8"))["stations"]
    return {s["site"]:[s["lon"],s["lat"]]for s in sites if s["site"]in SITES}


def subset(path):
    h=sha(path)
    assert h==json.loads(position.ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    with zipfile.ZipFile(path) as z:
        geo=json.loads(z.read("geometry.json"))
    nodes={r["id"]:[r["lon"],r["lat"]]for r in geo["nodes"]}
    shapes={}
    for c,line in zip(geo["elements"],geo["lines"],strict=True):
        if len(line)>=2 and any(v!=line[0]for v in line):
            assert str(c["id"]) not in shapes
            shapes[str(c["id"])]=dict(line=line,u=c["up"],v=c["down"],length=c["end_m"],
                     start=nodes[c["up"]],end=nodes[c["down"]],width=c.get("width_m"))
    hits={s:sorted(shapes,key=lambda k:position.project(shapes[k]["line"],*xy)["cross_m"])[:3]
          for s,xy in points().items()}
    keep=set(sum(hits.values(),[]))|set(str(i)for i in range(488,492))
    return dict(source=h,top=hits,total=len(shapes),geometry={k:shapes[k]for k in sorted(keep)})


def distance(a,b):
    return position.project([a,b],*a)["line_m"] if a!=b else 0.


def evaluate():
    src=HERE/"subset.json"
    d=json.loads(src.read_bytes())
    assert d["source"]==json.loads(position.ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    results={}
    for s,p in points().items():
        rows={}
        for key,r in d["geometry"].items():
            line=r["line"]
            forward=distance(line[0],r["start"])+distance(line[-1],r["end"])
            reverse=distance(line[-1],r["start"])+distance(line[0],r["end"])
            metrics=position.project(line,*p)
            fraction=metrics["fraction"]if forward<reverse else 1-metrics["fraction"]
            rows[key]=dict(**metrics,up=r["u"],down=r["v"],forward=forward,reverse=reverse,
                   directed=forward<reverse,width=r["width"],toward_up=fraction*r["length"],
                   toward_down=(1-fraction)*r["length"],
                   inside=bool(r["width"] and metrics["cross_m"]<=r["width"]/2))
        assert sorted(rows,key=lambda c:rows[c]["cross_m"])[:3]==d["top"][s]
        results[s]=dict(top=d["top"][s],channels=rows,separation={t:distance(p,q)for t,q in points().items() if s!=t})
    return dict(places=results,source={f.name:sha(f)for f in (src,Path(__file__),Path(position.__file__),REG,position.ARCHIVE)})


if __name__=="__main__":
    p=Path("subset.json")
    assert not p.exists()
    p.write_bytes((json.dumps(subset(Path(sys.argv[1])),indent=2)+"\n").encode())
