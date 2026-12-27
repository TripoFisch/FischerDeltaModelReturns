"""Rescore Sutter trials and fixed-lag observation checks with NumPy."""

from collections import defaultdict
import csv
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parent


def score_fork(rows, targets, period):
    # These are hindcasts. A reading at t minus h is a diagnostic reference,
    # even when it would have reached the telemetry archive later.
    index = {int(row["time"]): float(row["observation"]) for row in rows}
    assert len(index) == len(rows) and all(v > 0 for v in index.values())
    for delay in (6, 24, 48):
        samples = []
        for r in rows:
            t = int(r["time"]) - delay * 3600
            if t in index:
                samples.append([float(r[k]) for k in ("observation", "base", "dsm2")] + [index[t]])
        a = np.array(samples)
        errors = np.mean((a[:, 1:] - a[:, :1]) ** 2, axis=0) ** 0.5
        targets.writerow([period, delay, len(a), *errors])
        print(period, delay, "hour check", len(a), errors.round(3))


def replay():
    with (
        ZipFile(ROOT / "water-trials.zip") as data,
        ZipFile(ROOT.parent / "thirtieth/water-trials.zip") as previous,
        (ROOT / "water-scores.csv").open("w", newline="") as water,
        (ROOT / "sutter-hold.csv").open("w", newline="") as held,
    ):
        report = csv.writer(water, lineterminator="\n")
        targets = csv.writer(held, lineterminator="\n")
        targets.writerow(["period", "hours", "pairs", "sturgeon", "dsm2", "hold"])
        report.writerow("period field site channel unit model pairs rmse bias negative spells wrong_sign".split())
        for name in ("dec02.csv", "dec20.csv"):
            period = "5 to 10" if name == "dec02.csv" else "15 to 25"
            old = csv.DictReader(io.StringIO(previous.read(name).decode()))
            rows = csv.DictReader(io.StringIO(data.read(name).decode()))
            models = rows.fieldnames[5:]
            print(period, *models)
            groups = defaultdict(list)
            for r, ref in zip(rows, old, strict=True):
                assert all(ref[k] == r[k] for k in rows.fieldnames[:7])
                groups[r["field"], r["site"], r["channel"]].append(r)
            for field in ("flow", "level"):
                scores = []
                for (f, site, channel), values in groups.items():
                    if f != field:
                        continue
                    times = np.array([int(r["time"]) for r in values])
                    a = np.array([[float(r[k]) for k in rows.fieldnames[4:]] for r in values])
                    assert np.isfinite(a).all() and np.all(np.diff(times) > 0)
                    diff = a[:, 1:] - a[:, :1]
                    if f == "level":
                        diff = 100 * (diff - diff.mean(0))
                    rmse = np.mean(diff**2, axis=0)**0.5
                    scores.append(rmse)
                    if site == "SUT":
                        score_fork(values, targets, period)
                        print("SUT", rmse.round(2), "mean error", diff.mean(0).round(2))
                    for i, tag in enumerate(models):
                        neg = a[:, i + 1] < 0
                        starts = neg & np.r_[True, ~neg[:-1] | (np.diff(times) != 900)]
                        wrong = a[:, i + 1] * a[:, 0] < 0
                        metrics = [diff[:, i].mean(), neg.sum(), starts.sum(), wrong.sum()]
                        report.writerow([
                            period, f, site, channel, "cm" if f == "level" else "m3/s",
                            tag, len(a), rmse[i], *(metrics if f == "flow" else [""] * 4),
                        ])
                s = np.array(scores)
                assert len(s) == (6 if field == "flow" else 20)
                print(field, "wins", (s[:, 1:] < s[:, :1]).sum(0),
                      "median", np.median(s[:, 1:] / s[:, :1], 0).round(5),
                      "worst increase", ((s[:, 2:] / s[:, 1:2]).max(0) - 1).round(4))


if __name__ == "__main__":
    replay()
