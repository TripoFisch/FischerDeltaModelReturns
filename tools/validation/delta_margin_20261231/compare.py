"""Regenerate published scores before considering any sensitivity result."""

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

from fdmr_runner import contest
from margin import assess

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from delta_halfday_20261231.halfday import complete, loader

END = 1798675200
AREA = "sf-bay-delta"
CONTROL = ROOT / "delta_halfday_20261231" / "paired-12h.json"
SEAL = "c95855eee11a8c7520116fc102ae6be0684f93a2c5ed68669d2cbb7a467efe7e"


def recover(store):
    assert hashlib.sha256(CONTROL.read_bytes()).hexdigest() == SEAL
    controls = json.loads(CONTROL.read_bytes())
    source = controls["regions"][AREA]
    data = defaultdict(list)
    h = loader(ROOT, END)
    ledger = store / "ledger" / (AREA + ".sqlite")
    h.collect(
        data,
        AREA,
        contest.prospective_matches(ledger, store / "fdmr.sqlite", END, "delta"),
    )
    rows = complete({k: v for k, v in data.items() if k[1] == "DSM2"}, h.START, END)
    records = {}
    for s in source:
        for site, series in s["sites"].items():
            samples = []
            for lead, (pairs, ours, lo, hi, peer) in enumerate(series, 1):
                (key,) = [
                    k
                    for k in rows
                    if (k[0], k[4], k[5]) == (lead, site, s["parameter"])
                ]
                series_rows = rows[key]
                assert len(series_rows) == pairs
                for idx, control in enumerate((ours, peer), 2):
                    assert math.isclose(
                        math.sqrt(math.fsum(v[idx] ** 2 for v in series_rows) / pairs),
                        control,
                        rel_tol=1e-12,
                    )
                samples.extend(
                    (i, lead, obs, p, a, b) for i, obs, a, b, p in series_rows
                )
            records[s["parameter"], s["unit"], site, s["names"][site]] = samples
    assert len(records) == 30 and sum(map(len, records.values())) == 67679
    return records


def summarize(rows):
    windows = defaultdict(list)
    for row in rows:
        windows[row["parameter"], row["unit"], row["window"]].append(row)
    for (parameter, unit, period), series in windows.items():
        out = {
            "parameter": parameter,
            "unit": unit,
            "window": period,
            "sites": len(series),
        }
        for who in ("ours", "DSM2"):
            out[who] = median(r[who + "_rmse"] for r in series)
            strict = [
                r[who + "_level"]
                for r in series
                if r["singletons"] == 0 and r[who + "_level"] is not None
            ]
            out[who + "_daily_count"] = len(strict)
            out[who + "_daily_share"] = median(strict) if strict else None
            multi = [
                r[who + "_multi_level"]
                for r in series
                if r[who + "_multi_level"] is not None
            ]
            out[who + "_multi_count"] = len(multi)
            out[who + "_multi_share"] = median(multi) if multi else None
        out["windows"] = sum(r["windows"] for r in series)
        out.update(
            wins=sum(r["difference"] < 0 for r in series),
            losses=sum(r["difference"] > 0 for r in series),
            stable_wins=sum(r["stable"] and r["difference"] < 0 for r in series),
            stable_losses=sum(r["stable"] and r["difference"] > 0 for r in series),
            singletons=sum(r["singletons"] for r in series),
        )
        for label in ("reading", "day", "release"):
            out[label + "_sensitive"] = sum(
                (r[label + "_flips"] + r[label + "_ties"]) > 0 for r in series
            )
        out["weight_sensitive"] = sum(r["difference"] * r["equal"] <= 0 for r in series)
        for label in ("adverse", "offset"):
            finite = [abs(r[label]) for r in series if r[label] is not None]
            out[label + "_finite"] = len(finite)
            out[label + "_median"] = median(finite) if finite else None
        yield out


def write(path, rows):
    with path.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    records = recover(args.store)
    rows = []
    for (parameter, unit, site, name), data in records.items():
        for first, last in [(1, 1), (2, 7), (8, 14), (14, 14)]:
            window = str(first) if first == last else f"{first}-{last}"
            rows.append(
                dict(
                    parameter=parameter,
                    unit=unit,
                    site=site,
                    name=name,
                    window=window,
                    **assess([x for x in data if first <= x[1] <= last]),
                )
            )
    summary = list(summarize(rows))
    assert len(rows) == 120 and len(summary) == 12
    args.dest.mkdir()
    write(args.dest / "readings.csv", rows)
    write(args.dest / "sensitivity.csv", summary)
    print(len(rows), len(summary))


if __name__ == "__main__":
    main()
