"""Transfer a persistent, common signal from earlier unheld stations only."""
import math
import numpy as np

from inlet_inputs import CASES, save
from inlet_salt import inputs, regional, competitor, MODELS, BANDS, ISSUE, components

RULES = ("uncorrected","confirmed","intersection","uniform")


def forecast(c, prior, near, excluded):
    i = CASES.index(c)
    history = CASES[i-2:i] if i >= 2 else []
    result = dict(history=history, stations={}, adjustments={})
    for m in MODELS:
        result["adjustments"][m] = {}
        if not history:
            continue
        assert all(ISSUE[h]+(336+24)*3600.<=ISSUE[c] for h in history)
        def sufficient(row):
            return row is not None and row["eligible"] and row["n"]>=24
        donors = sorted(s for s in near-excluded if all(
            sufficient(prior[h]["whole"].get(s)) for h in history))
        assert not set(donors).intersection(excluded)
        earlier = result["stations"][m] = dict(donors=donors)
        if len(donors)<2:
            earlier["stop"]="no shared pair"
            continue
        full = np.array([[prior[h]["whole"][s][m]["bias"] for s in donors] for h in history])
        earlier["means"]=full
        direction = np.sign(full[0,0])
        if direction == 0. or not np.all(direction*full>0.):
            earlier["stop"]="sign change"
            continue
        values=[]
        complete=True
        for h in history:
            for band in BANDS[1:5]:
                for s in donors:
                    item=prior[h][band][s]
                    if not sufficient(item):
                        complete=False
                        continue
                    row=item[m]
                    noise=math.sqrt(components(row)[2])
                    lower=direction*row["bias"]-noise
                    values.append([h,band,s,row["bias"],noise,lower])
        conservative=max(0.,min((v[-1] for v in values),default=0.)) if complete else 0.
        shifts=dict(confirmed=np.median(full[1]),intersection=direction*np.min(direction*full),
                    uniform=direction*conservative)
        earlier.update(sections=values,complete=complete,offsets=shifts)
        result["adjustments"][m]={s:shifts for s in sorted(near)}
    return result


def main():
    data,near,exclude,_=inputs()
    choices={c:forecast(c,{h:data[h] for h in CASES if ISSUE[h]<ISSUE[c]},near,exclude)
             for c in CASES}
    save("memory-starts",dict(columns=["past","band","donor","bias","centered_rmse","remaining"],
                              inputs=choices,exclude=sorted(exclude)))
    results=regional(data,choices,near,exclude,RULES,"memory")
    qual=competitor(choices,RULES,"memory")
    report={}
    for key,group in results.items():
        original=key.split("/")[0]+"/uncorrected"
        base=results[original]["whole"]
        whole=group["whole"]
        local=whole["near"]
        held=whole["near_held"]
        other=qual[key]["whole"]
        against=qual[original]
        matched=all(v["wins"]>=against[k]["wins"] and v["mean"]<=against[k]["mean"]+1.e-10
                    for k,v in qual[key].items())
        bad=sum(v["all"]["veto"] for v in group.values())
        veto_prior=sum(v["all"]["vs_prior_veto"] for v in group.values())
        tests=dict(no_site_loss=bad==0,local_improves=local["score"]<base["near"]["score"],
            enough=local["applied"]>0 and 2*local["gains"]>=local["applied"],
            regional=whole["all"]["score"]<base["all"]["score"],
            holding=whole["all"]["beats"]>=base["all"]["beats"],
            unseen=held["applied"]>0 and held["score"]<base["near_held"]["score"],
            competitor=matched)
        report[key]=dict(whole=whole, tests=tests, pass_all=all(tests.values()),failures=bad,
                      vs_archived_failures=veto_prior,qual_wins=other["wins"],qual_mean=other["mean"])
        print(key,round(local["score"],2),round(held["score"],2),local["gains"],local["applied"],
              whole["all"]["beats"],other["wins"],bad,veto_prior,all(tests.values()))
    save("memory-decision",report)


if __name__=="__main__":
    main()
