"""Sample directed junctions and map coordinates on the original frozen trajectories."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"assimilation"))
import forecast_origin as driver
from fdmr_plugins.transport.assimilate import Assimilation

LOCATIONS={"FFFC1":489,"RYEC1":490,"381142122015801":489}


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
        assert len(grid.channel_ids)==553
        assert not any("mallard branch" in p[0].lower() for p in points)
        prior=HERE.parent/"bay_mallard_sensors_20261228"
        loc=prior/"marsh_map.json"
        geo=prior/"subset.json"
        placement=json.loads(loc.read_bytes())
        shapes=json.loads(geo.read_bytes())["geometry"]
        assert placement["source"]["subset.json"]==driver.file_digest(geo)
        info["sources"]={p.name:driver.file_digest(p) for p in (loc,geo)}
        extra=[]
        info["stations"]={}
        for site,num in LOCATIONS.items():
            c=grid.channel_ids.index(num)
            length=float(grid.net.length[c])
            up,down=int(grid.node_ids[grid.net.up[c]]),int(grid.node_ids[grid.net.down[c]])
            channel=str(num)
            row=placement["places"][site]
            ref=row["channels"][channel]
            assert row["top"][0]==channel and ref["directed"]
            assert [up,down]==[ref["up"],ref["down"]]
            assert abs(length-shapes[channel]["length"])<.01
            xs=[ref["fraction"]*length,*np.linspace(0.,length,5)]
            extra.extend([(site+"-"+str(i),c,float(x))for i,x in enumerate(xs)])
            info["stations"][site]=dict(channel=num,length=length,xs=xs,nominal=ref["inside"],
                                         up=up,down=down,cells=int(grid.net.n[c]))
        info["columns"]=[t[0]for t in extra]

        def sample(w,sources,g,f,l,stations,*a,**kw):
            analysis=kw.get("assimilate") is not None
            rb,y,state,budget=solver(w,sources,g,f,l,stations+extra,*a,**kw)
            t=grid.t0+rb*grid.dt
            keep=t>origin
            if analysis:
                assert np.array_equal(t[keep],tables["t"])
            else:
                tables["t"]=t[keep]
            mode="analysis" if analysis else "free"
            tables[mode]=y[keep,len(stations):].copy()
            return rb,y[:,:len(stations)].copy(),state,budget

        inputs=water,src,grid,first,last,initial,origin,settings,given,held,obs,verification
        with patch.object(driver.qual_driver,"run",sample):
            ref=old(*inputs)
        assert ref["prediction_sha256"]==original["prediction_sha256"]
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
    stem="branchsalt-"+case
    assert not Path(stem+".json").exists() and not Path(stem+".npz").exists()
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
