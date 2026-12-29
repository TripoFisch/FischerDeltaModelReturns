"""Paired gates and uncertainty, with no candidate chosen from the transfer test."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from score_strait import BANDS, decision, paired
from support_strait import dump


def read(key):
    return json.loads(Path(key + ".json").read_text())


def assess_water(sample):
    scores = read("orbit-" + sample + "-scores")
    summary = {}
    line = scores["main"]["whole"]["models"]
    for k in line:
        refs = ["control"]
        if k in (
            "long",
            "nodal",
            "adapted",
            "broad",
            "long_grouped",
            "long_both",
            "long_pulse",
            "long_drift",
            "rate",
            "drain",
            "volume",
        ):
            refs.append("grouped")
        if k.startswith("grid") and not k.endswith("annual_alt"):
            refs.append(k.rsplit("_", 1)[0] + "_annual_alt")
        if k.startswith("long_"):
            refs.append("long")
        if k.startswith(("family_", "astronomy_")):
            refs.append("grouped" if k.startswith("family_") else "broad")
        local = {}
        for base in refs:
            result = decision(scores, k, base)
            if k.startswith(("family_", "astronomy_")) and base != "control":
                short = np.array(scores["main"]["short"]["models"][k]["rmse"])
                ctrl = np.array(scores["main"]["short"]["models"][base]["rmse"])
                spaced = scores["spaced"]["short"]["models"]
                result["short_pass"] = bool(
                    short.mean() / ctrl.mean() <= 0.99
                    and (short / ctrl).max() <= 1.05
                    and max(result["rmse_changes"][b] for b in ("whole", "week2"))
                    <= 0.001
                    and spaced[k]["equal_rmse"] < spaced[base]["equal_rmse"]
                )
            local[base] = result
        value = np.asarray(line[k]["rmse"])
        tide = np.asarray(line[k]["shape"])
        benchmark = tide - np.asarray(line["published"]["shape"])
        adjusted = value - np.array(line["reference_adjusted"]["rmse"])
        local["shape"] = {
            "change_m": benchmark.tolist(),
            "wins": int((benchmark < 0).sum()),
            "mean": benchmark.mean(),
            "passes": bool(benchmark.mean() < 0 and (benchmark < 0).sum() >= 4),
        }
        local["adjusted"] = {
            "change_m": adjusted.tolist(),
            "wins": int((adjusted < 0).sum()),
            "mean": adjusted.mean(),
        }
        summary[k] = local
    dump(sample + "-water-gates", summary)
    print(sample, "water")
    for name in (
        "long",
        "long_both",
        "grouped",
        "grid0_sparse_long",
        "grid1_sparse_long",
        "reference_adjusted",
        "control",
        "published",
    ):
        detail = summary[name]
        print(
            name,
            *[round(line[name][m] * 100, 3) for m in ("equal_rmse", "equal_shape")],
            detail["shape"]["wins"],
            detail["adjusted"]["wins"],
            {k: v["pass_gate"] for k, v in detail.items() if "pass_gate" in v},
        )


def sensitivity(sample):
    y, models = paired(sample, spaced=True, sources=["orbit"])
    out = {}
    for name in ("long", "long_both"):
        for ctrl in ("control", "published", "reference_adjusted"):
            base, cand = models[ctrl], models[name]
            ok = np.isfinite(y) & np.isfinite(base) & np.isfinite(cand)
            ok &= (ok.sum(1) >= 0.9 * y.shape[1])[:, None, :]

            def change(mask, cand=cand, base=base):
                m = mask.sum((0, 1))

                def err(a):
                    return np.sqrt(np.where(mask, (a - y) ** 2, 0).sum((0, 1)) / m)

                return err(cand) - err(base)

            dif = change(ok)
            omitted = [
                change(ok & (np.arange(len(y)) != i)[:, None, None]).mean()
                for i in range(len(y))
            ]
            q = (dif.sum() - dif) / (len(dif) - 1)
            out[name + "_vs_" + ctrl] = {
                "spaced_sites": dif.tolist(),
                "mean": dif.mean(),
                "omit_launch": omitted,
                "omit_site": q.tolist(),
            }
    dump(sample + "-deletions", out)


def current_comparison(r, k, ctrl):
    out = {}
    for tag in ("main", "spaced", "delayed", "matched", "vertical"):
        for band in BANDS:
            station = {}
            for site, rows in r.items():
                scores = rows.get(tag, {}).get(band, {}).get("models", {})
                if k in scores and ctrl in scores:
                    station[site] = [scores[k]["rmse"], scores[ctrl]["rmse"]]
            if station:
                a, b = np.array(list(station.values())).T
                out[tag + "_" + band] = {
                    "ids": list(station),
                    "candidate": a.mean(),
                    "reference": b.mean(),
                    "station_differences": (a - b).tolist(),
                    "wins": int(sum(a < b)),
                    "relative": a.mean() / b.mean() - 1,
                    "worst": max(a / b - 1),
                }
    required = ["main_" + q for q in BANDS] + ["delayed_whole", "spaced_whole"]
    common = set.intersection(*(set(out.get(p, {}).get("ids", [])) for p in required))
    if not common:
        return {"comparison": out, "common": [], "gate_pass": False}
    # A different site can be missing at each horizon. Report all available
    # scores above, but apply the cross-band gate to a fixed panel.
    values = {}
    for name in required:
        station = {}
        for site in sorted(common):
            tag, band = name.split("_")
            scores = r[site][tag][band]["models"]
            station[site] = [scores[k]["rmse"], scores[ctrl]["rmse"]]
        a, b = np.asarray(list(station.values())).T
        values[name] = [a.mean() / b.mean() - 1, max(a / b - 1)]
    passed = bool(
        max(values[p][0] for p in ("main_whole", "main_week2")) <= -0.01
        and max(values[p][0] for p in ("main_short", "main_day14")) <= 0
        and max(v[1] for v in values.values()) <= 0.05
        and max(values[p][0] for p in ("delayed_whole", "spaced_whole")) < 0
    )
    return {
        "comparison": out,
        "common": sorted(common),
        "relative_by_band": values,
        "gate_pass": passed,
    }


def assess_currents(sample):
    v = read(sample + "-vectors")
    c = read(sample + "-coupled")
    summary = {}
    for suite, records, candidates, control in (
        (
            "meter",
            v,
            ["nodal", "broad", "recent", "rate", "nonlinear", "mixed"],
            ["control", "broad", "published"],
        ),
        (
            "cross",
            c,
            ["broad_mixed", "gradient", "quadratic"],
            ["control", "mixed", "broad", "published"],
        ),
        ("shear", c, ["shear"], ["control", "mixed", "published"]),
    ):
        for sec in (False, True):
            files = {
                k: (
                    {
                        n.removeprefix("paired_"): w
                        for n, w in row.items()
                        if n.startswith("paired_")
                    }
                    if suite == "shear"
                    else row
                )
                for k, row in records.items()
                if k.endswith("_b2") == sec
            }
            for m in candidates:
                tag = ("bin2_" if sec else "primary_") + m
                summary[tag] = {
                    ref: current_comparison(files, m, ref)
                    for ref in control
                    if m != ref
                }
                if m in ("mixed", "quadratic", "shear"):
                    report = summary[tag]["control"]
                    points = report["comparison"].get("main_whole", {})
                    print(
                        tag,
                        report["common"],
                        round(points.get("candidate", 0), 4),
                        round(points.get("reference", 0), 4),
                        report["gate_pass"],
                    )
    dump(sample + "-current-gates", summary)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        assess_water(name)
        sensitivity(name)
        assess_currents(name)
