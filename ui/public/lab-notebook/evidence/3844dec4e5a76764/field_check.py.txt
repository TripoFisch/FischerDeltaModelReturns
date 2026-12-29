"""Forward validation of the old pump records by outlet, no 2026 measurements."""
import csv
from collections import defaultdict
from datetime import date
from statistics import mean,median
from math import sqrt
import json
from pathlib import Path
import os

ROOT=Path(os.environ.get("VAL",Path(__file__).resolve().parent.parent))
HERE=Path(__file__).resolve().parent


def center(train):
    years=defaultdict(list)
    for t,x in train:
        years[t.year].append(x)
    if len(years)<4 or len(train)<10:return None
    return median(median(r) for r in years.values())


def stats(rows):
    if not rows:return dict(n=0)
    report=dict(n=len(rows),sites=len({r["node"] for r in rows}),
                years=sorted({r["year"] for r in rows}),periods=len({(r["year"],r["node"]) for r in rows}),
                outside=sum(r["outside"] for r in rows),seasonal_support=sum(r["local"] for r in rows))
    for method in ("annual","season","hold"):
        diff=[r[method] for r in rows]
        report[method]=dict(mae=mean(map(abs,diff)),rmse=sqrt(mean(v*v for v in diff)),bias=mean(diff))
    return report


def main():
    sites=json.loads((HERE/"support.json").read_bytes())["matched"]
    rows=defaultdict(lambda:defaultdict(list))
    with (ROOT/"land_drains/measured.csv").open() as f:
        for r in csv.DictReader(f):
            if not "1985"<=r["date"][:4]<"2004":continue
            t=date.fromisoformat(r["date"][:10])
            k=r["station_number"]
            v=float(r["ec_us_cm"])
            if k in sites and v>0:
                rows[sites[k]["node"]][t].append(v)
    details={}
    scored=[]
    for node,samples in sorted(rows.items()):
        obs=sorted((t,median(x)) for t,x in samples.items())
        for year in sorted({t.year for t,_ in obs}):
            prev=[(t,x) for t,x in obs if t.year<year]
            value=center(prev)
            if value is None:continue
            checks=[]
            last=prev[-1][1]
            low=min(z for _,z in prev)
            high=max(z for _,z in prev)
            for t,z in obs:
                if t.year!=year:continue
                season=center([(s,x) for s,x in prev if (s.month-t.month)%12 in (11,0,1)])
                checks.append(dict(node=node,year=year,local=season is not None,outside=not low<=z<=high,
                     annual=value-z,season=(value if season is None else season)-z,hold=last-z))
            scored.extend(checks)
            details[node+"-"+str(year)]=stats(checks)
    combined=dict(overall=stats(scored),jones=stats([r for r in scored if r["node"] in ("121","115")]),
                  other=stats([r for r in scored if r["node"] not in ("121","115")]))
    print(combined)
    (HERE/"field-check.json").write_text(json.dumps(dict(panel=combined,years=details),
                     ensure_ascii=True,allow_nan=False,separators=(",",":"))+"\n")


if __name__=="__main__":main()
