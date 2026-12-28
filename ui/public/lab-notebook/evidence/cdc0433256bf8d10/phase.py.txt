"""A causal local benchmark. Its fitted tracer signal is never applied to the solver."""

import csv
import gzip
import io
import json
from collections import defaultdict

import numpy as np
from mallard import EC, HERE, S, from_conductance, measures
from mallard import evaluate as storage


def tides(h):
    theta = np.asarray(h) * 2 * np.pi / 24.8412
    return np.column_stack(
        [
            np.ones_like(theta),
            np.sin(theta),
            np.cos(theta),
            np.sin(2 * theta),
            np.cos(2 * theta),
        ]
    )


def evaluate():
    reference = storage()
    rows = list(
        csv.DictReader(
            io.StringIO(gzip.decompress((S / "matched.csv.gz").read_bytes()).decode())
        )
    )
    rows = [r for r in rows if r["station"] in (EC, "FFFC1")]
    t, y, fetched = np.genfromtxt(
        HERE / "prior-ec.csv", delimiter=",", names=True, unpack=True
    )
    assert np.all(np.diff(t) > 0)
    predictions = {}
    coverage = {}
    for issue in sorted({int(r["issue"]) for r in rows}):
        ok = (
            (issue - 49 * 3600 < t) & (t <= issue) & (fetched <= issue) & np.isfinite(y)
        )
        age = int(issue - t[ok].max()) if ok.any() else None
        coverage[issue] = {"count": int(ok.sum()), "age_s": age}
        if ok.sum() < 156 or age > 10800:
            continue
        assert np.min(np.diff(t[ok])) >= 900
        coeff, _, rank, _ = np.linalg.lstsq(
            tides((t[ok] - issue) / 3600), y[ok], rcond=None
        )
        assert rank == 5
        pred = tides(np.arange(120)) @ coeff
        assert np.all(pred > 0)
        predictions[issue] = {EC: pred, "FFFC1": from_conductance(pred)}
    groups = defaultdict(list)
    bands = defaultdict(list)
    by_issue = defaultdict(list)
    for r in rows:
        start = int(r["issue"])
        if start not in predictions:
            continue
        g, s, h = r["start"], r["station"], int(r["lead"])
        pair = (
            start,
            h,
            int(r["reading"]),
            float(r["observed"]),
            float(r["promoted"]),
            predictions[start][s][h],
            float(r["dsm2"]),
            float(r["last"] or "nan"),
        )
        groups[g + "/" + s].append(pair)
        bands[
            g + "/" + s + ("/6-23" if h < 24 else "/24-47" if h < 48 else "/48-119")
        ].append(pair)
        by_issue[f"{g}/{s}/{start}"].append(pair)
    report = {
        "coverage": coverage,
        "skipped_issues": sorted(set(coverage) - predictions.keys()),
        "missing_pairs": len(rows) - sum(map(len, groups.values())),
    }
    for key, data in [("groups", groups), ("bands", bands), ("starts", by_issue)]:
        report[key] = {}
        for name, pairs in data.items():
            rec = measures(pairs)
            original = reference[key][name]
            if rec["n"] == original["n"]:
                assert abs(rec["base"]["rmse"] - original["base"]["rmse"]) < 1e-7
                rec["storage_rmse"] = original["trial"]["rmse"]
            report[key][name] = rec
    report["pass_screen"] = bool(
        not report["missing_pairs"]
        and all(
            r["ratio"] < 1
            and r["hold_n"]
            and r["trial"]["hold_subset_rmse"] < r["hold"]["rmse"]
            and r["trial"]["six_h_error"] < r["base"]["six_h_error"]
            for k, r in report["groups"].items()
            if not k.startswith("recent/")
        )
        and all(
            r["ratio"] <= 1.05
            for k, r in report["bands"].items()
            if not k.startswith("recent/")
        )
    )
    return report


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
