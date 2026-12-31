"""Rebuild issue histories and freeze new alternatives without opening verification gauges."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import argparse
import json
import tomllib
import zlib

import numpy as np
from fdmr_runner import baselines,contest
from arrivals import PAIRS,cleaned,combine,lag_fit,lower_time,stable
from memory import tidal
from pairs import digest,FORECASTS
from predict import archive
from response import strict_snapshot
from vintage import vintage

BASE=Path(__file__).resolve().parent.parent/"salt_slow_20261231"
MAP=Path("regions/sf-bay-delta/overlays.toml")


def snapshot(db,row):
    issue=row["issue"]
    stored,recorded,pub=db.execute(
        "SELECT state,recorded,published FROM baseline_snapshots JOIN cycles USING(cycle,kind) "
        "JOIN publication_receipts USING(cycle,kind) WHERE cycle=? AND kind=? AND point=?",
        (issue,row["kind"],row["pid"])).fetchone()
    state=json.loads(stored)
    assert state["history_sha256"]==row["frozen"] and pub==row["pub"]
    assert archive(state,issue,recorded,pub) is not None
    raw=json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))["rows"]
    t,x=vintage(db,row,raw,Counter())
    assert len(t)>=100 and t[-1]<=issue and issue-t[-1]<=21600 and t[-1]-t[0]>=7*86400
    f=baselines.fit_tide(t,x,issue)
    assert f is not None
    state={"harmonic_coefficients":f[0].tolist(),
           "harmonic_frequencies_rad_s":state["harmonic_frequencies_rad_s"]}
    times=(t-issue)/3600
    residual=x-tidal(state,times)
    h=(np.array(row["targets"])-issue)/3600
    expected=np.maximum(0.,np.median(residual[times>=-25])+tidal(state,h))
    np.testing.assert_allclose(expected,row["forecast"]["tide"],rtol=0.,atol=1.e-9)
    assert x[-1]==row["forecast"]["hold"][0]
    return dict(state=state,signal=cleaned(times,residual),axis=h,anchor=times[-1],last=x[-1])


def transfer(row,data,coords,flow,db):
    key=row["issue"],row["selection"]
    name=row["site"]
    current=data[key,name]
    link=dict(issue=row["issue"],selection=row["selection"],site=name)
    if name not in PAIRS:
        return link,None,None
    sender=next((s for s in PAIRS[name] if (key,s) in data),None)
    if not sender:
        return dict(link,status="no matching sender"),None,None
    link["sender"]=sender
    up=data[key,sender]
    if name in ("DLC","GSS"):
        history=flow.get((row["issue"],name))
        if not history or history["pub"]!=row["pub"]:
            return dict(link,status="missing flow"),None,None
        history=strict_snapshot(db,history,Counter())
        if history is None or not stable((history[0]-row["issue"])/3600,history[1]):
            return dict(link,status="reversal or sparse flow"),None,None
    first=lower_time(coords[sender],coords[name])
    fit=lag_fit(up["signal"],current["signal"],first)
    link.update(minimum_hours=first,status="weak alignment")
    if fit:
        link.update(fit)
        link["status"]=("opposed" if fit["veto"] else "qualified") if fit["qualified"] else "recent check failed"
    return link,up["signal"],fit


def build(args):
    assert digest(args.salt)==json.loads((BASE/"digest.json").read_text())["forecast_sha256"]
    assert digest(args.flow)==FORECASTS
    flow={(r["issue"],r["site"]):r for line in args.flow.read_text().splitlines()
          if (r:=json.loads(line))["reach"]=="delta" and r["param"]=="discharge"}
    coords={s["site"]:(s["lat"],s["lon"]) for s in tomllib.loads(MAP.read_text())["stations"]}
    rows=[json.loads(line) for line in args.salt.read_text().splitlines()]
    links=[]
    args.output.mkdir()
    prediction=args.output/"forecast.jsonl"
    with closing(contest._read_only(args.ledger.resolve())) as db,prediction.open("x") as out:
        data={}
        for row in rows:
            key=(row["issue"],row["selection"]),row["site"]
            assert key not in data
            data[key]=snapshot(db,row)
            data[key].update(pub=row["pub"],kind=row["kind"],param=row["param"])
        for row in rows:
            key=(row["issue"],row["selection"])
            now=data[key,row["site"]]
            link,sender,fit=transfer(row,data,coords,flow,db)
            if sender is not None:
                prior=data[key,link["sender"]]
                assert prior["pub"]==now["pub"] and prior["kind"]==now["kind"]
                assert prior["param"]==now["param"]=="specific_conductance"
            result=combine(now["state"],now["axis"],now["anchor"],now["last"],
                           np.array(row["forecast"]["strictTrend"]),sender,fit)
            row["forecast"].update({k:v.tolist() for k,v in result.items()})
            row["connected"]=row["site"] in PAIRS
            row["active"]=bool(np.any(np.abs(result["phaseClock"]-result["agreement"])>1.e-9))
            if row["connected"]:
                links.append(dict(link,active=row["active"]))
            out.write(json.dumps(row,separators=(",",":"),allow_nan=False)+"\n")
    proof=dict(predictions=digest(prediction),source=digest(args.salt),flow=digest(args.flow),
               map=digest(MAP),records=len(rows),links=links)
    (args.output/"receipt.json").write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")
    print(len(rows),len(links),Counter(r["status"] for r in links),Counter(r["site"] for r in links if r["active"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("ledger","salt","flow","output"):
        p.add_argument(arg,type=Path)
    build(p.parse_args())
