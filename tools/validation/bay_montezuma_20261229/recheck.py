"""Recheck gauge comparisons only. Never edit model records or the first clock test."""
from collections import Counter
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
import csv
import json
import sys

import numpy as np
from fdmr_adapters.cdec import to_utc
from marsh import CASES, HERE, MC, PACIFIC, clock, save, sha
from gate_audit import sign
import gate_direction
import gate_scores as gs
from compare_labels import raw
import followup
import gate_clock


def year2018():
    """A modern civil-time interpretation of the older August CSV labels."""
    p=MC/"2018.csv"
    old=json.loads((HERE/"orientation.json").read_bytes())["published_period"]
    assert sha(p)==old["sha256"]
    with p.open() as f:
        data=list(csv.DictReader(f))
    counts=Counter(r["DATE TIME"] for r in data)
    pairs={}
    for row in data:
        if row["DATA_FLAG"].strip() or counts[row["DATE TIME"]]>1 or row["DATE TIME"]!=row["OBS DATE"]:
            continue
        t=int(datetime.strptime(row["DATE TIME"],"%Y%m%d %H%M").replace(tzinfo=PACIFIC).timestamp())
        try:
            q=float(row["VALUE"])
        except ValueError:
            continue
        if t%900==0 and abs(q)<100000:
            pairs[t]=q*gate_direction.CFS
    out={}
    for k,r in old["intervention"].items():
        start,end=[datetime.fromisoformat(r[s]).timestamp() for s in ("start","end")]
        q=[v for t,v in pairs.items() if start<t<=end]
        out[k]=dict(n=len(q),possible=r["possible"],net_m3=sum(q)*900)
    return out


def clean(c):
    start,end=clock(c)
    t=np.arange(start,end+1,900)
    receipts={}
    summary={}
    fields={}
    for site in ("CSE","MSL","NSL"):
        sensors=(1,20,21) if site=="NSL" else (1,)
        for k in sensors:
            key=site+str(k)
            if c in CASES[:4]:
                f=MC/(c+"-"+site+"-exact.json")
                receipts[f.name]=sha(f)
                data=[r for r in json.loads(f.read_bytes()) if r["SENSOR_NUM"]==k and start<=to_utc(r["date"])<=end]
                freq=Counter(to_utc(r["date"]) for r in data)
                x={}
                for r in data:
                    ts=to_utc(r["date"])
                    assert r["units"]=={1:"FEET",20:"CFS",21:"FT/SEC"}[k]
                    if freq[ts]>1 or r["date"]!=r["obsDate"] or (r["dataFlag"] or "").strip():
                        continue
                    if r["value"] is not None and abs(r["value"])<(100000 if k==20 else 20):
                        x[ts]=float(r["value"])
                fields[key]=np.array([x.get(i,np.nan) for i in t])
            else:
                with np.load(MC/(c+"-cdec.npz")) as a:
                    np.testing.assert_array_equal(a["t"],t)
                    fields[key]=a[key]
            values=fields[key]
            s=summary[key]=dict(n_after_issue=np.isfinite(values[1:]).sum(),possible=len(t)-1)
            for fmt in ("json","csv"):
                if fmt=="json" and k==21:
                    continue
                shift=3600 if (fmt=="csv" and c in CASES[:4]) else 0
                source=raw(c,site,k,fmt,receipts)
                v=np.array([source.get(i+shift,np.nan) for i in t])
                ok=np.isfinite(v+values)
                s[fmt]=dict(overlap=ok.sum(),different=(v[ok]!=values[ok]).sum())
                assert s[fmt]["different"]==0
    np.savez_compressed(MC/(c+"-checked.npz"),t=t,**fields)
    return dict(streams=summary,files=receipts)


def verified_load(path,*args,**kwargs):
    if isinstance(path,Path) and path.parent==MC and path.name.endswith("-cdec.npz"):
        path=path.with_name(path.name.replace("-cdec.npz","-checked.npz"))
    return _load(path,*args,**kwargs)


_load=np.load


def make():
    summary=dict(year2018=year2018(),requests=json.loads((MC/"corrected-inputs.json").read_bytes()),
                 support={c:clean(c) for c in CASES},slope={})
    with patch.object(np,"load",verified_load):
        for c in ("sep03","oct03"):
            with np.load(MC/(c+"-cdec.npz")) as x:
                summary["slope"][c]=sign(c,x["t"],x)
        summary["contrasts"]=gate_direction.contrasts()
    print(summary["year2018"],summary["slope"],summary["contrasts"])
    save("checked-source.json",summary)


def review(arms):
    """The only changed inputs to comparisons are the research stage and flow files."""
    with patch.object(np,"load",verified_load):
        water={a:{c:gs.measures(c,a) for c in CASES} for a in ["base",*arms]}
        save("checked-water.json",water)
        nsl={a:np.mean([r["nsl_q"]["rmse"] for r in data.values()]) for a,data in water.items()}
        summary=json.loads((HERE/"replay-summary.json").read_bytes())
        checks=summary["checks"]
        for a in arms:
            row=checks[a]
            row["local_flow"]=nsl[a]<=nsl["base"]
            row["passed"]=all(v for k,v in row.items() if k!="passed")
        save("checked-verdicts.json",dict(nsl_rmse_m3s=nsl,checks=checks))
        print(nsl)
        # Prefix the corrected station outputs, retaining every uncorrected result.
        with patch.object(followup,"save",lambda k,r: save("checked-"+k,r)):
            followup.summarize_sides()
        with patch.object(gate_clock,"save",lambda k,r: save("checked-"+k,r)):
            gate_clock.simulated()


if __name__=="__main__":
    if sys.argv[1]=="prepare":
        make()
    else:
        gs.ALIASES.update(gs.identity())
        if sys.argv[1]=="replay":
            review(gs.ARMS)
        elif sys.argv[1]=="sensors":
            with patch.object(np,"load",verified_load):
                followup.sensors()
        elif sys.argv[1]=="planned":
            for c in CASES:
                if c!="aug19":
                    gs.ALIASES[c].update(planned=gs.actual(c,"hold"),plannedpac=gs.actual(c,"hold"))
            with patch.object(np,"load",verified_load):
                gs.report(["issuegate","planned","plannedpac"],"planned")
        else:
            raise ValueError(sys.argv[1])
