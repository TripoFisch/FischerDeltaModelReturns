"""Score sealed layer estimates at the actual observation minutes."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from issue import SCHEDULE,SHOAL,DAY,samples,profile,sealed
from observation import stamp,iso
from observed import finite
from response import opposed
import fortnight


def evaluate(meta,proof,support,scores,days):
    site = meta["site"]
    log = dict(site=site,issue=meta["issue"],fit=meta["status"])
    support.append(log)
    if site not in proof:
        log.update(result="training")
        return
    data = samples(meta,True)
    if data is None:
        log.update(result="no observations")
        return
    origin = stamp(meta["start"])+28*1440
    t = data[0]
    delta = t-origin
    assert delta.min()>=0 and delta.max()<14*1440
    log.update(first=iso(data[3]),last=iso(data[4]),slots=len(t),
               outside=meta.get("outside_target",0))
    if data[3]-origin>=6 or origin+14*1440-data[4]>6:
        log.update(result="target bounds")
        return
    assert abs(len(t)-14*DAY)<=1
    log["result"] = "scored"
    for label,x in profile(site,data):
        if label not in proof[site]:
            continue
        valid = finite(x)
        log[label] = int(valid.sum())
        if valid.sum()<.8*DAY*14:
            log[label+"_skip"] = "coverage"
            continue
        x[~valid] = np.nan
        field = {k:v[delta] for k,v in sealed(site,label,proof).items()}
        mean = field["lunar"].mean(1)
        batch = []
        fortnight.evaluate(site,iso(origin)[:10],t,x,field,[],batch,baseline="lunar")
        for row in batch:
            method = row["method"]
            pred = field[method]
            if method!="hold":
                row["departure"] = abs(pred.mean(1)-mean).max()
                assert row["departure"]<1.e-12
            row["signed_hits"] = int((opposed(pred)&opposed(x)&(pred[:,0]*x[:,0]>0)).sum())
            assert row["signed_hits"]<=row["hits"]
            row["case"] = label
            row["group"] = ("shoal" if site==SHOAL else "Atlantic" if site.startswith("NYH")
                            else "earlier" if meta["start"]=="2013-06-01" else "Delta")
            # Group by actual minutes, including any one-minute shifts.
            def error(a,b):
                mask = (delta>=1440*a)&(delta<1440*b)&valid
                if mask.sum()<.8*DAY*(b-a):
                    return np.nan
                return float(np.sqrt(np.mean((x[mask]-pred[mask])**2)))
            for i in range(14):
                days.append(dict(site=site,case=label,method=method,day=i+1,
                                 n=int(((delta//1440==i)&valid).sum()),error=error(i,i+1)))
            row.update(week1=error(0,7),week2=error(7,14),final=error(13,14))
            scores.append(row)


def aggregate(table):
    rows = []
    for label,g in table.groupby("case"):
        groups = [("all",g)] + list(g.groupby("group")) if label=="primary" else [("all",g)]
        if label in ("plus","minus","inner"):
            primary = table[(table["case"]=="primary") & table.site.isin(g.site)]
            groups.append(("paired-primary",primary))
        for name,part in groups:
            for method,a in part.groupby("method"):
                b = part[part.method=="lunar"].set_index("site").loc[a.site]
                hold = part[part.method=="hold"].set_index("site").reindex(a.site)
                ref = b.rmse.to_numpy()
                change = a.rmse.to_numpy()-ref
                assert np.array_equal(a.samples.to_numpy(),b.samples.to_numpy())
                r = dict(case=label,group=name,method=method,n=len(a),samples=a.samples.sum(),
                         obs=(a.hits+a.misses).sum(),hits=a.hits.sum(),signed=a.signed_hits.sum(),
                         false=a.false.sum(),error=a.rmse.mean(),mean_change=change.mean(),
                         final=a.final.mean(),final_n=a.final.count(),wins=(change < -1e-10).sum(),
                         losses5=(change>ref*.05).sum(),largest_pct=100*(change/ref).max(),
                         held=(a.rmse.to_numpy()<hold.rmse.to_numpy()).sum(),matched=hold.rmse.count())
                for label2 in ("flood","ebb"):
                    count = a[label2+"_n"]
                    r[label2+"_n"] = count.sum()
                    r[label2+"_lost"] = a[label2+"_lost"].sum()
                    den = count.sum()
                    r[label2] = (a[label2+"_penalty"]*count).sum()/den if den else np.nan
                rows.append(r)
    return pd.DataFrame(rows)


def run():
    fortnight.DAY = DAY
    inventory = json.loads(Path("instrument.json").read_text())
    proof = json.loads(Path("predictions.json").read_text())
    assert list(SCHEDULE)==[m["site"] for m in inventory]
    support,scores,days = [],[],[]
    for meta in inventory:
        evaluate(meta,proof,support,scores,days)
    frame = pd.DataFrame(scores)
    summary = aggregate(frame)
    for key,x in [("support",pd.DataFrame(support)),("velocity",frame),
                  ("daily",pd.DataFrame(days)),("transfer",summary)]:
        x.to_csv(key+".csv",index=False,float_format="%.10g")
    print(pd.DataFrame(support)[["site","slots","result"]].to_string(index=False))
    show = summary[summary.method.isin(["lunar","agree"]) & (summary.group!="paired-primary")]
    print(show[["case","group","method","n","hits","false","signed","error","final","wins",
                "losses5","held","flood","ebb","flood_lost","ebb_lost"]].round(5).to_string(index=False))


if __name__=="__main__":
    run()
