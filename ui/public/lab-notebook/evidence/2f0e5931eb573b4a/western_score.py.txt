"""Dated blind results at Sunrise Club and Cygnus–Cordelia without changing accepted settings."""
from collections import Counter
import json
import re

import numpy as np
from fdmr_adapters.cdec import to_utc
from fdmr_plugins.dsm2.driver import DATUM
from marsh import HERE, CASES, MC, clock, save, sha
from gate_clock import lag
from beldon_check import array,screened,sensitivity,shared,TIMES
from fetch_western_holdout import FOLDER, SITES, verify
from western_freeze import ARMS, POSITIONS


def stage(records,site,t,step):
    rows=[r for r in records if r["stationId"]==site and r["SENSOR_NUM"]==1]
    counts=Counter(to_utc(r["date"]) for r in rows)
    good={}
    drop=Counter()
    for r in rows:
        moment=to_utc(r["date"])
        if moment<t[0] or moment>t[-1]:drop["outside"]+=1
        elif counts[moment]!=1:drop["duplicate"]+=1
        elif (moment-t[0])%step:drop["offgrid"]+=1
        elif r["obsDate"]!=r["date"]:drop["clock"]+=1
        elif r["units"]!="FEET":drop["unit"]+=1
        elif (r["dataFlag"] or "").strip():drop["flag"]+=1
        elif r["value"] is None or abs(r["value"])>=20:drop["range"]+=1
        else:good[moment]=float(r["value"])
    return array(good.items(),t),dict(rows=len(rows),missing=sum(i not in counts for i in range(t[0],t[-1]+1,step)),
            good=len(good),discarded=dict(drop))


def observations(c,site,t,logs):
    issue,end=clock(c)
    evidence={}
    records={}
    # Archive starts at issue. A last-observation comparison requires the
    # issue stamp itself since no earlier outside record was requested.
    for freq,step in (("E",900),("H",3600)):
        source=FOLDER/(c+"-check-"+freq+".json")
        assert logs["hashes"][source.name]==sha(source)
        data=json.loads(source.read_bytes())
        q=[r for r in data if r["SENSOR_NUM"]==100]
        original,filtered,quality=screened(q,issue,end,step,False,site)
        heights,qc=stage(data,site,np.r_[issue,t],step)
        evidence[freq]=dict(ec=quality,stage=qc)
        prior=[intake.value for intake in original if intake.t==issue]
        records[freq]=dict(ec=array(filtered,t),raw=array(original,t),stage=heights[1:],
                           hold=prior[0] if prior else np.nan)
    evidence["overlap"]={n:shared(records["E"][n],records["H"][n]) for n in ("ec","stage")}
    return records,evidence


def hydraulic(t,y,z,ref,pred):
    ok=np.isfinite(y+ref)
    data=dict(n=ok.sum())
    if ok.sum()<24:return data
    gap=z[ok]-y[ok]
    data.update(raw_ft=np.sqrt(np.mean(gap*gap)),demeaned_ft=gap.std(),bias_ft=gap.mean())
    if ok.sum()>=400:
        obs=lag(t[ok],ref[ok],y[ok])["minutes"]
        own=lag(t[ok],pred[ok],z[ok])["minutes"]
        data.update(measured_lag=obs,predicted_lag=own,error_minutes=own-obs)
    return data


def evaluate(c,logs):
    start,end=clock(c)
    t=np.arange(start+900,end+1,900)
    h=(t-start)/3600
    model={}
    levels={}
    for a in ARMS:
        with np.load(FOLDER/(c+"-"+a+"-frozen.npz")) as z:
            np.testing.assert_array_equal(t,z["t"])
            model[a]=z["ec"]
            levels[a]=z["own"]
            if a=="base":levels["hydro"]=z["dsm2"]
    with np.load(MC/(c+"-checked.npz")) as f:
        np.testing.assert_array_equal(f["t"][1:],t)
        ref=f["CSE1"][1:]
    chemistry,water,support={},{},{}
    for i,site in enumerate(SITES):
        info,details=observations(c,site,t,logs)
        source=MC/(site+"-card.html")
        assert sha(source)==json.loads((HERE/"west-gauge-map.json").read_bytes())[site]["source"]["sha256"]
        text=" ".join(re.sub(r"<[^>]*>"," ",source.read_bytes().decode(errors="replace")).split())
        assert "0.0' NAVD 88" in text and DATUM=="NAVD88"
        details["datum"]="CDEC card, zero at NAVD 88"
        support[site]=details
        for n,p in enumerate(POSITIONS):
            j=2*i+n
            for dur,values in info.items():
                ec=chemistry.setdefault(p,{}).setdefault(site,{})
                for key,field in ((dur,"ec"),(dur+"_raw","raw")):
                    series=ec[key]={}
                    predictions={a:v[:,j] for a,v in model.items()}
                    predictions["last"]=np.full(t.shape,values["hold"])
                    for band,(lo,hi) in TIMES.items():
                        mask=(h>lo)&(h<=hi)
                        series[band]={a:sensitivity(values[field],x,predictions["base"],mask)
                                      for a,x in predictions.items()}
                survey=water.setdefault(p,{}).setdefault(site,{})
                survey[dur]={a:hydraulic(t,values["stage"],values2[:,j],ref,values2[:,-1])
                             for a,values2 in levels.items()}
    return support,chemistry,water


def stage_only(level,p):
    # Stage support may exceed conductivity support. Keep the comparator
    # independent of whether any salt records arrived on the same dates.
    out={}
    for a in ARMS:
        rows=[]
        counts=Counter()
        for c in CASES:
            for s in SITES:
                value=level[c][p][s]["E"]
                one,two=value[a],value["hydro"]
                if "error_minutes" not in one or "error_minutes" not in two:
                    continue
                assert one["n"]==two["n"] and one["n"]>=400
                counts[s]+=1
                rows.append((one,two))
        summary=out[a]=dict(n=len(rows),counts={s:counts[s] for s in SITES},hydro_advantage=False)
        if not rows:continue
        for f in ("demeaned_ft","raw_ft","error_minutes"):
            x=np.array([abs(k[f]) for k,v in rows])
            y=np.array([abs(v[f]) for k,v in rows])
            summary[f]=dict(sturgeon=x.mean(),dsm2=y.mean(),wins=(x<y-1e-8).sum(),
                            losses=(y<x-1e-8).sum(),ties=(np.abs(x-y)<=1e-8).sum())
        q=summary["demeaned_ft"]
        summary["hydro_advantage"]=min(summary["counts"].values())>=4 and q["wins"]>len(rows)/2 and q["sturgeon"]<q["dsm2"]
    return out


def overall(chemistry,level,p):
    by_arm={}
    entries=[(c,s) for c in CASES for s in SITES]
    for a in ARMS:
        pairs={}
        for c,s in entries:
            ec=chemistry[c][p][s]["E"]["whole"]
            st=level[c][p][s]["E"]
            if "rmse" not in ec[a] or "error_minutes" not in st[a]:continue
            pairs[(c,s)]=dict(ec=ec[a]["rmse"],q=st[a]["demeaned_ft"],ecearly=ec["base"]["rmse"],
                qearly=st["base"]["demeaned_ft"],phase=abs(st[a]["error_minutes"]),
                hydro=st["hydro"]["demeaned_ft"],hydrophase=abs(st["hydro"]["error_minutes"]),
                raw=st[a]["raw_ft"],hydroraw=st["hydro"]["raw_ft"])
        summary=by_arm[a]=dict(n=len(pairs),counts={s:sum(y==s for _,y in pairs) for s in SITES})
        if not pairs:
            continue
        r=list(pairs.values())
        means={k:np.mean([row[k] for row in r]) for k in r[0]}
        both=sum(x["ec"]<x["ecearly"] and x["q"]<x["qearly"] for x in r)
        against=sum(x["q"]<x["hydro"]-1e-8 for x in r)
        losses=sum(x["q"]>x["hydro"]+1e-8 for x in r)
        ok=min(summary["counts"].values())>=4
        penalty={}
        for site in SITES:
            u=[x for (c,s),x in pairs.items() if s==site]
            if u:
                penalty[site]=np.mean([x["ec"] for x in u])/np.mean([x["ecearly"] for x in u])-1
        improved=means["ec"]<means["ecearly"] and means["q"]<means["qearly"]
        summary.update(means=means,joint_improvements=both,site_relative_errors=penalty,
                       hydro_wins=against,hydro_losses=losses,hydro_ties=len(r)-against-losses,
                       successful=ok and improved and both>len(r)/2 and max(penalty.values())<=.05,
                       hydro_advantage=ok and means["q"]<means["hydro"] and against>len(r)/2)
    return by_arm


def bands(data):
    out={}
    for p in POSITIONS:
        for dur in ("E","H","E_raw","H_raw"):
            for k in TIMES:
                samples=[data[c][p][s][dur][k] for c in CASES for s in SITES]
                for a in (*ARMS,"last"):
                    present=[x for x in samples if "rmse" in x[a]]
                    record=out.setdefault(p,{}).setdefault(dur,{}).setdefault(k,{})
                    row=record[a]=dict(n=len(present))
                    if not present:continue
                    for key in ("rmse","mae","bias","minus_largest_rmse"):
                        row[key]=np.mean([x[a][key] for x in present])
                    row.update(pairs=sum(x[a]["n"] for x in present),
                               control=np.mean([x["base"]["rmse"] for x in present]),
                               wins=sum(x[a]["rmse"]<x["base"]["rmse"]-1e-8 for x in present),
                               robust=sum(max(x[a]["comparison_delta"])<-1e-8 for x in present),
                               can_hold=sum("rmse" in x["last"] for x in present),
                               beats_hold=sum(x[a]["rmse"]<x["last"]["rmse"] for x in present if "rmse" in x["last"]))
    return out


def main():
    logs=json.loads((FOLDER/"verification.json").read_bytes())
    assert logs["frozen"]==verify()
    water={}
    solute={}
    support={}
    for c in CASES:
        support[c],solute[c],water[c]=evaluate(c,logs)
    save("western-observation.json",dict(log=logs,support=support))
    save("western-stage.json",water)
    save("western-ec.json",solute)
    score={p:overall(solute,water,p) for p in POSITIONS}
    stage_summary={p:stage_only(water,p) for p in POSITIONS}
    tests={a:dict(successful=all(score[p][a].get("successful",False) for p in POSITIONS),
                  hydro_advantage=all(stage_summary[p][a]["hydro_advantage"] for p in POSITIONS)) for a in ARMS}
    save("western-summary.json",dict(primary=score,tests=tests,stage=stage_summary,conductivity=bands(solute)))
    print(score["agency"],tests)


if __name__=="__main__":
    main()
