"""Unweighted paired checks for measured DBI to observed DBD without selecting a fit."""
import sys
import numpy as np

from discovery_arm import read,sha,HERE,CONFIG,BANDS,CASES,save,choices


def select(model):
    group=model.split("_")[0]
    if group not in ("all","pair"):return "common"
    if "_two_" in model:return "chain"
    return "west"


def references(model):
    group=model.split("_")[0]
    tests=["archive"]
    if group in ("all","pair"):
        tests.append(group+"_static")
        if "_two_" in model:
            key="1" if model.endswith("_inner") else model.split("_")[-1]
            tests.extend([group+"_mouth_"+key,group+"_plug_"+key])
    if group in ("open","total"):tests.append(group)
    return list(dict.fromkeys(tests))


def summarize(rows,key):
    seq=[q[key] for q in rows]
    avg=lambda name:float(np.mean([q[name] for q in seq]))
    return dict(rmse=avg("rmse"),mae=avg("mae"),ratio=avg("ratio"),m2=avg("amplitude"),
        target_ratio=avg("measured_ratio"),signed_lag=avg("lag"),
        phase=float(np.median([abs(q["lag"]) for q in seq])),
        amp=float(np.median([abs(q["amplitude"]-q["measured_amplitude"]) for q in seq])),
        bias=avg("bias"),raw=avg("raw"),inlet_lag=avg("inlet_lag"),
        front_rmse=float(np.mean([q["front"]["rmse"] for q in seq])) if "front" in seq[0] else None)


def paired(grades):
    summaries={}
    pairs={}
    for key in [*CONFIG,*[b for b in BANDS if b!="whole"]]:
        band,tag=("whole",key) if key in CONFIG else (key,"primary")
        selected={c:v[band]["items"][tag] for c,v in grades.items() if v[band]["usable"]}
        if not selected:continue
        rows=list(selected.values())
        assert set(selected)==set(grades)
        summaries[key]={name:summarize(rows,name) for name in rows[0]}
        for name in rows[0]:
            tests=pairs.setdefault(name,{})
            for ref in references(name):
                diffs=[q[ref]["rmse"]-q[name]["rmse"] for q in rows]
                a=summaries[key][name]
                b=summaries[key][ref]
                loss=max(100.*(q[name]["rmse"]/q[ref]["rmse"]-1.) for q in rows)
                r=dict(gain=b["rmse"]-a["rmse"],max_loss_pct=loss,
                    wins=sum(v>0. for v in diffs),
                    transfer_wins=sum(v>0. and c!="oct03" for c,v in zip(selected,diffs)))
                identical=ref=="archive" or ref.endswith("_static") or ref in ("open","total")
                if identical:
                    measure="without_peak" if ref=="archive" else "without_peak_static"
                    r["trimmed_gain"]=float(np.mean([q[name][measure]["gain"] for q in rows]))
                if key=="primary":
                    r["main"]=bool(a["rmse"]<=.99*b["rmse"] and a["mae"]<b["mae"] and
                        a["phase"]<b["phase"] and a["amp"]<b["amp"] and
                        r["wins"]>len(rows)/2 and r["transfer_wins"]>(len(rows)-1)/2)
                tests.setdefault(ref,{})[key]=r
    assert "five" not in summaries
    return summaries,pairs


def numerical(data):
    x=list(data.values())
    q=[m for s in x for m in s.values()]
    failures=[c+" "+k for c,v in data.items() for k,r in v.items() if not r["valid"]]
    worst=lambda key:max(r[key] for r in q)
    rms=max(r["fine"]["rms_mm"] for r in x)
    return dict(valid=not failures and rms<=1.,disqualified=failures,step_mm=rms,
          coarse_mm=max(r["coarse"]["rms_mm"] for r in x),
          work=worst("relative_work"),mass=max(worst(k) for k in ("relative_global","relative_front","relative_rear")),
          drive=worst("peak_head_equation"),peak_q=worst("peak_flow"),
          min_water=min(r["minimum_volume"] for r in q),
          closures=sum(r["primary"]["closures"] for r in x),coast=sum(r["primary"]["coasting"] for r in x))


def run(*cases):
    _,layout=choices()
    grades={}
    logs={}
    files={}
    for c in (cases or CASES):
        path="discovery-arm-"+c
        scores=read(path+"-scores.json")
        assert scores["layout"]["variants"]==layout["variants"]
        grades[c]=scores["bands"]
        logs[c]=read(path+"-meters.json")
        files[c]={k:sha(HERE/(path+"-"+k+".json")) for k in ("scores","meters")}
    summaries,pairs=paired(grades)
    result={}
    for k,tests in pairs.items():
        budget=numerical({c:v["records"][k] for c,v in logs.items()})
        ds={}
        for ref,d in tests.items():
            primary=d["primary"]
            veto=any(d[b]["max_loss_pct"]>5. for b in ("primary","after_start","week2"))
            stress=[j for j,q in d.items() if q["gain"]<=0.]
            trimmed=primary.get("trimmed_gain",float("nan"))
            ds[ref]=dict(main=primary["main"],veto=veto,reversed=stress,
                gain=primary["gain"],wins=primary["wins"],later=primary["transfer_wins"],
                without_peak=bool(trimmed>0.) if np.isfinite(trimmed) else None,
                passes=bool(primary["main"] and not veto and not stress and
                    (not np.isfinite(trimmed) or trimmed>0.)))
        result[k]=dict(budget=budget,tests=ds,
                  meets=bool(not cases and budget["valid"] and all(q["passes"] for q in ds.values())))
    key="discovery-arm"+("-trial" if cases else "")
    save(key+"-aggregate.json",summaries)
    save(key+"-comparisons.json",pairs)
    save(key+"-decisions.json",dict(files=files,cases=list(grades),results=result))
    print("numeric",sum(v["budget"]["valid"] for v in result.values()),"of",len(result),
         "meet", [k for k,v in result.items() if v["meets"]])


if __name__=="__main__":run(*sys.argv[1:])
