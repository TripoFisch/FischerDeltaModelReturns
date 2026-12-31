"""Partition paired flow errors and bound the component addressable by a time shift."""
import argparse
from collections import defaultdict
from contextlib import closing
from math import sqrt
from pathlib import Path
import hashlib
import json
from statistics import median

import numpy as np
from fdmr_runner import contest, ledger
from assess import paired, save, scope
from predict import END, START, DAY


def split(predicted, observed):
    a, b = np.asarray(predicted), np.asarray(observed)
    mean = np.mean(a-b)
    u, v = a - a.mean(), b - b.mean()
    norm = u.std() * v.std()
    cross = (u*v).mean()
    energy = np.array([mean**2,(u.std()-v.std())**2,2*max(0.,norm-cross)])
    total = np.sum((a-b)**2)
    assert np.isclose(len(a)*energy.sum(),total,atol=1e-7,rtol=1e-10)
    return energy * len(a)


def timing(row, block, matches):
    if block not in ("early","later"):
        return None
    times = {t: i for i,t in enumerate(row["targets"]) if t<=row["issue"]+48*3600}
    lags = np.arange(-6,7)
    common = [(t,y) for _,t,_,y in matches if all(t+3600*d in times for d in lags)]
    if len(common)<24:
        return None
    table = np.array([[row["forecast"]["issued"][times[t+3600*d]]-v for t,v in common] for d in lags])
    mse=np.mean(table**2,axis=1)
    best=min(range(len(lags)),key=lambda j:(mse[j],abs(lags[j])))
    if mse[6] == 0:
        return (0,0.,len(common))
    return int(lags[best]),float(1 - sqrt(mse[best]/mse[6])),len(common)


def diagnose(source, observations):
    data={}
    obs=contest._Observations(observations)
    stats=defaultdict(list)
    for line in source.read_text().splitlines():
        record=json.loads(line)
        if record["param"]!="discharge":
            continue
        area=scope(record)
        loc=(record["source"],record["site"],"discharge")
        if loc not in data:
            assert obs.unit(*loc)=="m3/s"
            _,t,x=ledger._readings(obs,*loc,None,START,END)
            use=(t<=END)&np.isfinite(x)
            data[loc]=(t[use],x[use])
        paired_data=paired(record,*data[loc])
        day=1+(record["issue"]-START)//DAY
        pub=record["pub"]
        full=(pub+14*DAY<=END and len({(t-pub-1)//DAY for _,t,_,_ in paired_data.values()})==14)
        windows={}
        if 4<=day<=10:
            windows["early"]=min(pub+3*DAY,START+14*DAY-1)
        if 17<=day<=27:
            windows["later"]=pub+3*DAY
        if 28<=day<=30 and pub+DAY<=END:
            windows["newest"]=pub+DAY
        if full:
            windows["full"]=pub+14*DAY
        for name,last in windows.items():
            for subset in ("all","exact"):
                samples=[v for v in paired_data.values() if v[1]<=last and (subset=="all" or v[0]==0)]
                if len(samples)<6:
                    continue
                arr={key:np.array([record["forecast"][key][i] for _,_,i,_ in samples])
                     for key in ("issued","hold","DSM2") if key in record["forecast"]}
                arr["gauge"]=np.array([v for _,_,_,v in samples])
                stats[area,name,subset,*loc[:2]].append((arr,timing(record,name,samples)))
    return stats


def summarize(stats):
    out=[]
    for (area,block,support,source,site), cases in sorted(stats.items()):
        parts=np.sum([split(x["issued"],x["gauge"]) for x,_ in cases],axis=0)
        values={k:np.concatenate([x[k] for x,_ in cases]) for k in cases[0][0]}
        errors={k:v-values["gauge"] for k,v in values.items() if k!="gauge"}
        terms={k:q**2 for k,q in errors.items()}
        n=len(values["gauge"])
        total=terms["issued"].sum()
        assert np.isclose(total,parts.sum(),rtol=1e-10,atol=1e-7)
        worst=int(np.argmax(terms["issued"]))
        shifts=[k for _,k in cases if k]
        row=dict(area=area,site=site,source=source,block=block,support=support,
                 pairs=n,starts=len(cases),mean_gauge=np.mean(values["gauge"]),bias=np.mean(errors["issued"]),
                 issued=sqrt(total/n),hold=sqrt(terms["hold"].mean()),
                 DSM2=sqrt(terms["DSM2"].mean()) if "DSM2" in terms else None,
                 excess_over_hold=total/n-terms["hold"].mean(),
                 share_mean=parts[0]/total if total else 0,share_swing=parts[1]/total if total else 0,
                 share_waveform=parts[2]/total if total else 0,
                 worst_pair_fraction=terms["issued"][worst]/total if total else 0,
                 issued_without_worst=sqrt(np.delete(terms["issued"],worst).mean()),
                 hold_without_same=sqrt(np.delete(terms["hold"],worst).mean()),
                 shift_cases=len(shifts),shift_pairs=sum(n for _,_,n in shifts),
                 optimal_shift_median_hours=median(t for t,_,_ in shifts) if shifts else None,
                 median_rmse_reduction=median(x for _,x,_ in shifts) if shifts else None,
                 early_count=sum(t<0 for t,_,_ in shifts),late_count=sum(t>0 for t,_,_ in shifts))
        out.append(row)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('forecasts',type=Path)
    p.add_argument('observations',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    with closing(contest._read_only(args.observations.resolve())) as obs:
        tables=summarize(diagnose(args.forecasts,obs))
    args.output.mkdir()
    save(args.output/"errors.csv",tables)
    report=dict(sha256=hashlib.sha256(args.forecasts.read_bytes()).hexdigest(),windows={},shift_candidates=[])
    allrows=[r for r in tables if r["support"]=="all"]
    for key in ("early","later","full","newest"):
        region=[x for x in allrows if x["block"]==key and x["area"] in ("bay_rivers","delta")]
        losses=sorted((r for r in region if r["excess_over_hold"]>0),
                      key=lambda r:-r["excess_over_hold"])
        persistent=[r for r in losses if r["issued_without_worst"]>r["hold_without_same"]]
        report["windows"][key]=dict(covered=len(region),losses=len(losses),losses_without_worst=len(persistent),
                                     largest_excess=[r["site"] for r in losses[:3]])
    for r in allrows:
        if r["block"]!="early":
            continue
        target=next((q for q in allrows if q["block"]=="later" and
                     all(q[k]==r[k] for k in ("area","site","source"))),None)
        for side in ("early_count","late_count"):
            if target and all(a["shift_cases"] and a[side]*2>a["shift_cases"]
                              and a["median_rmse_reduction"]>=.05 and a["worst_pair_fraction"]<.5
                              for a in (r,target)):
                report["shift_candidates"].append([r["area"],r["site"],side])
    print(report)
    (args.output/"summary.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
