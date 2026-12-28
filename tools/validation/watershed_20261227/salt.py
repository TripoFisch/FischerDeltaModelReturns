"""Salt anomaly diagnostic. Predict from archived forecasts and pre-issue hold alone."""

import csv
import gzip
import hashlib
import json
from collections import defaultdict
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "scorecard_20261225" / "thirtyfirst"
NAMES = ("promoted", "slower", "dsm2", "last")


def shift(model, held):
    offset = (held - mean(model)) / 2
    return [max(0.0, x + offset) for x in model]


def paired(predict):
    raw = gzip.decompress((INPUT / "matched.csv.gz").read_bytes())
    receipt = json.loads((INPUT / "inventory.json").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == receipt["matched_csv_sha256"]
    blocks = defaultdict(dict)
    for r in csv.DictReader(raw.decode().splitlines()):
        lead = int(r["lead"])
        assert 6 <= lead < 120 and int(r["reading"]) <= 1798351200
        key = (r["station"], r["start"], r["issue"], lead // 24)
        assert lead not in blocks[key]
        blocks[key][lead] = r
    counts = defaultdict(int)
    for (site, group, issue, day), rows in blocks.items():
        if len(rows) != (24 if day else 18):
            counts["incomplete_hours"] += len(rows)
            continue
        ordered = [rows[h] for h in sorted(rows)]
        holds = {r["last"] for r in ordered}
        receipts = {int(r["published"]) for r in ordered}
        if len(holds) != 1 or "" in holds:
            counts["missing_or_variable_hold"] += len(rows)
            continue
        assert len(receipts) == 1 and int(issue) <= min(receipts)
        assert all(int(r["reading"]) > min(receipts) for r in ordered)
        model = [float(r["promoted"]) for r in ordered]
        held = float(ordered[0]["last"])
        assert all(map(isfinite, [held, *model]))
        for row, guess in zip(ordered, predict(model, held), strict=True):
            counts["matched"] += 1
            counts["floor_hits"] += int(guess == 0)
            errors = [
                float(row[k]) - float(row["observed"])
                if k != "slower"
                else guess - float(row["observed"])
                for k in NAMES
            ]
            assert all(map(isfinite, errors))
            yield site, group, issue, errors
    print(dict(counts))


def main(predict=shift, filename="salt.csv"):
    by_site = defaultdict(list)
    for site, group, issue, errors in paired(predict):
        for section in (group, "all"):
            by_site[site, section].append((issue, errors))
    with (HERE / filename).open("w", newline="", encoding="utf8") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            [
                "site",
                "unit",
                "group",
                "issues",
                "hours",
                *NAMES,
                *[k + "_bias" for k in NAMES],
            ]
        )
        for (site, group), values in sorted(by_site.items()):
            cols = list(zip(*(errors for _, errors in values), strict=True))
            rmse = [sqrt(mean(d * d for d in col)) for col in cols]
            unit = "PSU" if site in ("FFFC1", "RYEC1") else "uS/cm"
            w.writerow(
                [
                    site,
                    unit,
                    group,
                    len({i for i, _ in values}),
                    len(values),
                    *rmse,
                    *map(mean, cols),
                ]
            )


if __name__ == "__main__":
    main()
