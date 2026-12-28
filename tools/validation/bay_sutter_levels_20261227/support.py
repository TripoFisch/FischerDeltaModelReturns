"""Verify cross-gauge observation and channel-end inventory."""
from pathlib import Path
import json
import sys
import numpy as np

from sensors import HERE, REFERENCE, sha
sys.path.insert(0,str(HERE.parent/"bay_november_20261227"))
import hydro

SITES = ("SUT","SSS","FPT","SDC")
RECORDS = HERE/"forklevels.json"


def load():
    r = json.loads(RECORDS.read_bytes())
    m = json.loads(REFERENCE.read_bytes())
    assert r["source"]==sha(REFERENCE) and r["database"]==m["observation_store_sha256"]
    assert r["reader"]==sha(HERE/"sensors.py")
    assert (r["start"],r["end"])==(m["origin"],m["end"])
    clock = np.arange(r["start"]+900,r["end"]+1,900)
    _,values = hydro.inputs()
    x,report = {},[]
    for record in r["records"]:
        if not record["raw"]:
            continue
        k = record["site"],record["kind"]
        assert k[0] in SITES and k not in x
        assert record["unit"]=={"discharge":"m3/s","gage_height":"m"}[k[1]]
        assert all(f is None for t,v,stamp,f in record["raw"])
        good = {t:v for t,v,stamp,f in record["raw"]}
        assert record["n"]==len(good) and not set(good).difference(clock)
        x[k] = np.array([good.get(t,np.nan) for t in clock])
        if k[1]=="discharge":
            for t in clock:
                assert good.get(t)==values[k[0]].get(t),k
        report.append(dict(site=k[0],quantity=k[1],count=len(good),missing=len(clock)-len(good),
                          first=min(good),last=max(good),stored_by_issue=sum(int((stamp or 0)>0 and
                                      stamp<=m["origin"]) for t,v,stamp,f in record["raw"])))
    return clock,x,report


def evaluate():
    t,series,report = load()
    other = HERE/"december.json"
    archive = json.loads(other.read_bytes())
    for row in archive.values():
        assert len(row["sha256"])==64
    for k,v in archive.items():
        if "water-trials" in k:
            assert v["fields"]=={member:[["SSS","flow","383"],["SUT","flow","379"]]
                                 for member in ("dec02.csv","dec20.csv")}
    assert all("level.npy" in archive["amber30/sutter-ends.zip"]["fields"][k] for k in ("ref.npz","own.npz"))
    joint = {}
    for sites in [(s,) for s in SITES]+[("FPT","SDC"),SITES]:
        selected = [series.get((s,"discharge"),np.full(len(t),np.nan)) for s in sites]
        for mode in ("local","bookends"):
            chosen = (*selected,*[series.get((s,"gage_height"),np.full(len(t),np.nan))
                                      for s in (sites if mode=="local" else ("FPT","SDC"))])
            valid = t[np.all(np.isfinite(chosen),axis=0)]
            span = (valid[-1]-valid[0])/3600. if len(valid) else 0.
            joint["-".join(sites)+"-"+mode] = dict(n=len(valid),span=span,supported=bool(len(valid)>=288 and span>=72))
    paths = [Path(__file__),RECORDS,other,HERE/"sensors.py",HERE/"inventory.py",hydro.HISTORY]
    return dict(samples=len(t),records=report,joint=joint,hashes={p.name:sha(p) for p in paths})
