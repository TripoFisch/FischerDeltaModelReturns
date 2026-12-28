"""Extract the registered twelve thermometer histories and confirm earlier samples."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json
import sqlite3
import sys
import tomllib

import numpy as np

HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"bay_thermometers_20261227"
REGION=HERE.parents[2]/"regions/sf-bay-delta"
CFG=REGION/"dsm2.toml"
FISH=REGION/"fishing.toml"
STORM=HERE.parent/"bay_marsh_20261227/november.json"
D=86400
H=3600
OLDER=("sep03","oct03","nov02")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def cases():
    issues={f"m{m:02}":int(datetime(2026,m,15,8,tzinfo=timezone.utc).timestamp()) for m in range(5,9)}
    for name in OLDER:
        issues[name]=json.loads((PREVIOUS/f"water-{name}.json").read_bytes())["origin"]
    issues["nov19"]=1795089600
    return {k:(t,min(1796284800,t+14*D)) for k,t in issues.items()}


def config():
    cfg=tomllib.loads(CFG.read_text("utf8"))
    groups={"rivers":cfg["temperature"]["water"],"interior":[dict(f,hold="mean_25h") for f in cfg["temp_checks"]]}
    assert all(len(feeds)==6 for feeds in groups.values())
    assert len({f["site"] for feeds in groups.values() for f in feeds})==12
    return groups


def confirm(data):
    checks={}
    for name in OLDER:
        out=PREVIOUS/f"water-{name}.npz"
        record=json.loads(out.with_suffix(".json").read_bytes())
        assert sha(out)==record["sha256"][out.name]
        assert sha(CFG)==record["sha256"][CFG.name]
        with np.load(out,allow_pickle=False) as old:
            for k,a in data.items():
                np.testing.assert_array_equal(a[(a[:,0]>record["start"])&(a[:,0]<=record["end"])],old[k])
        checks[name]=sum(record["counts"].values())
    return checks


def collect(path):
    expected=json.loads(STORM.read_bytes())["observation_store_sha256"]
    assert sha(path)==expected
    windows=cases()
    lo=min(t for t,_ in windows.values())-365*D
    hi=max(stop for _,stop in windows.values())
    data={}
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for feeds in config().values():
            for f in feeds:
                site=f["site"]
                assert f["source"]=="cdec" and f["parameter"]=="water_temperature"
                rows=db.execute("SELECT o.t,o.value,s.unit,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
                       "WHERE s.source='cdec' AND s.site=? AND s.parameter='water_temperature' AND o.t>? "
                       "AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",(site,lo,hi)).fetchall()
                assert all(u=="degC" for t,x,u,r in rows)
                a=np.array([(t,x,r or 0) for t,x,u,r in rows],float).reshape(-1,3)
                assert np.isfinite(a).all() and np.all(np.diff(a[:,0])>0)
                data[site]=a
    assert sha(path)==expected
    checks=confirm(data)
    p=Path("annualheat.npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,**data)
    counts={k:[len(v),int(v[0,0]) if len(v) else None] for k,v in data.items()}
    receipt=dict(windows=windows,database=expected,counts=counts,agreed=checks,
                 inputs={f.name:sha(f) for f in (CFG,FISH,STORM,p,Path(__file__))})
    p.with_suffix(".json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(counts,checks)


if __name__=="__main__":
    collect(Path(sys.argv[1]).resolve())
