"""Diagnostics for existing reconstructions only. Neither inputs nor forecasts change."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from contributions import partition, timing
from freeze_shape import OLD, controls, read
from front import CASES
from verify_delivery import write_rows

ROOT = Path(__file__).resolve().parent.parent
PHASE = ROOT / "salt_phase_trust_20261230"
METHODS = ("hold", "raw", "uniform", "station", "pair_uniform", "pair_continuous")
FOCUS = ("CSE", "RVB", "JER", "ANH", "SSI", "EMM", "PCT")


def single(y, factor=6):
    steps = np.diff(y)
    ok = np.isfinite(steps)
    scale = max(1.0, float(np.median(abs(steps[ok])))) if ok.any() else 1.0
    a, b = steps[:-1], steps[1:]
    smaller = np.minimum(abs(a), abs(b))
    detected = (a * b < 0) & (abs(a + b) <= 0.25 * smaller) & (smaller > factor * scale)
    return np.r_[False, detected, False]


def audit(y):
    gap = ~np.isfinite(y)
    starts = np.diff(np.r_[0, gap.astype(int), 0])
    widths = np.flatnonzero(starts == -1) - np.flatnonzero(starts == 1)
    return dict(
        slots=len(y),
        low=float(np.nanmin(y)),
        high=float(np.nanmax(y)),
        absent=int(gap.sum()),
        longest=int(max(widths, default=0)),
        **{"isolated" + str(f): int(single(y, f).sum()) for f in (4, 6, 10)},
    )


def ratio(a, b):
    return a / b if b else None


def summary(rows):
    assert rows
    n = sum(r["n"] for r in rows)

    def total(k):
        return sum(r[k] for r in rows)

    def avg(k):
        return float(np.mean([r[k] for r in rows]))

    return {
        "records": len(rows),
        "quarters": n,
        "site_rmse": avg("rmse"),
        "pooled_rmse": (total("sse") / n) ** 0.5,
        "background": ratio(total("background"), total("sse")),
        "station_background": float(
            np.median([r["background"] / r["sse"] for r in rows if r["sse"] > 0])
        ),
        "timing_relief": ratio(total("centered") - total("oracle"), total("centered")),
        "interior": total("interior"),
        "isolated": total("isolated6"),
        "without_isolated": avg("screened"),
        "largest_omitted": avg("drop_one"),
        "lowest_omitted": avg("drop_low"),
        "largest_single_share": max(
            r["max_one"] / r["sse"] for r in rows if r["sse"] > 0
        ),
    }


def table(name):
    with (PHASE / name).open() as stream:
        return {
            (r["case"], r["site"], r["band"]): r
            for r in csv.DictReader(stream)
            if r["band"] in ("five", "whole")
        }


def evaluate(folder, dest):
    idx = controls()[0]
    receipts = json.loads((PHASE / "receipts.json").read_bytes())
    curves = {c: read(folder / (c + ".npz"), receipts[c]["lock"]) for c in CASES}
    dense = table("dense.csv")
    qual = table("qual.csv")
    with (ROOT / "salt_front_replay_20261230" / "dense.csv").open() as stream:
        raw = {(r["case"], r["site"], r["band"]): r for r in csv.DictReader(stream)}
    results, comparisons = [], []
    for c, f in curves.items():
        y = read(OLD / "proof" / (c + "-match.npz"), idx["cases"][c]["target"])
        np.testing.assert_array_equal(f["t"], y["t"])
        np.testing.assert_array_equal(f["raw"], y["base"])
        for band, sl in [("five", slice(0, 480)), ("whole", slice(None))]:
            for j, site in enumerate(idx["stations"]):
                key = (c, site, band)
                obs = y["y"][sl, j]
                ok = np.isfinite(obs)
                eligible = ok.mean() >= 0.8 and np.isfinite(f["station"][0, j])
                assert eligible == (key in dense)
                if not eligible and key not in qual:
                    continue
                prev = dense.pop(key) if eligible else qual[key]
                meta = audit(obs)
                keep = ok & ~single(obs)
                comp = {"case": c, "site": site, "band": band}
                if key in qual:
                    comp.update(
                        core=int(qual[key]["core"]), qual=float(qual[key]["qual"])
                    )
                for method in METHODS:
                    z = f[method.removeprefix("pair_")][sl, j]
                    if method.startswith("pair_"):
                        z = 0.5 * (z + f["station"][sl, j])
                    budget = partition(obs, z)
                    ref = raw[key] if method == "raw" else prev
                    assert (
                        budget["n"] == int(ref["n"])
                        and abs(budget["rmse"] - float(ref[method])) < 1.0e-6
                    )
                    if key in qual:
                        comp[method] = budget["rmse"]
                        comp[method + "_gap"] = budget["rmse"] - comp["qual"]
                    if eligible:
                        results.append(
                            dict(
                                case=c,
                                site=site,
                                band=band,
                                method=method,
                                **meta,
                                **budget,
                                **timing(obs, z),
                                bias=float(np.nanmean(z - obs)),
                                screened=float(
                                    np.mean((z[keep] - obs[keep]) ** 2) ** 0.5
                                ),
                            )
                        )
                if key in qual:
                    comparisons.append(comp)
    assert not dense and len(comparisons) == len(qual) == 42
    report = {}
    for band in ("five", "whole"):
        for method in METHODS:
            selected = [
                r for r in results if r["band"] == band and r["method"] == method
            ]
            for group in ("all", "rest", *idx["stations"]):
                rows = [
                    r
                    for r in selected
                    if group in ("all", r["site"])
                    or (group == "rest" and r["site"] not in FOCUS)
                ]
                if not rows:
                    continue
                z = summary(rows)
                report[f"{band}_{method}_{group}"] = z
                if group == "all" or (
                    group in (*FOCUS, "rest") and method == "pair_continuous"
                ):
                    print(
                        band,
                        method,
                        group,
                        z["records"],
                        *[
                            round(z[k], 4) if z[k] is not None else None
                            for k in (
                                "site_rmse",
                                "background",
                                "station_background",
                                "timing_relief",
                                "isolated",
                                "without_isolated",
                                "largest_omitted",
                                "lowest_omitted",
                            )
                        ],
                    )
    write_rows(dest / "budget.csv", results)
    write_rows(dest / "versus.csv", comparisons)
    (dest / "summary.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]), Path(sys.argv[2]))
