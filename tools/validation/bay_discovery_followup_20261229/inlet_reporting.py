"""Exact delayed-supply scores and conservative sensor error envelopes."""
import json
import math
from inlet_inputs import HERE, CASES, read, save
from inlet_salt import MODELS, BANDS, ISSUE, inputs, regional, competitor, components

DELAYS = (24,48,72,168)
METHODS = ["uncorrected"]+[p+str(h) for p in ("latest","skip") for h in DELAYS]


def choice(c, method, m, near, excluded, data):
    skip = method.startswith("skip")
    hours = int(method[4:] if skip else method[6:])
    history = [t for t in CASES if ISSUE[t]+(336+hours)*3600.<=ISSUE[c]][-2:]
    if len(history)<2 or (skip and history!=CASES[CASES.index(c)-2:CASES.index(c)]):
        return dict(history=history, donors=[], offset=0.)
    sources=[]
    for s in sorted(near-excluded):
        if all(data[t]["whole"][s]["eligible"] and data[t]["whole"][s]["n"]>=24 for t in history):
            sources.extend((t,s) for t in history)
    values=[data[t]["whole"][s][m]["bias"] for t,s in sources]
    offset=0.
    if len(values)>=4 and (min(values)>0. or max(values)<0.):
        offset=min(values,key=abs)
    return dict(history=history,donors=sources,offset=offset)


def interval(m, c, band, s, limit, drop, data, gauges):
    raw=data[c][band][s]
    view=gauges[c][band]["near"][s]
    if not raw["eligible"] or not view:
        return None
    rec=view["base"]
    assert rec["n"]==raw["n"] and abs(rec["bias"]-raw["prior"]["bias"])<1.e-6
    mean=raw[m]["bias"]
    radius=limit*abs(rec["observed"])
    if drop:
        noise=math.sqrt(components(raw[m])[2])
        if limit>0.:
            if raw["hold"] is None:
                return None
            noise+=limit*math.sqrt(components(raw["hold"])[2])
        radius+=noise/math.sqrt(raw["n"]-1)
    return mean-radius,mean+radius


def contact(ranges):
    # General interval enclosure for the all-positive and all-negative rules.
    low=[v[0] for v in ranges]
    high=[v[1] for v in ranges]
    if min(low)>0.:
        return min(low),min(high)
    if max(high)<0.:
        return max(low),max(high)
    return min(0.,max(low)),max(0.,min(high))


def challenge(data, choices):
    gauges=read("discovery-complete-coverage")["salt"]
    test={}
    observations={}
    for model in MODELS:
        for d,limit in ((False,0.),(True,0.),(False,.005),(False,.03),(True,.005),(True,.03)):
            name=model+"/"+("delete" if d else "full")+"/"+str(limit)
            runs=test[name]={}
            records=observations[name]=[]
            for c in CASES:
                config=choices[c]["sources"][model]["latest24"]
                a=config["offset"]
                if not a:continue
                donors=[interval(model,t,"whole",s,limit,d,data,gauges)
                        for t,s in config["donors"]]
                bounds=None if any(v is None for v in donors) else contact(donors)
                if bounds is not None:
                    assert bounds[0]-1.e-8<=a<=bounds[1]+1.e-8
                for band in BANDS:
                    status=runs.setdefault(band,dict(total=0,positive=0,missing=0,indeterminate=0))
                    for s in sorted(gauges[c][band]["closest"]):
                        if not data[c][band][s]["eligible"]:continue
                        status["total"]+=1
                        target=interval(model,c,band,s,limit,d,data,gauges)
                        if target is None or bounds is None:
                            status["missing"]+=1
                            records.append([c,s,band,bounds,target,None])
                            continue
                        bound=min(2.*x*y-x*x for x in bounds for y in target)
                        if limit==0. and not d:
                            expected=2.*a*data[c][band][s][model]["bias"]-a*a
                            assert abs(bound-expected)<1.e-7
                        if bound>1.e-8:status["positive"]+=1
                        else:status["indeterminate"]+=1
                        records.append([c,s,band,bounds,target,bound])
    save("sensor-intervals",dict(columns=["case","site","lead","offset_bounds",
            "target_bias_bounds","lower_squared_improvement"],results=observations))
    save("sensor-checks",test)


def main():
    data,near,exclude,_=inputs()
    estimates={}
    for c in CASES:
        row=estimates[c]=dict(sources={},adjustments={})
        past={k:d for k,d in data.items() if ISSUE[k]<ISSUE[c]}
        for m in MODELS:
            donors=row["sources"][m]={k:choice(c,k,m,near,exclude,past) for k in METHODS[1:]}
            row["adjustments"][m]={s:{k:v["offset"] for k,v in donors.items()} for s in sorted(near)}
    save("lag-starts",estimates)
    scores=regional(data,estimates,near,exclude,METHODS,"lag")
    paired=competitor(estimates,METHODS,"lag")
    baseline=json.loads((HERE/"memory-regional.json").read_bytes())
    oldqual=json.loads((HERE/"memory-qual.json").read_bytes())["arms"]
    for m in MODELS:
        for rule in ("latest24","skip24"):
            assert baseline[m+"/intersection"]==scores[m+"/"+rule]
            assert oldqual[m+"/intersection"]==paired[m+"/"+rule]
    out={}
    for tag,groups in scores.items():
        ref=tag.split("/")[0]+"/uncorrected"
        g=groups["whole"]
        allscores=g["all"]
        opponent=paired[tag]["whole"]
        tested=paired[ref]
        rec=out[tag]=dict(changed=g["near"]["applied"],gains=g["near"]["gains"],
             local=g["near"]["score"],held=g["near_held"]["score"],all=allscores["score"],
             holds=allscores["beats"],losses=sum(z["all"]["veto"] for z in groups.values()),
             wins=opponent["wins"],paired_mean=opponent["mean"],
             paired_safe=all(v["mean"]<=tested[b]["mean"]+1.e-8 and v["wins"]>=tested[b]["wins"]
                             for b,v in paired[tag].items()))
        if tag.startswith("prior/"):
            print(tag,rec["changed"],rec["gains"],round(rec["local"],3),rec["holds"],
                  rec["losses"],rec["wins"],rec["paired_safe"])
    save("lag-decision",out)
    challenge(data,estimates)


if __name__=="__main__":
    main()
