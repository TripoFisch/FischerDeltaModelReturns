"""Historical three-anchor surface proxy. Exclude unpaired times and unsupported leads."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import statistics
import tomllib

import numpy as np

from fdmr_runner import isohaline
import match
import align

HERE = Path(__file__).resolve().parent
AXIS = HERE.parents[2]/"regions/sf-bay-delta/overlays.toml"
STATIONS = ("MAL", "CLL", "EMM")


def summary(rows):
    result = dict(n=len(rows), with_hold=sum("last" in r for r in rows))
    common = [r for r in rows if all(r[m]["km"] is not None for m in ("observed","promoted","dsm2"))]
    result["common_crossings"] = len(common)
    for m in ("observed","promoted","dsm2","last"):
        cases = [r for r in rows if m in r]
        a = dict(reaches=dict(Counter(r[m]["reach"] for r in cases)),
                 reversals=sum(r[m]["reversed"] for r in cases))
        if m!="observed":
            a.update(correct=sum(r[m]["reach"]==r["observed"]["reach"] for r in cases),
                     false=sum(r[m]["km"] is not None and r["observed"]["km"] is None for r in cases),
                     missed=sum(r[m]["km"] is None and r["observed"]["km"] is not None for r in cases))
            paired = [r for r in common if m in r and r[m]["km"] is not None]
            if paired:
                a["mae_km"] = statistics.mean(abs(r[m]["km"]-r["observed"]["km"]) for r in paired)
        result[m] = a
    return result


def run(adjust):
    spec = next(r for r in tomllib.loads(AXIS.read_text("utf8"))["isohalines"] if r["id"]=="x2")
    anchors = {a["site"]:a["km"] for a in spec["anchors"]}
    km = np.array([anchors[s] for s in STATIONS])
    assert list(km)==[74,81,92] and spec["threshold"]==2640
    data,digest = match.load()
    out = dict(source=digest, inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (Path(__file__),Path(match.__file__),Path(align.__file__),Path(isohaline.__file__),AXIS)}, cohorts={})
    all_cases = []
    for label, group in data.items():
        index = {}
        for site in STATIONS:
            before, after, _ = align.pair(group[site])
            for r in (after if adjust else before):
                if abs(r["reading"]-r["target"])>900:
                    continue
                key = (r["issue"],r["published"],r["lead"],r["target"])
                assert site not in index.get(key,{})
                index.setdefault(key,{})[site] = r
        starts = sorted({k[0] for k in index})
        cases = []
        support = []
        for issue in starts:
            for h in range(24,120,24):
                keys = sorted(k for k,v in index.items() if k[0]==issue and h<=k[2]<h+24 and len(v)==3)
                assert len({k[3] for k in keys})==len(keys)
                support.append([issue,h,len(keys)])
                if len(keys)<18:
                    continue
                row = dict(issue=issue,hour=h,n=len(keys),
                           offset_seconds=dict(Counter(str(index[k][s]["reading"]-k[3]) for k in keys for s in STATIONS)))
                for m in ("observed","promoted","dsm2","last"):
                    if any(index[k][s][m] is None for k in keys for s in STATIONS):
                        assert m=="last"
                        continue
                    values = np.array([statistics.mean(index[k][s][m] for k in keys) for s in STATIONS])
                    loc, reason = isohaline.crossing(km,values,spec["threshold"])
                    row[m] = dict(km=loc, means=values.tolist(), reversed=bool(np.any(np.diff(values)>0)),
                                  reach=reason or ("MAL-CLL" if loc<81 else "CLL-EMM"))
                cases.append(row)
        out["cohorts"][label] = dict(summary=summary(cases),days=cases,support=support)
        all_cases.extend(cases)
    out["all"] = summary(all_cases)
    out["leads"] = {str(h):summary([r for r in all_cases if r["hour"]==h]) for h in range(24,120,24)}
    return out


def evaluate():
    raw, adjusted = run(False), run(True)
    for label, cohort in raw["cohorts"].items():
        other = adjusted["cohorts"][label]
        assert cohort["support"] == other["support"]
        for a,b in zip(cohort["days"],other["days"],strict=True):
            assert a["observed"] == b["observed"] and a["offset_seconds"]==b["offset_seconds"]
    return dict(nominal=raw, aligned=adjusted)


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
