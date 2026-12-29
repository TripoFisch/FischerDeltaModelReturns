"""Aggregate compact MSE components. Every unsupported arrival is retained."""
import math


def combine(rows):
    m=sum(x["n"] for x in rows)
    if not m:
        return dict(n=0)
    def total(key):
        return sum(x[key] for x in rows)
    a,b=total("shared"),total("difference")
    low,high=total("shared_low"),total("difference_high")
    assert 0<=low<=a+1.e-8 and high+1.e-8>=b
    return dict(n=m,pooled_rms=math.sqrt((a+b)/m),contrast_rms=2.*math.sqrt(b/m),
                fraction=a/(a+b),bound=low/(low+high),
                observed=math.sqrt(total("observed")/m),modeled=math.sqrt(total("modeled")/m))


def summarize(data):
    same={}
    for name in ("DGL_GLE","ORX_DGL","GLE_GLC"):
        same[name]=combine([q["same"][name] for q in data])
    counts={k:sum(q["counts"].get(k,0) for q in data)
            for k in ("missing_pair","unsupported_motion","missing_departure","used")}
    assert sum(counts.values())==sum(x["total"] for x in data)
    assert counts["used"]+counts["missing_departure"]+counts["unsupported_motion"]==same["DGL_GLE"]["n"]
    paths={}
    entries=[(k,v) for q in data for k,v in q["groups"].items()]
    for label in ("all","alone","competing","toward_DGL","toward_GLE"):
        rows=[row for key,row in entries if label=="all" or label in key]
        n=sum(row["n"] for row in rows)
        if n==0:
            paths[label]=dict(n=0)
            continue
        contrasts={heading:combine([row["contrast"][heading] for row in rows])
                   for heading in ("same","prior","next","faster_prior","faster_next")}
        assert all(g["n"]==n for g in contrasts.values())
        times=[sum(row["seconds"][j] for row in rows)/(3600*n) for j in (0,1)]
        arrivals=[sum(row["share"][j] for row in rows)/n for j in (0,1)]
        assert 0.<times[1]<=times[0] and 0<=min(arrivals)<=max(arrivals)<=1
        paths[label]=dict(n=n,hours=times,other=arrivals,comparisons=contrasts)
    for a,b in [("alone","competing"),("toward_DGL","toward_GLE")]:
        assert paths[a]["n"]+paths[b]["n"]==paths["all"]["n"]==counts["used"]
    return dict(same=same,counts=counts,paths=paths)


def assemble(crossing,records):
    assert set(crossing)==set(records)
    for c,summary in crossing.items():
        reference=records[c]["control"]
        assert summary["inputs"]=={s:reference[s] for s in ("water","observed","base","times")}
        assert summary["total"]==(1328 if c=="nov19" else 1344)
        for pair,row in summary["same"].items():
            a,b=pair.split("_")
            support=[reference["bands"]["whole"][s]["n"] for s in (a,b)]
            assert max(0,sum(support)-summary["total"])<=row["n"]<=min(support)
    return dict(pooled=summarize(list(crossing.values())),
                cases={case:summarize([values]) for case,values in crossing.items()})
