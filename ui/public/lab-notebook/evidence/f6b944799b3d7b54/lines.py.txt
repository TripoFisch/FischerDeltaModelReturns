"""Isolate only the 16 preregistered channel lines from a frozen archive."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def extract(path):
    receipt=Path(__file__).resolve().parent.parent/"bay_marsh_20261227/extract.json"
    with path.open("rb") as f:
        sha=hashlib.file_digest(f,"sha256").hexdigest()
    assert sha==json.loads(receipt.read_bytes())["sha256"]["amber24/extract.zip"]
    with zipfile.ZipFile(path) as z:
        g=json.loads(z.read("geometry.json"))
    nodes={r["id"]:[r["lon"],r["lat"]] for r in g["nodes"]}
    sub={}
    for record,line in zip(g["elements"],g["lines"],strict=True):
        key=record["id"]
        if key in range(375,391):
            u,d=record["up"],record["down"]
            sub[str(key)]=dict(line=line,up=u,down=d,start=nodes[u],end=nodes[d],
                               width=record.get("width_m"),length=record["end_m"])
    return dict(channels=sub,archive=sha,extract=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


if __name__=="__main__":
    p=Path("lines.json")
    assert not p.exists()
    p.write_bytes((json.dumps(extract(Path(sys.argv[1])),indent=2)+"\n").encode())
