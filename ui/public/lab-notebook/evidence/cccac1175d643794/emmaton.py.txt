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
        assert info["channels"]==553
        extra=[]
        ends={}
        prior=HERE.parent/"bay_antioch_20261227"
        loc=prior/"placement.json"
        placement=json.loads(loc.read_bytes())["events"][case]
        manifest=prior/("transect-"+case+".json")
        info["sources"]={s.name:driver.file_digest(s) for s in [loc,manifest]}
        previous=json.loads(manifest.read_bytes())
        series=manifest.with_suffix(".npz")
        assert driver.file_digest(series)==previous["sha256"][series.name]
        junctions=set()
        for site,j in targets.items():
            name,c,x,*op=points[j]
            length=float(grid.net.length[c])
            up,down=int(grid.node_ids[grid.net.up[c]]),int(grid.node_ids[grid.net.down[c]])
            junctions.update((up,down))
            oldcfg=placement[site]["config"]
            assert oldcfg==previous["stations"][site]
            assert oldcfg==dict(name=name,channel=int(grid.channel_ids[c]),x=float(x),
                                length=length,operator=op,up=up,down=down)
            cfg=info["stations"][site]=dict(**oldcfg,cells=int(grid.net.n[c]))
            if site in {"EMM","ANH","PCT"}:
                line=placement[site]["line"]
                assert placement[site]["matches_direction"] and line["cross_m"]<=.5*line["width"]
                xi=length*line["fraction"]
                cfg.update(projected=xi)
                extra.extend([(site+"-exact",c,xi),(site+"-cell",c,xi,"channel_cell")])
        for c,channel in enumerate(grid.channel_ids):
            for side,k in enumerate([grid.net.up[c],grid.net.down[c]]):
                if grid.node_ids[k] not in junctions:
                    continue
                node=int(grid.node_ids[k])
                key=str(channel) if isinstance(channel,tuple) else int(channel)
                label=str(node)+"_"+str(key)+"_"+str(side)
                ends[label]=dict(channel=key,node=node,side=side,index=c)
                pos=float(grid.net.length[c])*side
                extra.extend([(label+"-node",c,pos,"junction"),(label+"-cell",c,pos,"channel_cell")])
        info["ends"]=ends
        info["columns"]=[t[0] for t in extra]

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
            with np.load(series,allow_pickle=False) as before:
                assert np.array_equal(tables["t"],before["t"])
                for site,j in targets.items():
                    np.testing.assert_array_equal(y[keep,j],before[site][:,2 if analysis else 1])
            tables[mode]=y[keep,len(stations):].copy()
            return rb,y[:,:len(stations)].copy(),state,budget

        inputs=water,src,grid,first,last,initial,origin,settings,given,held,obs,verification
        with patch.object(driver.qual_driver,"run",sample):
            ref=old(*inputs)
        assert ref["prediction_sha256"]==original["prediction_sha256"]
        with driver.qual_driver._records(water,grid) as read:
            q,vol,*_=read(first,last+1)
            tables["water_time"]=grid.t0+np.arange(first,last+1)*grid.dt
            # q is positive from up to down. Store each end as positive INTO this junction.
            tables["inward"]=np.column_stack([q[:,e["index"],e["side"]]*(2*e["side"]-1)
                                             for e in ends.values()])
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
    stem="emmaton-"+case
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
