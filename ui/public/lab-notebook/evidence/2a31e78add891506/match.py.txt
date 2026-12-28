"""Audit the frozen historical ledger. No operational or personal data access."""
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent/"scorecard_20261225/thirtyfirst"
GROUPS = dict(first=23192, late=19570, gap=17595, evening=17585)
SPANS = [(6,24),(24,48),(48,120)]


def load():
    raw = gzip.decompress((TRIAL/"matched.csv.gz").read_bytes())
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == json.loads((TRIAL/"inventory.json").read_bytes())["matched_csv_sha256"]
    groups = defaultdict(lambda:defaultdict(list))
    for line in csv.DictReader(raw.decode().splitlines()):
        k = line["start"]
        if k not in GROUPS:
            continue
        item = {f:int(line[f]) for f in ("issue","published","lead","reading","channel")}
        target = item["issue"]+3600*item["lead"]
        assert 6<=item["lead"]<120 and min(target,item["reading"])>item["published"]
        assert abs(target-item["reading"])<=1800
        for name in ("observed","promoted","dsm2","last"):
            item[name] = float(line[name]) if line[name] else None
            assert name=="last" or 0<item[name]<math.inf
        date = datetime.fromtimestamp(item["issue"],timezone.utc).date().isoformat()
        assert "2026-12-11"<=date<="2026-12-25"
        item.update(date=date,target=target)
        groups[k][line["station"]].append(item)
    assert {k:sum(map(len,g.values())) for k,g in groups.items()}==GROUPS
    return groups, digest


def scores(rows, one_per_time=False):
    if not rows:
        return {"n":0}
    counts = Counter(r["reading"] for r in rows)
    weights = [1/counts[r["reading"]] if one_per_time else 1. for r in rows]
    def mean(values):
        return math.fsum(w*v for w,v in zip(weights, values, strict=True))/sum(weights)
    out = dict(n=len(rows), times=len(counts), missing_hold=sum(r["last"] is None for r in rows))
    for name in ("promoted","dsm2","last"):
        if name=="last" and out["missing_hold"]:
            continue
        e = [r[name]-r["observed"] for r in rows]
        out[name] = dict(bias=mean(e), rms=math.sqrt(mean(x*x for x in e)))
    out["mse_difference"] = mean((r["promoted"]-r["dsm2"])*(r["promoted"]+r["dsm2"]-2*r["observed"]) for r in rows)
    out["disagreement_rms"] = math.sqrt(mean((r["promoted"]-r["dsm2"])**2 for r in rows))
    return out


def split(rows):
    return {f"{a}-{b-1}":scores([r for r in rows if a<=r["lead"]<b]) for a,b in SPANS}


def evaluate():
    groups, digest = load()
    result = dict(source=digest, script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), cohorts={})
    for cohort, group in groups.items():
        out = {}
        for site in ("PCT","MRZ","MAL"):
            rows = group[site]
            assert len({(r["issue"],r["lead"]) for r in rows}) == len(rows)
            dates = sorted({r["date"] for r in rows})
            out[site] = dict(original=scores(rows), equal_time=scores(rows,True),
                             common_hold=scores([r for r in rows if r["last"] is not None]),
                             leads=split(rows),
                             offsets_s=dict(Counter(str(r["reading"]-r["target"]) for r in rows)),
                             omit={date:scores([r for r in rows if r["date"]!=date]) for date in dates})
        result["cohorts"][cohort] = out
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
