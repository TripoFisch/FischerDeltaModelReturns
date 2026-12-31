"""Use only three already examined starts and the independently documented gate times."""
import csv
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import numpy as np

from fork_grade import observe, score
from fork_project import DATES, OLD, SITES
from meter_audit import PIN, parse, times
from shear_score import digest

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"fork_impedance_20261231"
CALENDAR = (
    ("06-26 08:25", "open"), ("10-01 09:41", "closed"), ("10-02 09:41", "open"),
    ("10-05 09:47", "closed"), ("10-09 09:37", "open"), ("10-22 09:52", "closed"),
    ("10-23 09:32", "open"), ("10-28 10:12", "closed"), ("10-30 09:47", "open"),
    ("11-02 09:48", "closed"), ("11-06 09:43", "open"), ("11-09 09:34", "closed"),
    ("11-13 09:21", "open"), ("11-23 10:05", "closed"))
SOURCE = "https://www.usbr.gov/mp/cvo/vungvari/Ccgates.pdf#page=1"


def states(t, shift=0):
    state = np.full(len(t), "", dtype="<U10")
    edge = np.zeros(len(t), dtype=bool)
    for text, value in CALENDAR:
        dt = datetime.fromisoformat("2026-"+text).replace(tzinfo=ZoneInfo("America/Los_Angeles"))
        when = int(dt.timestamp())+3600*shift
        state[t>=when] = value
        edge |= abs(t-when)<=3600
    if np.any(state==""):
        raise ValueError("Uncovered operation")
    state[edge] = "transition"
    return state


def inputs(base, meter, label):
    original = json.loads((PRIOR/"receipt.json").read_bytes())["cases"][label]
    datafile = base/(label+".npz")
    assert digest(datafile)==original["source"]
    t = times(label)
    with np.load(datafile,allow_pickle=False) as store:
        np.testing.assert_array_equal(t, store["t"])
        series = {k: store[k] for k in ("base","dsm","earlier")}
    sensor = meter/(label+".json")
    checks = OLD.parent/"sutter_meter_coverage_20261230/paired.json"
    assert digest(sensor)==json.loads(checks.read_bytes())["pages"][sensor.name]["sha256"]
    matched, _ = parse(json.loads(sensor.read_bytes()), t)
    gauges = OLD/"seasonbend-sensors.npz"
    assert digest(gauges)==PIN
    measured, strong = {}, {}
    with np.load(gauges,allow_pickle=False) as records:
        for name in SITES:
            if name in ("SUT","SSS"):
                z, q, v = [matched[name,c] for c in (1,20,21)]
                good = np.isfinite(z+q+v)
                measured[name] = np.column_stack([np.where(good,x,np.nan) for x in (q,z)])
                strong[name] = good & (q*v>0) & (abs(q)>5.) & (abs(v)>.05)
            else:
                measured[name] = np.column_stack([observe(records[label+"_"+name+"_"+key],t)[0]
                                                  for key in ("discharge", "gage_height")])
    return t, series, measured, strong


def confirm(label, series, measured, strong):
    with (PRIOR/"starts.csv").open() as f:
        ref = {(x["station"],x["measure"],x["method"]):x for x in csv.DictReader(f)
               if x["start"]==label and x["period"]=="all"}
    for j,s in enumerate(SITES):
        for i,k in enumerate(("discharge","gage_height")):
            y = measured[s][:,i]
            methods = {m:v[:,j,i] for m,v in series.items()}
            stats = score(y,methods,bool(i))["all"]
            for method,a in stats["models"].items():
                row = ref[s,k,method]
                assert int(row["n"])==stats["n"]
                np.testing.assert_allclose(float(row["rmse"]),np.sqrt(a["sse"]/stats["n"]))
                if i==0 and s in strong:
                    q = methods[method]
                    assert int(row["opposed"])==int((strong[s] & (abs(q)>5.) & (q*y<0)).sum())


def rms(x):
    return float(np.mean(x*x)**.5) if len(x) else None


def mean(x):
    return float(np.mean(x)) if len(x) else None


def discharge(series, measured):
    return dict(measured={k:v[:,0] for k,v in measured.items()},
                **{m:{s:v[:,j,0] for j,s in enumerate(SITES)} for m,v in series.items()})


def diagnostics(label, t, series, measured, strong):
    data = discharge(series, measured)
    for shift in (-1,0,1):
        operation = states(t,shift)
        for name in ("open","closed","transition"):
            group = operation==name
            if not group.any():
                continue
            for m,q in data.items():
                row = dict(start=label,shift=shift,gate=name,method=m,hours=group.sum()/4)
                mask = group & np.isfinite(data["measured"]["DLC"])
                row.update(gateN=int(mask.sum()),gateMean=mean(q["DLC"][mask]),
                           gateRMS=rms(q["DLC"][mask]))
                for s in ("SUT","SSS"):
                    obs = data["measured"][s]
                    retain = strong[s]&group
                    opposed = retain & (abs(q[s])>5.) & (q[s]*obs<0)
                    valid = group & np.isfinite(obs)
                    row[s+"N"] = int(retain.sum())
                    row[s+"FalseReverse"] = int((opposed & (obs>0)).sum())
                    row[s+"MissedReverse"] = int((opposed & (obs<0)).sum())
                    row[s+"ObservedReverse"] = int((retain & (obs<0)).sum())
                    row[s+"Rate"] = mean(opposed[retain].astype(float))
                    row[s+"RMSE"] = rms(q[s][valid]-obs[valid])
                yield row


def budget(label, series, measured):
    data = discharge(series, measured)
    def remainder(q):
        return q["FPT"]-q["SUT"]-q["SSS"]-q["SDC"]
    y = remainder(data["measured"])
    usable = np.isfinite(y)
    complete = np.convolve(usable.astype(int),np.ones(100),"valid")==100
    for m, q in data.items():
        x = remainder(q)
        avg = np.convolve(x,np.ones(100)/100,"valid")[complete]
        dif = np.convolve(x-y,np.ones(100)/100,"valid")[complete]
        yield dict(start=label,method=m,n=int(usable.sum()),mean=mean(x[usable]),rms=rms(x[usable]),
                   residualError=rms((x-y)[usable]),windowN=len(avg),mean25=mean(avg),rms25=rms(avg),
                   residualError25=rms(dif))


def write(p, rows):
    with p.open("x",newline="") as fp:
        w = csv.DictWriter(fp, list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(base,meter,out):
    out.mkdir(mode=0o700)
    rows,balance = [],[]
    for label in DATES.values():
        t, series, measured, strong = inputs(base,meter,label)
        confirm(label,series,measured,strong)
        rows.extend(diagnostics(label,t,series,measured,strong))
        balance.extend(budget(label,series,measured))
    write(out/"gates.csv",rows)
    write(out/"budget.csv",balance)


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
