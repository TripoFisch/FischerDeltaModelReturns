"""Compare channel-matched water from the archived production pair."""
import csv
import gzip
import hashlib
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BAY = {"MAL", "MRZ", "HUN", "BDL"}


def read_water():
    data = gzip.decompress((ROOT / "water.csv.gz").read_bytes())
    assert hashlib.sha256(data).hexdigest() == "ef6861919440dea58dfa6ebe3006c365b80b71eb70a78b7f9425e574c5c9d724"
    series = defaultdict(dict)
    for r in csv.DictReader(data.decode().splitlines()):
        if r["field"] == "level" and r["site"] in BAY:
            continue  # the overlays route these four gauges to the Bay
        key = (r["field"], r["site"], r["channel"], r["name"])
        t = int(r["t"])
        assert 1797782400 <= t <= 1798337700 and t % 900 == 0 and t not in series[key]
        values = [float(r[c]) for c in ("observed", "dsm2", "sturgeon")]
        assert all(map(math.isfinite, values))
        series[key][t] = values
    for (field, site, channel, name), values in series.items():
        def error(k):
            diff = [row[k]-row[0] for row in values.values()]
            if field == "level":
                return 100*statistics.pstdev(diff)  # cm after removing the datum offset
            return math.sqrt(statistics.mean(d*d for d in diff))
        yield dict(field=field, site=site, channel=channel, name=name, count=len(values),
                   dsm2=error(1), now=error(2))


if __name__ == "__main__":
    for field, total in [("level", 20), ("flow", 6)]:
        rows = [r for r in read_water() if r["field"] == field]
        assert len(rows) == total
        print(field, sum(r["now"] < r["dsm2"] for r in rows), "of", total,
              "within 5%", sum(abs(r["now"]/r["dsm2"]-1) <= .05 for r in rows))
        for row in rows:
            print(row["site"], row["count"], round(row["now"], 4), round(row["dsm2"], 4))
