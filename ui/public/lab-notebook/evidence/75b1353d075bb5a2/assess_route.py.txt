"""Score the paired private trajectories. Report the gauge holdout independently."""
import argparse
from collections import defaultdict
from contextlib import closing
import csv
import json
from math import sqrt
from pathlib import Path
from statistics import median

import numpy as np
from fdmr_runner import contest
from pairs import DAY, digest
from predict import END
from replay import SPEEDS, STEP, H

OUTPUTS = {"cell11":0, "cell12":1, "with_outlet":2, "withheld":4, "background":4}


def reference(db, site, ticks):
    key, unit = db.execute("SELECT id,unit FROM series WHERE source='cdec' AND site=? AND parameter='discharge'",
                           (site,)).fetchone()
    assert unit == "m3/s"
    measured = dict(db.execute("SELECT t,value FROM obs WHERE series_id=? AND t>=? AND t<=? AND value IS NOT NULL",
                               (key, int(ticks[0]), min(END, int(ticks[-1])))))
    return np.asarray([float(measured.get(int(t), np.nan)) for t in ticks])


def block_masks(ticks, observed, meta, high):
    pub = meta["pub"]
    elapsed = (ticks > pub) & (ticks <= END)
    good = elapsed & np.isfinite(observed)
    days = (ticks - pub - 1) // DAY + 1
    bulk = int(good.sum())
    if not bulk:
        return
    yield "available", good
    for band, lo, hi in (("d1", 1, 1), ("d2_7", 2, 7), ("d8_14", 8, 14)):
        eligible = good & (days >= lo) & (days <= hi)
        if eligible.any():
            yield band, eligible
    if elapsed[-1] and bulk >= .75 * elapsed.sum() and len(set(days[good])) == 14:
        yield "full", good
        if high:
            yield "variable", good
    if ticks[-1] >= meta["end"] and meta["end"] <= END:
        yield "shared", good & (ticks <= meta["end"])


def score(folder, raw, runs, threshold):
    for spec in runs:
        if "excluded" in spec:
            continue
        path = folder / (spec["name"] + ".npz")
        assert digest(path) == spec["sha"]
        period = "summer" + str(spec["lag"] // H) if spec["lag"] else "winter_dec"
        with np.load(path, allow_pickle=False) as data:
            t = data["times"]
            assert len(t) == 14 * DAY // STEP and np.all(np.diff(t) == STEP)
            for gauge in ("GRL", "FSB"):
                obs = reference(raw, gauge, t)
                hold = data["hold"][int(gauge == "FSB")]
                for speed in map(str, SPEEDS):
                    base, change = data["join_" + speed], data["change_" + speed]
                    for name, col in OUTPUTS.items():
                        if (gauge == "GRL") != (col <= 1):
                            continue
                        shift = 0.
                        if name == "background":
                            if "residual_" + speed not in data:
                                continue
                            shift = data["residual_" + speed][0]
                        estimates = dict(join=base[:, col] + shift, change=change[:, col] + shift,
                                         hold=np.full(len(t), hold))
                        for block, use in block_masks(t, obs, spec, spec["release_range"] > threshold[period]):
                            if not use.any():
                                continue
                            methods = dict(estimates)
                            if block == "shared" and gauge == "GRL":
                                methods["provider"] = data["guidance"]
                            for method, values in methods.items():
                                diff = values[use] - obs[use]
                                n = len(diff)
                                assert np.isfinite(diff).all() and np.min(values[use]) >= 0.
                                yield dict(period=period, run=spec["name"], speed=speed,
                                           station=gauge, position=name, block=block, model=method,
                                           n=n, rmse=sqrt(float(diff @ diff)/n), mae=float(abs(diff).mean()),
                                           bias=float(diff.mean()))


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["period"], row["speed"], row["station"], row["position"], row["block"], row["model"]].append(row)
    for (period, speed, site, position, block, model), series in sorted(grouped.items()):
        n = sum(r["n"] for r in series)
        yield dict(period=period, speed=speed, station=site, position=position, block=block,
                   model=model, n=n, runs=len(series), rmse=sqrt(sum(r["n"]*r["rmse"]**2 for r in series)/n),
                   mae=sum(r["n"]*r["mae"] for r in series)/n, bias=sum(r["n"]*r["bias"] for r in series)/n)


def decide(rows):
    report = []
    key = {(r["period"], r["speed"], r["position"], r["block"], r["model"]): r for r in rows}
    for season in ("winter_dec", "summer6", "summer20"):
        for speed in map(str, SPEEDS):
            for position in ("cell11", "cell12", "withheld"):
                for block in (("full", "variable") if season == "winter_dec" else ("full", "shared")):
                    control, test = (key.get((season, speed, position, block, method)) for method in ("join", "change"))
                    if not control or not test:
                        report.append([season, speed, position, block, "missing"])
                        continue
                    assert control["n"] == test["n"]
                    if block == "full" and test["runs"] < 4:
                        report.append([season, speed, position, block, "coverage"])
                    strict = (season == "winter_dec" and block == "full"
                              and (position != "withheld" or speed == "1.0"))
                    ratio = test["rmse"] / control["rmse"]
                    if (strict and ratio >= 1.) or ratio > 1.05:
                        report.append([season, speed, position, block, ratio])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("store", type=Path)
    args = parser.parse_args()
    runs = json.loads((args.folder / "receipt.json").read_text())["runs"]
    ranges = defaultdict(list)
    for r in runs:
        if "excluded" not in r:
            ranges["summer" + str(r["lag"]//H) if r["lag"] else "winter_dec"].append(r["release_range"])
    threshold = {k: median(v) for k,v in ranges.items()}
    with closing(contest._read_only(args.store.resolve())) as db:
        starts = list(score(args.folder, db, runs, threshold))
    summary = list(summarize(starts))
    why = decide(summary)
    for name, values in (("scores.csv", summary), ("starts.csv", starts)):
        with (args.folder / name).open("x", newline="") as f:
            w = csv.DictWriter(f, fieldnames=values[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(values)
    print("failed checks", len(why))
    verdict = dict(release_threshold=threshold, failed=why, viable=not bool(why))
    (args.folder / "checks.json").write_text(json.dumps(verdict, indent=2) + "\n")


if __name__ == "__main__":
    main()
