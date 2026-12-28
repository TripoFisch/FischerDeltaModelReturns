"""Execute one historical reforecast with unchanged water and a local start."""
from pathlib import Path
import json
import sys
import tomllib
from unittest.mock import patch
import numpy as np
from initialize import (HERE,ROOT,FILES,FIRST,SPEC,SITES,apply,data,salt_approach,salt_restart)

sys.path.insert(0,str(HERE.parent/"assimilation"))
import forecast_origin as driver
from fdmr_plugins.transport.assimilate import snapshot
from fdmr_plugins.transport import tidal_return

BASE=HERE.parent/"bay_mallard_sections_20261228"


def run(base,case,mode):
    sparse=case=="nov19"
    assert sparse or (case=="nov02" and mode!="usgs")
    assert mode in ("usgs","reserve","double")
    stem="wetstart-"+case+"-"+mode
    p=Path(stem+".npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    old=BASE/("branchsalt-"+case+".json")
    previous=json.loads(old.read_bytes())
    archive=HERE.parent/("bay_marsh_20261227/november.json" if sparse else "bay_seasons_20261227/nov02.json")
    record=json.loads(archive.read_bytes())
    control=record if sparse else record["control"]
    folder="20261119T1200Z-asof" if sparse else "run"
    start,end=record["origin"],record["end"]
    kwargs={} if sparse else dict(origin=start,end=end,warmup_days=7,conditional_observed_boundaries=True)
    config=tomllib.loads(SPEC.read_bytes().decode())["shadow"]
    approach=config["salt_approach"]
    station,=[s for s in config["salt_start"] if s["site"]==FIRST]
    assert station["channel"]==489 and station["length_m"]==0 and 490 in station["channels"]
    readings=data(mode,start)
    raw={}
    meta=dict(mode=mode,case=case,origin=start,end=end,station=station,approach=approach)

    def paired(water,src,grid,first,last,initial,origin,settings,given,held,obs,verification):
        assert origin==start and grid.dt==300 and len(grid.channel_ids)==553 and len(held)==8
        assert driver.state_digest(initial)==control["pairing"]["initial_state_sha256"]
        clock=grid.t0+np.arange(last+1)*grid.dt
        issue=int(np.searchsorted(clock,start))
        assert clock[issue]==start
        k=salt_restart.WINDOW//grid.dt
        begin=issue-k
        assert begin>first
        prior=np.full((k+1,len(grid.channel_ids)),np.nan)
        branch=control["pairing"]["branch_record"]
        assert first<branch<issue
        def callback(r,tr,*_):
            if r==branch:
                meta["before"]=driver.state_digest(tr)
                assert meta["before"]==control["pairing"]["branch_state_sha256"]
            if begin<=r<=issue:
                weight=np.bincount(grid.net.channel_of,tr.v,len(grid.channel_ids))
                total=np.bincount(grid.net.channel_of,tr.v*tr.c,len(grid.channel_ids))
                prior[r-begin]=np.divide(total,weight,out=np.zeros_like(total),where=weight>0)
                if r==issue:
                    assert np.isfinite(prior).all()
                    meta["start"]=apply(grid,tr,water,clock,issue,prior,station,approach,readings)

        probes=[]
        for site in SITES:
            info=previous["stations"][site]
            c=grid.channel_ids.index(info["channel"])
            assert float(grid.net.length[c])==info["length"]
            probes.extend([(site+str(i),c,x)for i,x in enumerate(info["xs"])])
        rb,y,tr,check=driver.qual_driver.run(water,src,grid,first,last,held+probes,
                                             every=3,start=snapshot(initial),tally=callback)
        meta["budget"]=driver.budget(check,t0=grid.t0,dt=grid.dt,first=first,last=last)
        assert abs(meta["budget"]["unaccounted_over_mass"])<1.e-6
        assert abs(check.get("assimilated",0.)-meta["start"]["added"])<1.e-11*check["mass_start"]
        raw["t"]=clock[rb[rb>issue]]
        raw["profiles"]=y[rb>issue,len(held):]
        assert np.isfinite(raw["profiles"]).all()
        assert np.array_equal(raw["t"],np.arange(start+900,end+1,900))
        meta["held"]={}
        for j,point in enumerate(held):
            rows=driver.a.daily_errors(clock[rb],y[:,j],y[:,j],verification[rb,len(given)+j],
                                       start,14,settings["min_share"])
            prev=[z for z in control["rows"] if z["gauge"]==point[0] and z["group"]=="held_out"]
            for a,b in zip(rows,prev,strict=True):
                assert a["lead_day"]==b["lead_day"] and a["measured"]==b["measured"]
            meta["held"][point[0]]=[dict(day=int(r["lead_day"])+1,actual=float(r["measured"]),
                                          predicted=float(r["free"])) for r in rows]
        return {}

    with patch.object(driver,"paired",paired):
        res=driver.run(base/"region",base/folder,base/"gauges.sqlite","own",21,
                       dsstool=base/"runtime/dsstool",**kwargs)
    for key in ("own_water_sha256","effective_inputs_sha256","observation_store_sha256",
                "region_sha256","origin","end","held_out"):
        assert res[key]==record[key],key
    meta["water"]=res["own_water_sha256"]
    np.savez_compressed(p,**raw)
    sources=[p,Path(__file__),HERE/"initialize.py",SPEC,*FILES,archive,old,Path(driver.__file__),
             *(Path(z.__file__)for z in [salt_restart,salt_approach,tidal_return,driver.qual_driver])]
    meta["sources"]={f.name:driver.file_digest(f)for f in sources}
    p.with_suffix(".json").write_text(json.dumps(meta,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]),*sys.argv[2:])
