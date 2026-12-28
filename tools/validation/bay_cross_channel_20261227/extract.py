"""Read the frozen gauge and the archived cross-channel setting. Never edit DSS."""
from pathlib import Path
import hashlib
import json
import sqlite3
import sys
import numpy as np
from fdmr_plugins.dsm2 import operate
from fdmr_runner import delta
HERE=Path(__file__).resolve().parent


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def collect(base):
    old=HERE.parent/"bay_martinez_head_20261227/estuary.json"
    source=json.loads(old.read_bytes())
    db=base/"gauges.sqlite"
    folder=base/"20261119T1200Z-asof"
    tf=folder/"hist_fc_mss.h5"
    if not tf.exists():
        from fdmr_plugins.dsm2 import output
        tf=output.tidefile(folder)
    for p in (db,tf):
        assert source["inputs"][p.name]==sha(p)
    t,m=source["start"],source["end"]
    rule,=[r for r in delta.load(base/"region")["live_gate"] if r["site"]=="DLC"]
    assert rule["open_above"]==30 and rule["max_gap_h"]==8
    table=operate.tables(tf)
    matching=[row for row in table.series if "/RSAC128/POS/" in row[3].upper()]
    devices=[(g.name,g.obj,g.node)for g in table.gates if g.obj=="365" or "dcc" in g.name.lower()]
    print("gate",devices,"series",[(r[0],r[1],Path(r[2]).name,r[3]) for r in matching])
    row,=matching
    assert any(g[1]=="365" for g in devices)
    file=Path(row[2]).resolve()
    if not file.is_relative_to(base) or not file.exists():
        file,=[p for p in folder.rglob(Path(row[2]).name) if p.resolve().is_relative_to(base)]
    archive=json.loads((base/"materialization.json").read_bytes())["files"]
    assert file.resolve().is_relative_to(base)
    subpath=file.resolve().relative_to(base).as_posix()
    assert sha(file)==archive[subpath]["sha256"],subpath
    stamps=np.arange(t-7*86400,m+1,300,dtype=np.int64)
    settings=operate.series_on_steps((row[0],row[1],str(file),row[3]),stamps,str(base/"runtime/dsstool"))
    assert np.isfinite(settings).all()
    x={"setting":np.column_stack((stamps,settings))}
    meta={}
    with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        for param,unit in (("discharge","m3/s"),("gage_height","m")):
            a=conn.execute("SELECT t,value,unit,qualifier,fetched_at FROM obs JOIN series ON series_id=series.id "
                "WHERE source='cdec' AND site='DLC' AND parameter=? AND t>=? AND t<=? AND value IS NOT NULL ORDER BY t",
                (param,1775026800,m)).fetchall()
            assert all(u==unit for _,_,u,_,_ in a)
            arr=np.array([[t0,v,stamp or 0]for t0,v,_,f,stamp in a if f is None or not str(f).strip()],float)
            assert np.isfinite(arr).all() and np.all(np.diff(arr[:,0])>0)
            with np.load(old.with_suffix(".npz"),allow_pickle=False) as archive:
                np.testing.assert_array_equal(arr[arr[:,0]>=t-21600],archive["DLC_"+param])
            meta[param]=dict(n=len(a),kept=len(arr),unit=unit,flags=sorted({str(r[3])for r in a}))
            x[param]=arr
    print(meta)
    fileout=Path("gatehistory.npz")
    assert not fileout.exists() and not fileout.with_suffix(".json").exists()
    np.savez_compressed(fileout,**x)
    out=dict(origin=t,end=m,rule=rule,devices=devices,series=[row[0],row[1],file.name,row[3]],metadata=meta,
        hashes={p.name:sha(p) for p in (Path(__file__),fileout,old,db,tf,file,Path(operate.__file__))})
    fileout.with_suffix(".json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    collect(Path(sys.argv[1]).resolve())
