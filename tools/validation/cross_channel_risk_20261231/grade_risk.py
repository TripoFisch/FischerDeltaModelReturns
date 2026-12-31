"""Paired station scores and per-launch sensitivity to unknown operations."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np

from common_grade import detail,obs
from gate_check import CALENDAR,write
from grade_cross import announcements,local,utc
from grade_projection import load
from grade_sections import rows
from pressure_terms import resolve
from risk_flow import (CASES,CHANNELS,CONTROL,DAYS,DELAYS,KINDS,LOCATIONS,STATIONS,BRIDGE,
                       BALANCE,RUNS,read,digest,key,saved,verify_members)

HERE = Path(__file__).resolve().parent
PERIOD = {"prior":DAYS[:2],"later":DAYS[2:]}
FOCUS = (*CHANNELS,"DLC")
SLICE = {"all":slice(None),"week1":slice(0,672),"week2":slice(672,None)}


def labels():
    for kind in KINDS:
        for member in DELAYS:
            yield kind,member,kind+"_"+member


def events():
    dates = [(int(local("2026-"+k.replace(" ","T")).timestamp()),v) for k,v in CALENDAR]
    calendar = announcements()
    applied = set()
    for day in DAYS:
        window = CASES[day]
        changes = [(ts,v) for ts,v in dates if window["issue"]<ts<=window["last"]]
        applied.update(changes)
        entries = [r for r in calendar if r["day"]==day]
        yield dict(day=day,initial_log=[v for ts,v in dates if ts<=window["issue"]][-1],
                   events=len(changes),schedule=" | ".join(utc(ts)+" "+v for ts,v in changes),
                   issued=utc(window["issue"]),ends=utc(window["last"]),
                   distinct_so_far=len(applied),early_notices=sum(r["day_only_order"] for r in entries),
                   verified_notices=sum(r["verified_receipt"] for r in entries))


def seal(raw,history,out):
    records = {}
    old = read(CONTROL/"receipt.json")["locks"]
    siblings = read(BRIDGE/"receipt.json")["records"]
    okay = True
    for d in DAYS:
        for m in ("base","coupled","dsm","paired"):
            fixed = history/(d+"-"+m+".npz")
            assert digest(fixed)==old[d]["records"][m]["projection"]
            assert siblings[d][m]["water"]==CASES[d]["water_sha256"]
        records[d] = {}
        for kind in KINDS:
            batch = {}
            ready = True
            for code in RUNS:
                ident = key(d,kind,code)
                proof = read(raw/(ident+".json"))
                assert proof["day"]==d and proof["kind"]==kind and proof["member"]==code
                assert proof["water"]==CASES[d]["water_sha256"]
                if proof["completed"]:
                    assert proof["prediction"]==digest(raw/(ident+".npz"))
                else:
                    assert proof["failure"] and not proof["valid"]
                if code=="original":
                    assert proof["projection"]==old[d]["records"][kind]["projection"]
                    assert proof["historical"]==siblings[d][kind]["digest"]
                    assert proof["valid"] and proof["completed"]
                ready &= proof["valid"] and proof["completed"]
                batch[code] = proof
            shared = verify_members(raw,d,kind) if ready else {}
            records[d][kind] = dict(batch=batch,prefix=shared)
            okay &= ready
    out.mkdir(mode=0o700)
    receipt = dict(records=records,eligible=okay,cross=digest(BRIDGE/"receipt.json"),
                   water=digest(BALANCE/"receipt.json"))
    (out/"receipt.json").write_text(json.dumps(receipt,allow_nan=False,indent=2)+"\n")
    return okay


def day_fields(raw,day,history):
    t,locked = load(history,day)
    for kind,member,label in labels():
        _,fields = saved(raw,key(day,kind,member))
        np.testing.assert_array_equal(fields["t"],t)
        locked[label] = {k:fields[k] for k in LOCATIONS}
    return t,locked


def signal(y,x,t):
    ok = np.isfinite(y)
    fit = resolve(t[ok],y[ok],x[ok],False)
    return None if fit["model_late_hours"] is None else 60.*abs(fit["model_late_hours"])


def scores_at(day,t,locked,truth,flags,previous):
    for pos in LOCATIONS:
        forecasts = {k:v[pos] for k,v in locked.items()}
        for row in detail(day,forecasts,truth,flags):
            s,field,model,period = (row[k] for k in ("station","field","method","period"))
            if s not in CHANNELS and pos!="USBR":
                continue
            if s in CHANNELS and model in ("base","coupled","dsm","paired"):
                old = previous[day,s,pos,field,model,period]
                assert row["rmse"]==float(old["rmse"]) and row["n"]==int(old["n"])
                assert field=="stage" or row["opposed"]==int(old["opposed"])
            where = SLICE[period]
            lag = None
            if field=="discharge":
                i = list(STATIONS).index(s)
                y,x = truth[s][where,0],forecasts[model][where,i,0]
                if s in FOCUS and row["supported"]:
                    lag = signal(y,x,t[where])
                if s not in CHANNELS:
                    strong = abs(y)>5.
                    row["strong"] = int(strong.sum())
                    row["opposed"] = int((strong & (abs(x)>5.) & (x*y<0.)).sum())
            yield dict(location=pos,**row,phase=lag)


def distribution(day,t,locked,truth):
    pair = np.column_stack([truth[s][:,0] for s in ("SUT","SSS","FPT","SDC")])
    mask = np.isfinite(pair).all(axis=1)
    eligible = mask.sum()>=1008 and mask[:672].any() and mask[672:].any()
    support = {r["day"]:r["eligible"]=="True" for r in rows(BALANCE/"coverage.csv")
               if r["path"]=="upper" and r["coverage"]=="flow"}
    assert eligible==support[day]
    places = [list(STATIONS).index(s) for s in CHANNELS]
    for loc in LOCATIONS:
        for site in (*STATIONS,"pair"):
            if site not in (*CHANNELS,"pair") and loc!="USBR":
                continue
            if site=="pair":
                if not eligible:
                    continue
                observed = np.where(mask,pair[:,:2].sum(axis=1),np.nan)
                predictions = {m:values[loc][:,places,0].sum(axis=1) for m,values in locked.items()}
            else:
                observed = truth[site][:,0]
                j = list(STATIONS).index(site)
                predictions = {m:values[loc][:,j,0] for m,values in locked.items()}
            for period,window in SLICE.items():
                ok = np.isfinite(observed[window])
                if not ok.any():
                    continue
                y = observed[window][ok]
                values = {m:v[window][ok] for m,v in predictions.items()}
                for k in KINDS:
                    alert = np.stack([values[k+"_"+member] for member in DELAYS])
                    lo,hi = alert.min(axis=0),alert.max(axis=0)
                    gap = hi-lo
                    boundary = (lo<=y) & (y<=hi)
                    delta = {name:float(np.mean((z-y)**2)**.5) for name,z in values.items() if name in
                             ("base","dsm","paired","coupled",*(k+"_"+a for a in DELAYS))}
                    yield dict(day=day,model=k,location=loc,site=site,period=period,n=len(y),
                               changing=int((gap>0.).sum()),inside=int(boundary.sum()),
                               varying_inside=int((boundary & (gap>0.)).sum()),
                               forecast_in=int(((lo<=values[k]) & (values[k]<=hi)).sum()),
                               width_rms=float(np.mean(gap**2)**.5),maximum=float(gap.max()),
                               **{j:delta[j] for j in ("base","dsm","paired","coupled")},
                               **{j:delta[k+"_"+j] for j in DELAYS})

def grouped(rows):
    blocks = defaultdict(dict)
    for r in rows:
        if r["supported"]:
            group = tuple(r[k] for k in ("station","field","location","period","method"))
            assert r["start"] not in blocks[group]
            blocks[group][r["start"]] = r
    for info,cases in blocks.items():
        s,field,location,period,method = info
        for span,dates in PERIOD.items():
            days = [d for d in dates if d in cases]
            if not days:
                continue
            cuts = ["all",*days] if span=="later" and len(days)>1 else ["all"]
            for omit in cuts:
                starts = [d for d in days if d!=omit]
                chosen = [cases[d] for d in starts]
                n = sum(r["n"] for r in chosen)
                error = (sum(r["n"]*r["rmse"]**2 for r in chosen)/n)**.5
                phase,opposed = None,None
                if field=="discharge":
                    opposed = sum(r["opposed"] for r in chosen)
                    if all(r["phase"] is not None for r in chosen):
                        phase = sum(r["phase"]*r["n"] for r in chosen)/n
                yield dict(site=s,field=field,location=location,period=period,method=method,
                           span=span,omitted=omit,n=n,starts=" ".join(starts),rmse=error,
                           opposed=opposed,phase=phase)


def decision(summary):
    by_key = {(r["site"],r["field"],r["location"],r["period"],r["span"],r["omitted"],r["method"]):r
              for r in summary}
    results = {}
    for kind,member,label in labels():
        reasons = defaultdict(set)
        gains = {}
        for ident,x in by_key.items():
            site,field,position,period,span,omit,m = ident
            if m!=label:
                continue
            y = by_key[*ident[:-1],kind]
            assert x["n"]==y["n"] and x["starts"]==y["starts"]
            required = site in FOCUS and field=="discharge" and span=="later"
            if x["rmse"]>y["rmse"] or (required and x["rmse"]==y["rmse"]):
                reasons[span+"_"+field].add(site)
            if field=="discharge" and x["opposed"]>y["opposed"]:
                reasons[span+"_sign"].add(site)
            if field=="discharge" and site in FOCUS:
                a,b = x["phase"],y["phase"]
                if a is None or b is None or a>b or (required and a==b):
                    reasons[span+"_phase"].add(site)
                if span=="later" and period=="all" and position=="USBR" and omit=="all":
                    gains[site] = dict(n=x["n"],dates=x["starts"],change=x["rmse"]-y["rmse"],
                                       phase=a-b if a is not None and b is not None else None)
        missing = set(FOCUS)-set(gains)
        if missing:
            reasons["unsupported"] = missing
        results[label] = dict(changes=gains,eligible=not reasons,
                              stopped={k:sorted(v) for k,v in reasons.items()})
    return results


def main(private,lab,history,raw,out):
    eligible = seal(raw,history,out)
    write(out/"events.csv",list(events()))
    if not eligible:
        print("A hydraulic gate failed. Preserve the receipts without reopening any measurements.")
        return
    fixed = {(r["start"],r["station"],r["location"],r["field"],r["method"],r["period"]):r
             for r in rows(CONTROL/"stations.csv")}
    station,spread = [],[]
    for day in DAYS:
        t,labels = day_fields(raw,day,history)
        truth,flags = obs(day,t,private,lab)
        station.extend(scores_at(day,t,labels,truth,flags,fixed))
        spread.extend(distribution(day,t,labels,truth))
    summary = list(grouped(station))
    choices = decision(summary)
    write(out/"starts.csv",station)
    write(out/"pooled.csv",summary)
    write(out/"envelope.csv",spread)
    (out/"decision.json").write_text(json.dumps(choices,indent=2,allow_nan=False)+"\n")
    print({k:v["eligible"] for k,v in choices.items()})


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
