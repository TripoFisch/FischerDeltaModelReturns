"""Local historical weather coverage in the frozen November archive."""
from pathlib import Path
import hashlib
import json
import sqlite3
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
LO,HI=1775026800,1796284800
SITES=("SFXC1","KSUU","USW00023202","MTR/116,114")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def collect(path):
    ref=HERE.parent/"bay_clock_20261227/history-source.json"
    expected=json.loads(ref.read_bytes())["november"]["sha256"]
    assert sha(path)==expected
    fields={}
    kept={}
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        tables={k:[r[0] for r in db.execute("SELECT name FROM pragma_table_info(?)",(k,))]
                for k, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        query="""SELECT s.source,s.parameter,s.unit,o.t,o.value,o.qualifier,o.fetched_at
                 FROM obs o JOIN series s ON o.series_id=s.id
                 WHERE s.site=? AND o.t BETWEEN ? AND ? AND o.value IS NOT NULL ORDER BY o.t"""
        for site in SITES:
            for src,param,unit,t,y,flag,receipt in db.execute(query,(site,LO,HI)):
                key=src+"_"+site+"_"+param
                row=fields.setdefault(key,dict(source=src,site=site,parameter=param,
                    unit=unit,flags={},n=0,first=t,last=t,before_target=0))
                assert row["unit"]==unit
                row["last"]=t
                row["n"]+=1
                row["flags"][str(flag)]=row["flags"].get(str(flag),0)+1
                row["before_target"]+=int(bool(receipt and 0<receipt<t))
                if param!="air_temperature" or (flag is not None and str(flag).strip()):
                    continue
                assert unit=="degC"
                kept.setdefault(key,[]).append((t,0. if site==SITES[-1] else y,receipt or 0))
    assert sha(path)==expected
    arrays={k:np.array(v,float)for k,v in kept.items()}
    for k,a in arrays.items():
        assert np.isfinite(a).all() and (np.diff(a[:,0])>0).all()
        fields[k]["archived"]=len(a)
    p=Path("thermallag.npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,**arrays)
    p.with_suffix(".json").write_text(json.dumps(dict(fields=fields,tables=tables,
        source={f.name:sha(f)for f in (ref,p,Path(__file__))},database=expected,
        note="The forecast column carries zeros only. Only the measurement and receipt clock are retained for it."),
        indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    collect(Path(sys.argv[1]).resolve())
