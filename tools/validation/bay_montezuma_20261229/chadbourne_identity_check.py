"""Reduce coupled, tracer-only and isolated reach identity checks."""
import json
from marsh import MC,HERE,sha,save


def read(name):
    return json.loads((HERE/name).read_bytes())


def inspect(c):
    out={}
    for arm in ("icurr","itwin","iswitch","jsame","jexact","jjoin","j32",
            *(("ihalf","itiny","itight","itight2","jzero","jflip","jhalf","jsplit") if c=="oct03" else ())):
        p=c+"-"+arm+"-trace.json"
        row=read(p)
        assert row["valid"] and row["forecast"]==sha(MC/(c+"-"+arm+".npz"))
        assert row["minimum"]>=0 and row["ledger"]["closure_relative"]<=1.e-6
        info=out[arm]=dict(source=sha(HERE/p),ec=row["ec_peak"],strict=row["strict"],
             paired=row.get("relative_to"),retry=len(row.get("subdivided",[])))
        if arm.startswith("i"):
            assert row["prescribed_equal"] and max(row["continuity"],row["transport"])<=1.e-6
            info.update(level=row["level_peak"],water=row["continuity"],salt=row["transport"])
        else:
            assert max(row["salt"],row["warm_salt"])<=1.e-6
        if "differences" in row:
            data=row["differences"]
            info.update(flow=data["reach_flow"]["relative"],tom=data["tp_flow"]["relative"],
                  warm=data["warm"]["delta"],terminal=data["warm"]["node"])
        if "level" in info and "flow" in info:
            info.update(identity=info["ec"]<=.1 and info["level"]<=.0001 and
                        max(info["flow"],info["tom"])<=.0001)
        print(c,arm,"%.6g"%info["ec"],"%.4g"%info.get("level",0),
            "%.3g"%info.get("flow",0),info["retry"],info.get("identity"))
    isolated=c+"-ichan.json"
    peaks=[]
    missed=[]
    tests=read(isolated)["outcome"]
    for key,row in tests.items():
        for form in ("direct","switched","half","dummy"):
            if "error" in row or "error" in row[form]:
                missed.append([key,form])
                continue
            trial=row[form]
            assert trial["check"]["continuity"]<=1.e-6 and trial["check"]["low"]>0.
            peaks.append([trial["flow"]["peak_fraction"],trial["water"]["peak_fraction"]])
    print(c,"isolated",len(peaks),max(v[0] for v in peaks),max(v[1] for v in peaks))
    return dict(cases=out,isolated=dict(source=sha(HERE/isolated),valid=len(peaks),
                failures=missed,max_flow=max(v[0] for v in peaks),max_volume=max(v[1] for v in peaks)))


if __name__=="__main__":
    save("chadbourne-identity.json",{c:inspect(c) for c in ("oct03","aug19","nov02")})
