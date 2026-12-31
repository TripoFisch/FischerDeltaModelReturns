"""Make signed, matched errors and the off-target cost explicit without mixing units."""
from pathlib import Path
import csv
import sys

from gate_check import write

PERIODS = ("prior","later","six")


def rows(source,filename):
    with (source/filename).open() as f:
        return list(csv.DictReader(f))


def comparisons(data):
    summary = {(r["period"],r["location"],r["station"],r["field"],r["method"]):r for r in data}
    for key,r in summary.items():
        period,place,site,item,model = key
        if model in ("base","dsm"):
            continue
        control = "paired" if model=="coupled" else "plain"
        references = (control,"base","dsm")+(("mapped",) if model in ("paired","coupled") else ())
        for name in dict.fromkeys(references):
            if name==model:
                continue
            other = summary.get((*key[:-1],name))
            if other is None:
                continue
            assert other["n"]==r["n"] and other["starts"]==r["starts"]
            error,reference = float(r["rmse"]),float(other["rmse"])
            delta = error-reference
            yield dict(period=period,location=place,station=site,field=item,model=model,comparison=name,
                       n=int(r["n"]),rmse=error,other_rmse=reference,difference=delta,
                       percent=100*delta/reference if reference>0. else None,
                       extra_sign_errors=(int(r["opposed"])-int(other["opposed"])) if r["opposed"] else None)


def summarize(records):
    for period in PERIODS:
        for field in ("discharge","stage"):
            choices = [r for r in records if r["period"]==period and r["location"]=="cdec" and r["field"]==field]
            for model,other in sorted({(r["model"],r["comparison"]) for r in choices}):
                local = [r for r in choices if r["model"]==model and r["comparison"]==other]
                assert len({r["station"] for r in local})==len(local)
                losses = [r for r in local if r["difference"]>0.]
                wins = [r for r in local if r["difference"]<0.]
                worst = max(losses,key=lambda v:v["difference"]) if losses else None
                count = sum(r["n"] for r in local)
                sse = sum(r["n"]*r["rmse"]**2 for r in local)
                ref = sum(r["n"]*r["other_rmse"]**2 for r in local)
                yield dict(period=period,field=field,model=model,comparison=other,stations=len(local),n=count,
                           wins=len(wins),losses=len(losses),ties=len(local)-len(wins)-len(losses),
                           pooled_rmse=(sse/count)**.5,other_rmse=(ref/count)**.5,
                           worst_site=worst["station"] if worst else None,
                           worst_delta=worst["difference"] if worst else None)


def main(source):
    ranks = list(comparisons(rows(source,"pooled.csv")))
    write(source/"margins.csv",ranks)
    write(source/"network.csv",list(summarize(ranks)))


if __name__=="__main__":
    main(Path(sys.argv[1]))
