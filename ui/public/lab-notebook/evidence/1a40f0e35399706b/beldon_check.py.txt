"""Separate sensor-324 audit. Never put later measurements in a model input."""
from collections import Counter, namedtuple
from pathlib import Path
import csv
import json
import sys

import numpy as np
from fdmr_adapters import cdec
from marsh import CASES, HERE, MC, TR, clock, save, sha
import gate_scores as gs

Entry=namedtuple("Entry",("t","value"))
TIMES=dict(whole=(0,336),first5=(0,120),week2=(168,336),day14=(312,336))
REPLAY=("count","countpac","mode","modepac","physical","physicalpac","issuegate")
EXTENDED=("speed","head","both","planned","plannedpac","sections","bend","rim","north")


def screened(rows,issue,end,step,previous,site):
    records=[r for r in rows if r["stationId"]==site]
    times=Counter(cdec.to_utc(r["date"]) for r in records)
    failures=Counter()
    clean=[]
    units=Counter()
    for r in records:
        ts=cdec.to_utc(r["date"])
        units[r["units"]]+=1
        if ts<issue-previous*86400 or ts>end:
            failures["outside"]+=1
        elif ts%step!=0:
            failures["off_grid"]+=1
        elif times[ts]>1:
            failures["duplicate"]+=1
        elif r["date"]!=r["obsDate"]:
            failures["timestamp"]+=1
        elif r["units"] not in ("uS/cm","US/CM"):
            failures["unit"]+=1
        elif (r["dataFlag"] or "").strip():
            failures["flag"]+=1
        elif r["value"] is None or not 1<=r["value"]<=60000:
            failures["null_sentinel_range"]+=1
        else:
            clean.append(Entry(ts,float(r["value"])))
    raw=sorted(clean)
    final=cdec.screen(raw,1.,60000.,500.)
    meta=dict(returned=len(records),units=dict(units),discarded=dict(failures),
              spikes_removed=len(raw)-len(final),usable=sum(r.t>issue for r in final),
              absent_after_issue=sum(i not in times for i in range(issue+step,end+1,step)))
    return raw,final,meta


def names(c):
    with (HERE.parent/"bay_reaches_20261229/station-clocks.csv").open(newline="") as f:
        rows=[r for r in csv.DictReader(f) if r["case"]==c]
    labels=[r["name"] for r in rows]
    sites=[r["site"] for r in rows]
    assert len(sites)==len(set(sites))==43 and labels[sites.index("BDL")]==gs.BDL
    return labels,sites


def array(sequence,t):
    vals=dict(sequence)
    return np.array([vals.get(i,np.nan) for i in t])


def shared(a,b):
    keep=np.isfinite(a+b)
    d=dict(n=keep.sum())
    if d["n"]:
        e=a[keep]-b[keep]
        d.update(different=(e!=0).sum(),rmse=np.sqrt(np.mean(e*e)),bias=e.mean(),worst=np.abs(e).max())
    return d


def audit():
    info=json.loads((HERE/"audit.json").read_bytes())["gauges"]["BDL"]
    card=MC/"BDL.html"
    assert sha(card)==info["sha256"]
    raw_html=card.read_text(errors="replace")
    assert "SPECIFIC COND MICRO S @ 25C" in raw_html and "<b>324</b>" in raw_html
    out=dict(card=info,requests=json.loads((MC/"requests-324.json").read_bytes()),sha256={},cases={})
    _,ordinary=names("nov19")
    ordinary.remove("BDL")
    groups=[["BDL"]]+[ordinary[i:i+6] for i in range(0,len(ordinary),6)]
    for c in CASES:
        issue,end=clock(c)
        labels,sites=names(c)
        flags=json.loads((TR/(c+"-flags.json")).read_bytes())[gs.BDL]
        assert flags["site"]=="BDL" and flags["channel"]==517 and abs(flags["x"]-2400.6048)<.01
        with np.load(gs.PRIOR/(c+"-observed.npz")) as z:
            t=z["t"]
            obs=z["actual"]
            assert labels==z["names"].tolist() and not np.isfinite(obs[:,sites.index("BDL")]).any()
        np.testing.assert_array_equal(t,np.arange(issue+900,end+1,900))
        v=out["cases"][c]={}
        series={}
        for j,group in enumerate(groups):
            for freq,step in (("E",900),("H",3600)):
                file=MC/f"{c}-324-{j}-{freq}.json"
                out["sha256"][file.name]=sha(file)
                records=json.loads(file.read_bytes())
                assert all(r["stationId"] in group and r["SENSOR_NUM"]==324 and r["durCode"]==freq for r in records)
                for site in group:
                    raw,final,meta=screened(records,issue,end,step,j==0,site)
                    y=array(final,t)
                    meta["against_archive"]=shared(y,obs[:,sites.index(site)])
                    v.setdefault(site,{})[freq]=meta
                    if site=="BDL":
                        # No look-ahead. Apply the spike rule independently to the prefix.
                        prefix=cdec.screen([r for r in raw if r.t<=issue],1.,60000.,500.)
                        meta["last_age_s"]=int(issue-prefix[-1].t) if prefix else None
                        held=prefix[-1].value if prefix and issue-prefix[-1].t<=3600 else np.nan
                        series.update({freq:y,freq+"_raw":array(raw,t),freq+"_hold":held})
        v["BDL"]["hourly_match"]=shared(series["H"],series["E"])
        np.savez_compressed(MC/(c+"-verification-324.npz"),t=t,**series)
        print(c,{s:[r[f]["usable"] for f in "EH"] for s,r in v.items() if any(r[f]["usable"] for f in "EH")},
              v["BDL"]["hourly_match"])
    save("beldon-coverage.json",out)


def sensitivity(obs,model,base,mask):
    ok=mask&np.isfinite(obs+model+base)
    d=dict(n=ok.sum())
    if d["n"]<24:
        return d
    y,z,b=obs[ok],model[ok],base[ok]
    def rms(a):
        return np.sqrt(np.mean(a*a))
    influence=np.argmax(abs((y-z)**2-(y-b)**2))
    cut=np.arange(len(y))!=influence
    d.update(rmse=rms(z-y),mae=np.mean(abs(y-z)),bias=(z-y).mean(),modeled=z.mean(),measured=y.mean(),
             minus_largest_rmse=rms(np.delete(z-y,np.argmax(abs(z-y)))),minus_influential_rmse=rms((z-y)[cut]),
             comparison_delta=[rms(z-y*s)-rms(b-y*s) for s in (.97,1.,1.03)]+[rms((z-y)[cut])-rms((b-y)[cut])])
    return d


def evaluate(c,full):
    with np.load(MC/(c+"-verification-324.npz")) as v:
        y={s:v[s] for s in v.files}
    t=y["t"]
    j=names(c)[1].index("BDL")
    arms=["base",*REPLAY]
    if full:
        for a in EXTENDED:
            # Full-open triggers or unrelated summer schedules are exact aliases.
            if a in ("speed","head","both") and c in ("oct03","oct18"):
                gs.ALIASES[c][a]=gs.actual(c,"issuegate")
            if a.startswith("planned") and c!="aug19":
                gs.ALIASES[c][a]=gs.actual(c,"issuegate")
            key=c+"-"+gs.actual(c,a)
            if (MC/(key+".npz")).is_file() and (HERE/(key+"-trace.json")).is_file():
                arms.append(a)
    models={}
    for a in arms:
        with gs.get(c,a) as z:
            np.testing.assert_array_equal(t,z["t"])
            models[a]=z["y"][:,j]
            assert np.isfinite(models[a]).all()
    hour=(t-clock(c)[0])/3600
    result={}
    for key in ("E","E_raw","H","H_raw"):
        checks=result[key]={}
        last=y[key[0]+"_hold"]
        trials={**models,"last":np.full(len(t),last)}
        for band,(lo,hi) in TIMES.items():
            checks[band]={k:sensitivity(y[key],x,models["base"],(hour>lo)&(hour<=hi)) for k,x in trials.items()}
    return result


def score(full):
    gs.ALIASES.update(gs.identity())
    results={c:evaluate(c,full) for c in CASES}
    summary={}
    for freq in ("E","E_raw","H","H_raw"):
        bands=summary[freq]={}
        for band in TIMES:
            values=bands[band]={}
            methods=sorted(set.union(*(set(results[c][freq][band]) for c in CASES)))
            for n in methods:
                paired=[c for c in CASES if "rmse" in results[c][freq][band].get(n,{})]
                if not paired:
                    continue
                rows=[results[c][freq][band][n] for c in paired]
                controls=[results[c][freq][band]["base"] for c in paired]
                values[n]=dict(cases=paired,pairs=sum(x["n"] for x in rows),
                               mean_rmse=np.mean([x["rmse"] for x in rows]),reference=np.mean([b["rmse"] for b in controls]),
                               mean_mae=np.mean([x["mae"] for x in rows]),mean_bias=np.mean([x["bias"] for x in rows]),
                               wins=sum(x["rmse"]<b["rmse"]-1e-8 for x,b in zip(rows,controls,strict=True)),
                               robust=sum(max(x["comparison_delta"])<-1e-8 for x in rows))
    for c in CASES:
        row=results[c]["E"]["whole"]
        print(c,row["base"]["n"],{k:round(float(x["rmse"]),1) for k,x in row.items() if "rmse" in x})
    suffix="all" if full else "control"
    save("beldon-"+suffix+".json",results)
    save("beldon-"+suffix+"-summary.json",summary)


if __name__=="__main__":
    if sys.argv[1]=="audit":
        audit()
    else:
        score(sys.argv[1]=="all")
