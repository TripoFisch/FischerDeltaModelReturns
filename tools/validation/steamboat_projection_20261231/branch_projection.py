"""Reproduce archived midpoints exactly before testing common station projections."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
import csv
import json
import sys

import h5py
import numpy as np

from common_water import STATIONS,CFS,FT,places
from control import ARCHIVE,CASES,DAYS,digest,opened,origin,project
from island_run import budget,projected
from island_control import readings
from section_run import modified
import island_mesh

HERE = Path(__file__).resolve().parent
MAPS = HERE.parent/"steamboat_mapping_20261231"
PRIOR = HERE.parent/"ryer_sections_20261231"/"distributed"
CHANNELS = {"SUT":379,"SSS":383}
EXPERIMENTS = ("paired","coupled")
NAMES = ("base","dsm",*EXPERIMENTS)
AGENCIES = ("USBR","USGS","CDEC")
LOCATIONS = ("midpoint",*AGENCIES,*("photo_"+a for a in AGENCIES))


def read(path):
    return json.loads(path.read_bytes())


def weights():
    with (MAPS/"coordinates.csv").open() as f:
        rows = {(r["code"],r["agency"]):r for r in csv.DictReader(f)}
    assert len(rows)==6
    estimates = {"midpoint":{}}
    for s,k in CHANNELS.items():
        assert STATIONS[s]==k and places()[list(STATIONS).index(s)]==.5
        estimates["midpoint"][s] = .5
        for agency in AGENCIES:
            r = rows[s,agency]
            assert int(r["channel"])==k
            for key,part in ((agency,"line_fraction"),("photo_"+agency,"photo_fraction")):
                fraction = float(r[part])
                assert 0.<fraction<1.
                estimates.setdefault(key,{})[s] = fraction
    assert set(estimates)==set(LOCATIONS)
    return estimates


def snapshots(specs,predictions,history,reference):
    result = {}
    for location in LOCATIONS:
        fields = predictions.copy()
        for code in CHANNELS:
            j = list(STATIONS).index(code)
            q,z = history[code]
            value = readings(q,z,specs[location][code])
            if location=="midpoint":
                np.testing.assert_array_equal(value,predictions[:,j])
            fields[:,j] = value
        assert np.isfinite(fields).all() and fields.shape==reference.shape
        result[location] = fields
    np.testing.assert_array_equal(result["midpoint"],reference)
    return result


def save(out,day,model,ticks,record,fields):
    path = out/(day+"-"+model+".npz")
    assert not path.exists() and not path.with_suffix(".json").exists()
    with path.open("xb") as f:
        np.savez(f,t=ticks,**fields)
    record.update(model=model,day=day,projection=digest(path),weights=digest(MAPS/"coordinates.csv"))
    with path.with_suffix(".json").open("x") as f:
        json.dump(record,f,indent=2,allow_nan=False)
        f.write("\n")


def frozen(base,reference,out,day,observer=None):
    assert day in DAYS
    stamp = read(reference/"receipt.json")[day]
    prior = reference/(day+".npz")
    assert stamp["predictions"]==digest(prior) and stamp["water"]==CASES[day]["water_sha256"]
    with np.load(prior,allow_pickle=False) as file:
        t = file["t"]
        expected = {m:file[m] for m in ("base","dsm")}
    clock,grid,w,z = opened(day)
    ix = np.searchsorted(clock,t)
    np.testing.assert_array_equal(clock[ix],t)
    history = {"base":{},"dsm":{}}
    tf = base/ARCHIVE
    selection = slice(origin(tf,t[:1]),origin(tf,t[-1:])+1,3)
    previous = {}
    with h5py.File(tf,"r") as h:
        for key,ch in CHANNELS.items():
            k = grid.channel_ids.index(ch)
            assert h["hydro/geometry/channel_number"][k]==ch
            history["base"][key] = w.flow[ix,k].astype(float),z[k][ix].astype(float)
            q = h["hydro/data/channel flow"][selection,k,:].astype(float)*CFS
            level = (h["hydro/data/channel stage"][selection,k,:].astype(float)*FT+
                     h["hydro/geometry/channel_bottom"][:,k][None]*FT)
            history["dsm"][key] = q,level
            if observer:
                prior = slice(selection.start-1,selection.stop-1,selection.step)
                assert selection.start>0
                prior_q = h["hydro/data/channel flow"][prior,k,:].astype(float)*CFS
                prior_z = (h["hydro/data/channel stage"][prior,k,:].astype(float)*FT+
                           h["hydro/geometry/channel_bottom"][:,k][None]*FT)
                previous[key] = prior_q,prior_z
    if observer:
        observer(day,"base",t,grid,history["base"],
                 {key:(None,z[grid.channel_ids.index(ch)][ix-1].astype(float))
                  for key,ch in CHANNELS.items()})
        observer(day,"dsm",t,grid,history["dsm"],previous)
    estimates = weights()
    fields = {m:snapshots(estimates,pred,history[m],pred) for m,pred in expected.items()}
    for m in fields:
        save(out,day,m,t,dict(water=stamp["water"],control=stamp["predictions"],exact=True),fields[m])


def replay(base,sections,out,day,mode,observer=None):
    assert day in DAYS and mode in EXPERIMENTS
    stamp = read(PRIOR/"receipt.json")["details"][day][mode]
    prior = sections/"distributed"/(day+"-"+mode+".npz")
    assert stamp["projection"]==digest(prior) and stamp["water"]==CASES[day]["water_sha256"]
    assert read(prior.with_suffix(".json"))==stamp and stamp["balances"]
    ticks,grid,_,_ = opened(day)
    with patch.object(island_mesh,"across",partial(modified,variant="distributed")):
        net,run,w,p,e,z,sizes = project(base,ticks,grid,partial(island_mesh.connect,mode=mode))
    controlled = budget(net,run,w,p,e,z,sizes,mode)
    assert controlled["balances"] and all(stamp[k]==v for k,v in controlled.items())
    calculated = projected(net,w,p,ticks,day,mode)
    with np.load(prior,allow_pickle=False) as old:
        assert set(calculated)==set(old.files)
        for k,value in calculated.items():
            np.testing.assert_array_equal(value,old[k])
    from io import BytesIO
    import hashlib
    temp = BytesIO()
    np.savez(temp,**calculated)
    assert hashlib.sha256(temp.getbuffer()).hexdigest()==stamp["projection"]
    t = calculated["t"]
    ix = np.searchsorted(ticks,t)
    np.testing.assert_array_equal(ticks[ix],t)
    histories = {}
    for key,ch in CHANNELS.items():
        j = net.channel_ids.index(ch)
        histories[key] = w.flow[ix,j].astype(float),p.z[j][ix].astype(float)
    if observer:
        observer(day,mode,t,net,histories,
                 {key:(None,p.z[net.channel_ids.index(ch)][ix-1].astype(float))
                  for key,ch in CHANNELS.items()})
    fields = snapshots(weights(),calculated["values"],histories,calculated["values"])
    record = dict(water=stamp["water"],control=stamp["projection"],exact=True,balances=True,
                  steps=len(t),divided_steps=len(p.flow_parts))
    assert record["divided_steps"]==stamp["divided_steps"]
    save(out,day,mode,t,record,fields)


if __name__=="__main__":
    base,reference,sections,out = map(Path,sys.argv[1:5])
    out.mkdir(mode=0o700,parents=True,exist_ok=True)
    for label in sys.argv[5:]:
        day,group = label.split(":")
        if group=="original":
            frozen(base,reference,out,day)
        else:
            replay(base,sections,out,day,group)
        print(day,group,"exact midpoint",flush=True)
