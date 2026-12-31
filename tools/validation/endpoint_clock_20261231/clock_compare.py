"""Identify the channel flow convention from the archive alone, with no gauge inputs."""
from pathlib import Path
import csv
import json
import math
import sys

import h5py
import numpy as np

from common_water import CFS,FT,STATIONS,places
from control import ARCHIVE,CASES,DAYS,digest,interval_s,origin,tidefile_start
from gate_check import write

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/"prospect_reference_20261231"
METHODS = dict(now=1.,equal=.5,theta=.6,reversed=.4,previous=0.)
FIELDS = ("channel flow","channel stage","inst flow","inst water surface")


def meta(dataset):
    attrs = dataset.attrs
    return dict(start=int(tidefile_start(attrs["start_time"][0])),
                step=int(interval_s(attrs["interval"][0])),
                model=attrs["model"][0].decode().strip(),
                version=attrs["model_version"][0].decode().strip(),
                format=str(dataset.dtype),records=len(dataset))


def identify(h):
    records = {s:meta(h["hydro/data/"+s]) for s in FIELDS}
    clock = records["channel flow"]
    assert clock["step"]==300 and clock["format"]=="float32"
    assert all(v==clock for v in records.values())
    geo = h["hydro/geometry"]
    channels = list(geo["channel_number"][:])
    assert len(channels)==551 and len(set(channels))==551
    points = geo["hydro_comp_point"][:]
    layout = {}
    for s,c in STATIONS.items():
        index = channels.index(c)
        entries = sorted((float(r["distance"]),int(r["comp_index"])-1)
                         for r in points if int(r["channel"])==index+1)
        distance = [d for d,_ in entries]
        columns = [i for _,i in entries]
        assert len(entries)>=2 and distance[0]==0. and min(np.diff(distance))>0.
        row = h["hydro/input/channel"][index]
        assert int(row["chan_no"])==c and abs(float(row["length"])-distance[-1])<.01
        assert columns==sorted(set(columns))
        assert min(columns)>=0 and max(columns)<h["hydro/data/inst flow"].shape[1]
        layout[s] = dict(channel=c,index=index,columns=columns,length_ft=distance[-1],
                         fraction=[x/distance[-1] for x in distance])
    return records,layout


def residual(target,now,old,w):
    prediction = w*now+(1.-w)*old
    observed = target-prediction
    # A float32 value represents an interval of approximately half one ULP
    # in either direction. Include each stored column and float64 arithmetic.
    def radius(x):
        return .5*np.abs(np.spacing(x.astype(np.float32)).astype(float))
    margin = radius(target)+w*radius(now)+(1.-w)*radius(old)
    margin += 4.*np.finfo(float).eps*np.maximum(1.,np.maximum(np.abs(now),np.abs(old)))
    return dict(max_cfs=float(np.max(abs(observed))),max_m3s=float(np.max(abs(observed))*CFS),
                rmse_m3s=float(np.sqrt(np.mean(observed**2))*CFS),
                unexplained=int((abs(observed)>margin).sum()),
                worst_radius=float(np.max(np.abs(observed)/margin)))


def probe(tf,h,source,private,layout,day):
    assert day in DAYS
    prior = private/(day+".npz")
    receipt = source[day]
    assert digest(prior)==receipt["predictions"]
    assert receipt["day"]==day and receipt["water"]==CASES[day]["water_sha256"]
    times = np.arange(CASES[day]["issue"],CASES[day]["last"]+1,300)
    index = origin(tf,times)
    assert index>0
    window = slice(index-1,index+len(times))
    data = h["hydro/data"]
    ids = list(STATIONS)
    station_values = {}
    checks,scores = [],[]
    for s in ids:
        position = layout[s]
        j = position["index"]
        ends = [position["columns"][0],position["columns"][-1]]
        q = data["channel flow"][window,j,:].astype(float)
        inst = data["inst flow"][window,ends].astype(float)
        z = data["channel stage"][window,j,:].astype(float)*FT
        z += h["hydro/geometry/channel_bottom"][:,j][None]*FT
        level = data["inst water surface"][window,ends].astype(float)*FT
        assert all(x.shape==(len(times)+1,2) and np.isfinite(x).all() for x in (q,z,level,inst))
        station_values[s] = q[1:]*CFS,z[1:]
        diff = z[1:]-level[1:]
        for endpoint in (0,1):
            checks.append(dict(start=day,station=s,end=endpoint,n=len(times),
                               max_z_m=float(np.max(abs(diff[:,endpoint])))))
            for group,ix in (("all",slice(None)),("paired",slice(3,None,3))):
                observed = q[1:,endpoint][ix]
                now = inst[1:,endpoint][ix]
                old = inst[:-1,endpoint][ix]
                for label,w in METHODS.items():
                    record = residual(observed,now,old,w)
                    scores.append(dict(start=day,station=s,end=endpoint,group=group,
                                       convention=label,n=len(observed),**record))
    fractions = places()
    def interpolate(key):
        series = np.stack([station_values[s][key] for s in ids],axis=1)
        return series[:,:,0]*(1.-fractions)+series[:,:,1]*fractions
    x,y = interpolate(0),interpolate(1)
    raw = np.stack([x[3::3],y[3::3]],axis=2)
    sensitivity = np.stack([.6*x[3::3]+.4*x[2:-1:3],y[3::3]],axis=2)
    with np.load(prior,allow_pickle=False) as saved:
        np.testing.assert_array_equal(saved["t"],times[3::3])
        np.testing.assert_array_equal(saved["dsm"],raw)
        np.testing.assert_array_equal(saved["weighted"],sensitivity)
    seal = dict(control=digest(prior),samples=len(raw),first=int(times[0]),last=int(times[-1]),
                original_exact=True,sensitivity_exact=True)
    return seal,checks,scores


def summarize(rows):
    for group in ("all","paired"):
        for key in METHODS:
            tests = [r for r in rows if r["group"]==group and r["convention"]==key]
            assert len(tests)==len(STATIONS)*len(DAYS)*2
            n = sum(int(r["n"]) for r in tests)
            sse = sum(int(r["n"])*float(r["rmse_m3s"])**2 for r in tests)
            fails = sum(int(r["unexplained"]) for r in tests)
            yield dict(group=group,convention=key,n=n,unexplained=fails,matched=fails==0,
                       worst_m3s=max(float(r["max_m3s"]) for r in tests),rmse_m3s=math.sqrt(sse/n))


def study(base,private,out):
    tf = base/ARCHIVE
    source = json.loads((SOURCE/"receipt.json").read_bytes())
    check,rows,lock = [],[],{}
    with h5py.File(tf,"r") as h:
        attrs,layout = identify(h)
        for day in DAYS:
            seal,ends,values = probe(tf,h,source,private,layout,day)
            lock[day] = seal
            check.extend(ends)
            rows.extend(values)
    table = list(summarize(rows))
    out.mkdir(mode=0o700)
    with (out/"receipt.json").open("x") as f:
        json.dump(dict(attributes=attrs,layout=layout,records=lock),f,allow_nan=False,indent=2)
        f.write("\n")
    write(out/"stage.csv",check)
    write(out/"comparison.csv",rows)
    write(out/"summary.csv",table)
    print("matching conventions",[(r["group"],r["convention"]) for r in table if r["matched"]])


def verify():
    record = json.loads((HERE/"receipt.json").read_bytes())
    source = json.loads((SOURCE/"receipt.json").read_bytes())
    assert set(record["records"])==set(DAYS)
    for d,r in record["records"].items():
        assert r["control"]==source[d]["predictions"] and r["original_exact"] and r["sensitivity_exact"]
        assert r["samples"]==(1328 if d=="11-19" else 1344)
        assert r["first"]==CASES[d]["issue"] and r["last"]==CASES[d]["last"]
    assert {k:v["channel"] for k,v in record["layout"].items()}==STATIONS
    with (HERE/"comparison.csv").open() as f:
        data = list(csv.DictReader(f))
    keys = {(r["start"],r["station"],int(r["end"]),r["convention"],r["group"]) for r in data}
    assert len(keys)==len(data)==len(DAYS)*len(STATIONS)*2*len(METHODS)*2
    for d,s,e,c,g in keys:
        assert d in DAYS and s in STATIONS and e in (0,1) and c in METHODS and g in ("paired","all")
    for r in data:
        assert (int(r["unexplained"])==0)==(float(r["worst_radius"])<=1.)
        assert math.isclose(float(r["max_m3s"]),float(r["max_cfs"])*CFS)
    with (HERE/"summary.csv").open() as f:
        for r,known in zip(summarize(data),csv.DictReader(f),strict=True):
            assert {k:str(v) for k,v in r.items()}==known
    with (HERE/"stage.csv").open() as f:
        stages = list(csv.DictReader(f))
    assert len(stages)==len(DAYS)*len(STATIONS)*2
    print("Verified original clocks and all five endpoint hypotheses over the registered starts.")


if __name__=="__main__":
    if len(sys.argv)==1:
        verify()
    else:
        study(*(Path(p) for p in sys.argv[1:]))
