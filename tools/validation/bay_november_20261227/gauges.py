"""Match the observed matrix exactly and retain only gauge means and issue holds."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

import numpy as np

from fdmr_runner import assimilation, delta

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "assimilation"))
from forecast_origin import Readings, array_digest

PRIOR = HERE.parent / "bay_marsh_20261227/november.json"
DAY = 86400


def series(db, station, lo, hi):
    rows = db.execute(
        """SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON s.id=o.series_id
           WHERE s.source=? AND s.site=? AND s.parameter=?
           AND o.t>=? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t""",
        (station["source"],station["site"],station["parameter"],lo,hi)).fetchall()
    return rows


def extract(base):
    control = json.loads(PRIOR.read_bytes())
    start = control["origin"]
    end = control["end"]
    dbpath = base/"gauges.sqlite"
    assert hashlib.file_digest(dbpath.open("rb"),"sha256").hexdigest()==control["observation_store_sha256"]
    cfg = assimilation.settings(delta.load(base/"region"))
    entries = cfg["stations"]+cfg["held_out"]
    by_name = {e.get("name") or e["site"]:e for e in entries}
    names = control["given"]+control["held_out"]
    assert len(by_name)==len(entries)
    entries = [by_name[n] for n in names]
    assert all(e["parameter"]=="specific_conductance" for e in entries)
    grid = SimpleNamespace(t0=end-21*DAY,dt=300)
    last = 21*DAY//grid.dt
    db = sqlite3.connect(dbpath.as_uri()+"?mode=ro&immutable=1",uri=True)
    data = assimilation.observed(Readings(db),entries,grid,last)
    digest = array_digest(data)
    assert digest==control["effective_inputs_sha256"]["verification_observations"]
    observations = {}
    for i,(name,station) in enumerate(zip(names,entries)):
        rows = series(db, station, start-21600, start)
        assert not rows or rows[-1][0]<=start
        observations[name] = {
            "source":station["source"],"station":station["site"],
            "hold":rows[-1] if rows else None,
        }
    t = grid.t0 + grid.dt*np.arange(last+1)
    for r in control["rows"]:
        a = start + r["lead_day"]*DAY
        ii = (t>a)&(t<=a+DAY)&(t%900==0)
        y = data[ii,names.index(r["gauge"])]
        y = y[np.isfinite(y)]
        assert len(y)==r["samples"] and len(y)>=48
        assert abs(float(y.mean())-r["measured"])<1e-8
    mallard = series(db,{"source":"usgs","site":"381142122015801","parameter":"discharge"},
                     start-21600,end)
    assert all(z[2]=="m3/s" for z in mallard)
    db.close()
    result = {"verification_sha256":digest,"origin":start,"n_verified":len(control["rows"]),
              "control_sha256":hashlib.sha256(PRIOR.read_bytes()).hexdigest(),
              "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "stations":observations,"mallard_q":mallard}
    print("Rows verified",len(control["rows"]), "Mallard",len(mallard))
    Path("gauges.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
