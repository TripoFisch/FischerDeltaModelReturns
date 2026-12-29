"""Exact error translations from archived conditional station moments, without modifying water."""
from datetime import datetime
import math
import numpy as np

from inlet_inputs import CASES, read, save

MODELS = ("prior", "rline", "branchdrytotal", "branchmobiletotal")
METHODS = ("uncorrected", "previous", "final_day", "shared", "renewal")
BANDS = ("whole","d1-2","d3-5","d6-10","d11-14","week2","d14")
ISSUE = {c:datetime.fromisoformat("2026-"+d+"+00:00").timestamp() for c,d in
         zip(CASES,["08-19T08:00","09-03T08:00","10-03T08:00",
                    "10-18T08:00","11-02T08:00","11-19T12:00"],strict=True)}


def inputs():
    old = read("discovery-transfer-regional")
    other = read("discovery-inertia-transfer-regional")
    baseline = read("discovery-transfer-summary")
    station_set = set(baseline["closest"])
    assert len(station_set) == 5
    assert station_set == set(read("discovery-inertia-transfer-summary")["closest"])
    excluded = set()
    for c in CASES:
        for band in BANDS:
            assert set(old[c][band]) == set(other[c][band])
            for s,x in old[c][band].items():
                y = other[c][band][s]
                for k in ("hold","prior","withheld","n","eligible"):
                    assert x[k] == y[k]
                if x["withheld"]:
                    excluded.add(s)
                x["rline"] = y["rline"]
    flow = read("discovery-complete-coverage")["flow"]
    supplement = read("discovery-inertia-full-coverage")["flow"]
    for c in CASES:
        flow[c]["prior"] = flow[c]["base"]
        flow[c]["rline"] = supplement[c]["rline"]
    return old, station_set, excluded, flow


def components(row):
    total, b = row["rmse"]**2, row["bias"]
    assert total >= b*b - 1.e-6
    return np.array([total,b*b,max(0.,total-b*b)])


def changed(row, offset):
    sq,_,variation = components(row)
    effective = row["bias"]-offset
    rmse = math.sqrt(variation+effective**2)
    assert abs(rmse**2-(sq-2*offset*row["bias"]+offset**2)) < 1.e-5
    return row["rmse"] if offset == 0 else rmse


def volume():
    src = read("node-197-geometry")["sources"]
    assert src["aug19"]["pool_elevation_ft_area_acres"] == src["nov19"]["pool_elevation_ft_area_acres"]
    elevations,areas = np.array(src["aug19"]["pool_elevation_ft_area_acres"],float).T
    heights = elevations*.3048
    domain = np.r_[heights[heights<1.],1.]
    a = np.interp(domain,heights,areas)*4046.8564224
    return np.sum(.5*(a[1:]+a[:-1])*np.diff(domain))


def prior_offsets(c, stations, excluded, old, flow):
    names = sorted(old[c]["whole"])
    if c == CASES[0]:
        return {"predecessor":None, "adjustments":{m:{} for m in MODELS}}
    past = CASES[CASES.index(c)-1]
    gap = ISSUE[c]-ISSUE[past]-336*3600.
    assert gap >= 86400.
    source = old[past]
    # Read prior scores alone. Never substitute the target window for a missing source.
    def value(band, s, m):
        x = source[band].get(s)
        if s in excluded or not x or x["n"]<24 or not x["eligible"]:
            return None
        return x[m]["bias"]
    result = {"predecessor":past, "gap_seconds":gap, "adjustments":{}, "hydrology":{}}
    for model in MODELS:
        hold = volume()
        ports = flow[past][model]
        discharge = sum(ports[k]["maximum"]-ports[k]["minimum"] for k in ("east","west"))/(2*np.pi)
        tau = hold/discharge
        assert discharge>0. and tau>0.
        attenuate = math.exp(-gap/tau)
        local = {s:v for s in sorted(stations) if (v:=value("whole",s,model)) is not None}
        assert not excluded.intersection(local)
        common = float(np.median(list(local.values()))) if len(local)>=2 else 0.
        result["hydrology"][model] = dict(donors=local,rate_m3s=discharge,volume_m3=hold,
                tau_hours=tau/3600,attenuation=attenuate,common=common)
        result["adjustments"][model] = {}
        for s in names:
            prior = value("whole",s,model)
            late = value("d14",s,model)
            if s in excluded:
                assert prior is None and late is None
            result["adjustments"][model][s] = dict(previous=prior or 0.,
                final_day=late or 0., shared=common if s in stations else 0.,
                renewal=common*attenuate if s in stations else 0.)
    return result


def site_reconstruction(data, nearby):
    reviewed=0
    skipped=[]
    worst=0.
    pairs={}
    original_failures=[]
    contributors={}
    for c in CASES:
        for s,raw in data[c]["whole"].items():
            if not raw["eligible"]:
                if s in nearby:
                    skipped.append([c,s,"unavailable"])
                continue
            parts=[data[c][b][s] for b in BANDS[1:5]]
            if not all(x["eligible"] for x in parts):
                skipped.append([c,s,"short part"])
            else:
                assert raw["n"] == sum(y["n"] for y in parts)
                for m in MODELS:
                    for measure,exponent in (("rmse",2),("bias",1)):
                        before=raw[m][measure]**exponent
                        after=sum(y["n"]*y[m][measure]**exponent for y in parts)/raw["n"]
                        worst=max(worst,abs(before-after)/max(1.,abs(before)))
                    reviewed+=1
            if s in nearby:
                for m in MODELS:
                    contributors.setdefault(s,{}).setdefault(m,[]).append(components(raw[m]))
    assert worst < 1.e-7
    for c in CASES:
        for band in BANDS:
            for s,x in data[c][band].items():
                if not x["eligible"]:
                    continue
                pack = {}
                for m in MODELS:
                    q = x[m]
                    z = components(q)
                    pack[m] = [q["bias"],q["rmse"],math.sqrt(z[2])]
                    p = x["prior"]
                    if q["rmse"]>1.05*p["rmse"]:
                        original_failures.append(dict(site=s,case=c,band=band,arm=m,
                          increase=q["rmse"]/p["rmse"]-1.,before=p,after=q,
                          delta_squared=z-components(p)))
                if s in nearby or s=="VCU":
                    pairs["/".join([c,band,s])] = dict(n=x["n"],withheld=x["withheld"],arms=pack)
    for s,arms in contributors.items():
        for k,x in arms.items():
            y=np.sum(x,axis=0)
            arms[k]=dict(n=len(x),mean_squared_error=y[0]/len(x),squared_bias_fraction=y[1]/y[0],
                         centered_mean_square=y[2]/len(x))
    save("salt-parts",dict(verified=reviewed,relative_error=worst,coverage=skipped,
         by_site=contributors,columns=["bias","rmse","centered_rmse"],
         deltas=["total","mean","centered"],vetoes=original_failures,nearby=pairs))


def table(rows):
    use=[v for v in rows if v["offset"]!=0.]
    return dict(n=len(rows),score=np.mean([v["score"] for v in rows]) if rows else None,
         applied=len(use),gains=sum(v["score"]<v["original"] for v in use),
         hold=sum(v["hold"] is not None for v in rows),
         beats=sum(v["hold"] is not None and v["score"]<v["hold"] for v in rows),
         veto=sum(v["score"]>1.05*v["original"] for v in rows),
         vs_prior_veto=sum(v["score"]>1.05*v["prior"] for v in rows))


def adjust(target,m,s,method):
    return target["adjustments"][m].get(s,{}).get(method,0.)


def regional(data,prior,nearby,excluded,methods=METHODS,prefix='salt'):
    summaries={}
    detail={}
    losses={}
    for model in MODELS:
        for method in methods:
            tag=model+"/"+method
            result=summaries[tag]={}
            failures=losses[tag]=[]
            whole=detail[tag]=[]
            for band in BANDS:
                rows=[]
                for c in CASES:
                    for s,x in data[c][band].items():
                        if not x["eligible"]:continue
                        cor=adjust(prior[c],model,s,method)
                        new=changed(x[model],cor)
                        ref=x[model]["rmse"]
                        old=x["prior"]["rmse"]
                        row=dict(case=c,site=s,score=new,prior=old,original=ref,
                                offset=cor,hold=x["hold"]["rmse"] if x["hold"] else None)
                        rows.append(row)
                        if new>1.05*ref:
                            failures.append([c,s,band,new/ref-1.])
                        if band=="whole":
                            whole.append([c,s,cor,new,ref,row["hold"]])
                if band=="whole":
                    assert len(rows)==233
                result[band] = {}
                for label,keys in (("all",None),("near",nearby),("held",excluded),
                                   ("near_held",nearby.intersection(excluded))):
                    selected=[v for v in rows if keys is None or v["site"] in keys]
                    result[band][label]=table(selected)
    assert summaries["prior/uncorrected"]["whole"]["all"]["hold"]==231
    assert summaries["prior/uncorrected"]["whole"]["all"]["beats"]==96
    assert abs(summaries["prior/uncorrected"]["whole"]["all"]["score"]-433.9251806554)<1.e-7
    for k in MODELS:
        used=read("discovery-"+("inertia-" if k=="rline" else "")+"transfer-summary")
        z=summaries[k+"/uncorrected"]["whole"]
        assert abs(z["all"]["score"]-used["all"][k]["rmse"])<1.e-7
        assert abs(z["near"]["score"]-used["neighborhood"]["whole"]["all"][k]["rmse"])<1.e-7
    save(prefix+"-station-checks",dict(columns=["case","station","offset","estimate","original","hold"],
        loss_columns=["case","station","band","increase_fraction"],whole=detail,losses=losses))
    save(prefix+"-regional",summaries)
    return summaries


def competitor(inputs,methods=METHODS,prefix='salt'):
    a,b=[read("discovery-"+k+"-competitor") for k in ("transfer","inertia-transfer")]
    summary={}
    for model in MODELS:
        z=b if model=="rline" else a
        for method in methods:
            tag=model+"/"+method
            check=summary[tag]={}
            for band in z["stats"]:
                rows=[]
                for c,x in z["pairs"].items():
                    for name,row in x[band].items():
                        if not row["aligned"]:
                            # The original QUAL pairing excludes its misaligned station.
                            continue
                        assert row["n"]>=24
                        offset=adjust(inputs[c],model,name,method)
                        new=changed(row[model],offset)
                        rows.append([c,name,row["n"],offset,new,row["qual"]["rmse"]])
                means=np.mean([r[4] for r in rows])
                wins=sum(q[4]<q[5] for q in rows)
                if method=="uncorrected":
                    old=z["stats"][band][model]
                    assert wins==old["wins"] and abs(means-old["mean_rmse"][model])<1.e-7
                if band=="whole":assert len(rows)==21
                check[band]=dict(n=len(rows),mean=means,wins=wins,
                             applied=sum(row[3]!=0. for row in rows),
                             qual=np.mean([r[5] for r in rows]),pairs=rows)
    save(prefix+"-qual",dict(columns=["case","site","n","offset","trial","qual"],arms=summary))
    return summary


def main():
    data,near,excluded,flow=inputs()
    # Freeze each set of inputs before reading outcome summaries for that date.
    registered={c:prior_offsets(c,near,excluded,data,flow) for c in CASES}
    save("salt-starts",dict(near=sorted(near),excluded=sorted(excluded),inputs=registered))
    site_reconstruction(data,near)
    scores=regional(data,registered,near,excluded)
    comp=competitor(registered)
    decision={}
    for key,d in scores.items():
        m=key.split("/")[0]
        xo=d["whole"]
        nearby=xo["near"]
        local=nearby["applied"]>0 and 2*nearby["gains"]>=nearby["applied"]
        x=comp[key]["whole"]
        ref=comp[m+"/uncorrected"]["whole"]
        original=scores[m+"/uncorrected"]["whole"]
        full=xo["all"]
        failures=sum(b["all"]["veto"] for b in d.values())
        passed=(local and nearby["score"]<original["near"]["score"] and full["score"]<original["all"]["score"]
                 and failures==0 and full["beats"]>=original["all"]["beats"]
                 and x["wins"]>=ref["wins"] and x["mean"]<=ref["mean"]+1.e-10)
        decision[key]=dict(near=nearby["score"],overall=full["score"],beats=full["beats"],
                           new_losses=failures,original_site_losses=sum(b["all"]["vs_prior_veto"] for b in d.values()),
                           matched=x["wins"],matched_mean=x["mean"],passes=passed)
        print(key,round(nearby["score"],3),round(full["score"],3),full["beats"],failures,x["wins"],passed)
    save("salt-decision",decision)


if __name__=="__main__":
    main()
