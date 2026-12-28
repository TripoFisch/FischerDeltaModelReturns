"""Measure held San Joaquin and Sacramento stations without changing the four solutions."""
from pathlib import Path
from unittest.mock import patch
import json
import sqlite3
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"assimilation"))
import forecast_origin as driver
from fdmr_plugins.transport.assimilate import Assimilation

LOCATIONS={"Antioch":"ANH","Jersey Point":"JER","Emmaton":"EMM","Collinsville":"CSE","Port Chicago":"PCT"}


def run(base, case):
    sparse = case == "nov19"
    archive = (HERE.parent/"bay_marsh_20261227/november.json" if sparse
               else HERE.parent/"bay_seasons_20261227"/(case+".json"))
    history = json.loads(archive.read_bytes())
    original = history if sparse else history["control"]
    start, end = history["origin"], history["end"]
    folder = "20261119T1200Z-asof" if sparse else "run"
    args = {} if sparse else dict(origin=start, end=end, warmup_days=7,
                                  conditional_observed_boundaries=True)
    old = driver.paired
    solver = driver.qual_driver.run
    tables, info = {}, {}

    def paired(water, src, grid, first, last, initial, origin, settings, given, held, obs, verification):
        assert grid.dt == 300 and start == origin
        points = given + held
        targets={site:next(j for j,p in enumerate(points) if p[0].endswith(name) and j>=len(given))
                 for name,site in LOCATIONS.items()}
        assert all(j>=len(given) for j in targets.values())
        info["channels"]=len(grid.channel_ids)
        info["stations"] = {}
        extra=[]
        for site,j in targets.items():
            name,c,x,*op=points[j]
            length=float(grid.net.length[c])
            info["stations"][site]=dict(name=name,channel=int(grid.channel_ids[c]),x=float(x),
                      length=length,operator=op,up=int(grid.node_ids[grid.net.up[c]]),
                      down=int(grid.node_ids[grid.net.down[c]]))
            extra.extend((site+"-"+str(k),c,length*k/4.) for k in range(5))

        def sample(w,sources,g,f,l,stations,*a,**kw):
            analysis=kw.get("assimilate") is not None
            selected=stations+extra if analysis else stations
            rb,y,state,budget=solver(w,sources,g,f,l,selected,*a,**kw)
            t=grid.t0+rb*grid.dt
            keep=t>origin
            if analysis:
                assert np.array_equal(t[keep],tables["t"])
            else:
                tables["t"]=t[keep]
            for idx,(site,j) in enumerate(targets.items()):
                if analysis:
                    tables[site]=np.column_stack((verification[rb[keep],j],
                        tables.pop("free_"+site),y[keep,j],y[keep,len(stations)+5*idx:len(stations)+5*idx+5]))
                else:
                    tables["free_"+site]=y[keep,j]
            return rb,y[:,:len(stations)].copy(),state,budget

        inputs=water,src,grid,first,last,initial,origin,settings,given,held,obs,verification
        with patch.object(driver.qual_driver,"run",sample):
            ref=old(*inputs)
        assert ref["prediction_sha256"]==original["prediction_sha256"]
        # Preserve endpoint sign and both incoming and outgoing intervals, five-minute clocks.
        with driver.qual_driver._records(water,grid) as read:
            q,vol,*_=read(first,last+1)
            tables["water_time"]=grid.t0+np.arange(first,last+1)*grid.dt
            for site,j in targets.items():
                c=points[j][1]
                tables[site+"_water"]=np.column_stack([q[:,c],vol[:,c]])
        return ref

    with patch.object(driver, "paired", paired):
        result = driver.run(base/"region", base/folder, base/"gauges.sqlite", "own", 21,
                            dsstool=base/"runtime/dsstool", **args)

    for k in ("own_water_sha256", "origin", "end", "region_sha256", "observation_store_sha256",
              "effective_inputs_sha256", "held_out"):
        assert result[k] == history[k], k
    for k in ("prediction_sha256","free_mass_check","analysis_mass_check"):
        assert original[k]==result[k],k
    assert all(abs(result[k+"_mass_check"]["unaccounted_over_mass"])<1e-6 for k in ("free","analysis"))
    assert result["pairing"]["analysis_observation_cutoff"]==start
    assert np.array_equal(tables["t"],np.arange(start+900,end+1,900))
    with sqlite3.connect((base/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for site in [*LOCATIONS.values(),"SJJ"]:
            rows=db.execute("SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON s.id=o.series_id "
                            "WHERE s.source='cdec' AND s.site=? AND s.parameter='specific_conductance' "
                            "AND o.t>? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",
                            (site,start-7*86400,end)).fetchall()
            assert all(r[2]=="uS/cm" for r in rows)
            tables[site+"_raw"]=np.asarray([r[:2] for r in rows],dtype=float).reshape(-1,2)
    stem="transect-"+case
    np.savez_compressed(stem+".npz",**tables)
    info["sha256"]={p.name:driver.file_digest(p) for p in
                    [Path(__file__),archive,Path(driver.__file__),Path(stem+".npz"),
                     Path(sys.modules[Assimilation.__module__].__file__)]}
    for k in ("control","water"):
        info[k]=result["prediction_sha256" if k=="control" else "own_water_sha256"]
    info["case"]=case
    info["origin"],info["end"]=start,end
    Path(stem+".json").write_text(json.dumps(info,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
