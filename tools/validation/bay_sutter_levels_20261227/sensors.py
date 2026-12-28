"""Recover only existing sensor data from the known period of the local storm."""
from pathlib import Path
import hashlib
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "bay_marsh_20261227/november.json"


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(db):
    reference = json.loads(REFERENCE.read_bytes())
    assert sha(db)==reference["observation_store_sha256"]
    lo,hi=reference["origin"],reference["end"]
    groups=[]
    with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        for site in ("SUT","SSS","SDC","FPT"):
            header = conn.execute("SELECT id,parameter,unit FROM series WHERE source='cdec' AND site=? ORDER BY id",(site,)).fetchall()
            for key,kind,unit in header:
                records = conn.execute("SELECT t,value,fetched_at,qualifier FROM obs WHERE series_id=? AND t>? AND t<=? AND value IS NOT NULL ORDER BY t",(key,lo,hi)).fetchall()
                raw = records if any(word in kind for word in ("discharge","flow","velocity","level","height","stage","elevation")) else []
                print(site,kind,unit,len(records),len(raw))
                groups.append(dict(site=site,kind=kind,unit=unit,n=len(records),raw=raw))
    assert sha(db)==reference["observation_store_sha256"]
    file=Path("forklevels.json")
    assert not file.exists()
    file.write_text(json.dumps(dict(source=sha(REFERENCE),database=reference["observation_store_sha256"],
                           reader=sha(Path(__file__)),start=lo,end=hi,records=groups),allow_nan=False)+"\n")
    print(sha(file))


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
