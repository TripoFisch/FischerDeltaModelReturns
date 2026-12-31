"""Reconstruct controls and final branch decisions from released aggregate evidence."""
from pathlib import Path

from grade_shape import comparison,decision,omitting,pooled,verify_records,read,rows
from grade_shape import ARMS
from shape_histories import NAMES,CONTROL,DAYS
from verify_projection import match

HERE = Path(__file__).resolve().parent


def typed(file):
    for row in rows(file):
        for k,x in row.items():
            if k in ("start","station","field","mask","axis","period","location","method"):
                continue
            if not x:
                row[k] = None
            elif k in ("opposed","n","strong"):
                row[k] = int(x)
            elif k=="supported":
                row[k] = x=="True"
            else:
                row[k] = float(x)
        yield row


def verify():
    data = read(HERE/"receipt.json")
    methods = verify_records(data["details"])
    assert methods==data["eligible"]
    prior = {(r["period"],r["location"],r["field"],r["method"],r["station"]):r
             for r in rows(CONTROL/"pooled.csv")}
    starts = list(typed(HERE/"starts.csv"))
    waves = list(typed(HERE/"waves.csv"))
    combined = list(pooled(starts))
    for r in combined:
        if r["axis"] not in ("chord","fixed") or r["mask"]!="full" or r["method"] not in NAMES:
            continue
        loc = r["location"] if r["station"] in ARMS else "midpoint"
        known = prior[r["period"],loc,r["field"],r["method"],r["station"]]
        assert r["rmse"]==float(known["rmse"]) and r["n"]==int(known["n"])
    omitted = list(omitting(starts,waves,methods))
    network = list(comparison(combined,methods))
    for k,v in (("pooled",combined),("omissions",omitted),("network",network)):
        match(v,HERE/(k+".csv"))
    assert decision(omitted,network,methods)==read(HERE/"decision.json")
    counts = rows(HERE/"clock.csv")
    assert sorted(r["day"] for r in counts)==list(DAYS)
    for row in counts:
        n = int(row["subdivisions"])
        records = [data["details"][row["day"]][k] for k in methods]
        assert max(r["sampled_divisions"] for r in records)<=n<=sum(r["sampled_divisions"] for r in records)
    print("Verified every original score, altered reach, signed water account and omitted date.")


if __name__=="__main__":
    verify()
