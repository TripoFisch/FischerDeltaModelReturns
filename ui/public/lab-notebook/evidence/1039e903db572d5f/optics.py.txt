"""Hydraulic and optical diagnostics, keeping chemistry separate from water volumes."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np

from fdmr_adapters.cdec import MISSING, to_utc
from common_grade import obs
from common_water import DATES, STATIONS
from get_downstream import parse
from transfer_sources import instruments
from pressure_terms import available, predictions, WINDOWS
from gate_check import write
from get_optics import CLOCKS, SITES, requests, sha

SENSORS = {221:"FNU", 100:"US/CM"}


def chemistry(day, t, source, log):
    rows = json.loads((source/(day+".json")).read_bytes())
    values = {(s,k):np.full(len(t),np.nan) for s in SITES for k in SENSORS}
    dates = set()
    flags = {key:Counter() for key in values}
    for r in rows:
        k,s = r["SENSOR_NUM"],r["stationId"]
        assert r["durCode"]=="E" and s in SITES and r["units"].upper()==SENSORS[k]
        assert r["date"]==r["obsDate"]
        ts = to_utc(r["date"])
        i = int(np.searchsorted(t,ts))
        assert i<len(t) and t[i]==ts and (s,k,i) not in dates
        dates.add((s,k,i))
        status = (r.get("dataFlag") or "").strip()
        raw = r.get("value")
        if status:
            flags[s,k]["flag_"+status] += 1
        elif raw is None or raw in MISSING or not np.isfinite(raw):
            flags[s,k]["missing"] += 1
        elif raw<0:
            flags[s,k]["negative"] += 1
        else:
            flags[s,k]["accepted"] += 1
            values[s,k][i] = raw
    for (s,k),v in flags.items():
        log.append(dict(day=day,site=s,sensor=k,units=SENSORS[k],counts=dict(v)))
    return values


def currents(day,t,private):
    if day in DATES:
        packet = json.loads((private/"down-src"/(DATES[day]+".json")).read_bytes())
        data,_ = parse(packet,t)
    else:
        data = instruments(day,t,private/"transfer-src")
    return {s:data[s,21] for s in SITES}


def directions(q,v):
    # Preserve weak velocities outside the directional screen.
    seen = np.isfinite(q+v)
    strong = seen & (abs(q)>5.) & (abs(v)>.05)
    conflicts = strong & (q*v<=0.)
    return seen,strong&~conflicts,conflicts


def volume(day,station,q,strong,seen,conflicts,models):
    n = int(seen.sum())
    ok = bool(n>=1008 and seen[:672].any() and seen[672:].any() and not conflicts.any())
    for method,x in {"meter":q, **models}.items():
        assert np.isfinite(x[seen]).all()
        rev = x<0.
        yield dict(day=day,station=station,method=method,n=n,strong=int(strong.sum()),
                   conflicts=int(conflicts.sum()),covered=ok,
                   flood_rows=int(np.count_nonzero(seen&rev)) if ok else None,
                   flood_Mm3=float(900.*np.sum(np.maximum(-x[seen],0.))/1.e6) if ok else None,
                   strong_flood=int(np.count_nonzero(strong&(q<0.))) if ok else None,
                   weak_prediction=int(np.count_nonzero(strong&(abs(x)<=5.))) if ok else None,
                   strong_missed=int(np.count_nonzero(strong&(q<0.)&(x>5.))) if ok else None,
                   false_return=int(np.count_nonzero(strong&(q>0.)&(x< -5.))) if ok else None)


def contrast(day,sensor,q,strong,x,y):
    # Phase is measured at lower Miner. Never use a model sign to define the chemical test.
    for start in range(0,len(q),100):
        sl = slice(start,start+100)
        for variant in ("miner","paired"):
            paired = variant=="paired"
            good = np.isfinite(q[sl]+x[sl])
            if paired:
                good &= np.isfinite(y[sl])
            flood = good&strong[sl]&(q[sl]<0.)
            ebb = good&strong[sl]&(q[sl]>0.)
            ok = bool(good.sum()>=90 and min(flood.sum(),ebb.sum())>=12)
            row = dict(day=day,sensor=sensor,comparison=variant,first_quarter=start+1,good=int(good.sum()),
                       flood=int(flood.sum()),ebb=int(ebb.sum()),covered=ok)
            for field,vec in (("miner",x),("ryer",y),("ryer_minus_miner",y-x)):
                use = ok and (paired or field=="miner")
                row[field+"_flood_minus_ebb"] = float(
                    np.median(vec[sl][flood])-np.median(vec[sl][ebb])) if use else None
                if field=="ryer_minus_miner":
                    row["adjacent_minus_miner_flood"] = float(np.median(vec[sl][flood])) if use else None
                    row["adjacent_minus_miner_ebb"] = float(np.median(vec[sl][ebb])) if use else None
            yield row


def by_period(blocks):
    for period,dates in {**WINDOWS, **{day:(day,) for day in CLOCKS}}.items():
        for k in SENSORS:
            for comparison in ("miner","paired"):
                rows = [r for r in blocks if r["day"] in dates and r["sensor"]==k and
                        r["comparison"]==comparison and r["covered"]]
                fields = dict(period=period,sensor=k,comparison=comparison,blocks=len(rows))
                for name in ("miner_flood_minus_ebb","ryer_flood_minus_ebb",
                             "ryer_minus_miner_flood_minus_ebb","adjacent_minus_miner_flood","adjacent_minus_miner_ebb"):
                    vals = [r[name] for r in rows if r[name] is not None]
                    fields[name] = float(np.median(vals)) if vals else None
                    fields[name+"_positive"] = sum(v>0 for v in vals) if vals else None
                yield fields


def run(private,lab,solver,spur,out):
    allowed,failures = available(solver,spur)
    source = private/"optics-src"
    counts,blocks,discharges = [],[],[]
    for day in CLOCKS:
        t,regimes = predictions(day,solver,spur,allowed)
        assert np.all(np.diff(t)==900)
        readings = chemistry(day,t,source,counts)
        truth,flags = obs(day,t,private,lab)
        velocity = currents(day,t,private)
        for s in ("MIR","RYF","SUT"):
            q = truth[s][:,0]
            if s in SITES:
                seen,strong,conflicts = directions(q,velocity[s])
            else:
                seen,strong,conflicts = np.isfinite(q),flags[s],np.zeros(len(t),bool)
            models = {m:v[:,list(STATIONS).index(s),0] for m,v in regimes.items()}
            discharges.extend(volume(day,s,q,strong,seen,conflicts,models))
            if s=="MIR":
                for k in SENSORS:
                    blocks.extend(contrast(day,k,q,strong,readings[s,k],readings["RYF",k]))
    pages = {d:dict(sha256=sha(source/(d+".json")),url=u) for d,u in requests()}
    out.mkdir(mode=0o700)
    report = dict(pages=pages,methods=allowed,unsupported=failures,screens=counts)
    (out/"sources.json").write_text(json.dumps(report,allow_nan=False,indent=2)+"\n")
    for name,rows in (("blocks",blocks),("pooled",list(by_period(blocks))),("discharges",discharges)):
        write(out/(name+".csv"),rows)


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
