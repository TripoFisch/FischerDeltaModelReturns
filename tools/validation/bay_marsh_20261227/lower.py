"""Three fixed two-day blocks. Use one value per hour to keep sampling equal."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "bay_clock_20261227/history.csv"


def evaluate():
    data = {s: {} for s in ("11407150","11421000","11424000","YRE","YUB","NIC","FSB","GRL","THA")}
    with (HERE/"lower.csv").open() as f:
        for r in csv.DictReader(f):
            data[r["site"]][int(r["time"])] = float(r["flow"])
    with PRIOR.open() as f:
        for r in csv.DictReader(f):
            if r["period"]=="november" and r["site"] in ("GRL","THA","FSB"):
                t, q, site = int(r["time"]), float(r["value"]), r["site"]
                if site == "FSB":
                    if t in data[site]:
                        assert data[site][t] == q
                else:
                    data[site][t] = q
    result = {"sha256": {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in [HERE/"lower.csv",PRIOR,HERE/"lower_source.py",Path(__file__)]}}
    for site, series in data.items():
        record = result[site] = {}
        for lag in ((0,12,24) if site in ("FSB","YUB","NIC") else (0,)):
            rows = record[str(lag)] = []
            for day in (10,13,18):
                start = int(dt.datetime(2026,11,day,tzinfo=dt.UTC).timestamp()) + lag*3600
                vals = [series[t] for t in range(start,start+48*3600,3600) if t in series]
                rows.append(dict(n=len(vals), quartiles=np.percentile(vals,[25,50,75]).tolist()
                                 if len(vals)>=36 else None))
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
