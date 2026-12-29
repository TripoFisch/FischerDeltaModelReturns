"""Paired temperature hindcast scores and conditional thermal classification."""

import json
import os
import tomllib
from pathlib import Path
from unittest.mock import patch

import numpy as np
import summer

import thermal_memory as m
from thermal_memory import ARMS, put, sun


def windows(truth, pred, methods):
    fish = tomllib.loads(sun.cycles.FISH.read_text())
    ranges = {
        "white": fish["white_sturgeon"]["caught_temperature_c"],
        "green": fish["green_sturgeon"]["temperature_c"],
    }
    r = {}
    for name, (a, b) in ranges.items():
        within = (truth >= a) & (truth <= b)
        est = (pred >= a) & (pred <= b)
        r[name] = {}
        for margin in (0.0, 0.3):
            use = (
                np.ones(len(truth), bool)
                if not margin
                else (abs(truth - a) > margin) & (abs(truth - b) > margin)
            )
            inside = np.sum(use & within)
            outside = np.sum(use & ~within)
            scores = {}
            for s, z in zip(methods, est.T, strict=True):
                fp = np.sum(use & z & ~within)
                fn = np.sum(use & ~z & within)
                scores[s] = {
                    "missed": fn,
                    "false": fp,
                    "balanced": 0.5 * (fn / inside + fp / outside)
                    if min(inside, outside) >= 20
                    else None,
                }
            r[name][str(margin)] = {
                "interval": [a, b],
                "inside": inside,
                "outside": outside,
                "rows": scores,
            }
    return r


def collect(names, groups, y, p, methods, reference):
    records = {s: [] for s in names}
    observed = {s: [] for s in names}
    for i, j, d in np.argwhere(np.isfinite(y).any(3)):
        t = y[i, j, d]
        ok = np.isfinite(t)
        x = p[i, j, d][ok]
        assert len(x) >= 18 and np.isfinite(x).all()
        records[names[j]].append((int(i), int(d) + 1, x - t[ok, None]))
        observed[names[j]].append(t[ok].mean())
    scores = {}
    flags = {}
    for label, sites in groups.items():
        block = [v for s in sites for v in records[s]]
        means = np.array([v for s in sites for v in observed[s]])
        with patch.object(summer, "METHODS", methods):
            stats = scores[label] = {
                "all": summer.report(block, True),
                "sites": {s: summer.report(records[s], False) for s in sites},
            }
        previous = reference["scores"][label] if reference else stats
        for dest, rec in [(stats["all"], previous["all"])] + [
            (stats["sites"][s], previous["sites"][s]) for s in sites
        ]:
            for k, z in rec.items():
                if z is None:
                    assert dest[k] is None
                    continue
                assert z["days"] == dest[k]["days"] and z["hours"] == dest[k]["hours"]
                for name in sun.METHODS:
                    for metric in ("daily", "hourly"):
                        a, b = z[metric][name], dest[k][metric][name]
                        assert a.keys() == b.keys()
                        np.testing.assert_allclose(
                            list(a.values()), list(b.values()), rtol=1e-10, atol=1e-10
                        )
        lead = np.array([d for _, d, _ in block])
        yhat = means[:, None] + np.stack([err.mean(0) for _, _, err in block])
        flags[label] = {}
        for band, (lo, hi) in sun.BANDS.items():
            if band in ("first", "second", "14", "all"):
                ok = (lead >= lo) & (lead <= hi)
                flags[label][band] = windows(means[ok], yhat[ok], methods)
    return scores, flags


def evaluate(scores, flags, methods):
    out = {}
    for arm in methods:
        record = out[arm] = {}
        for group, r in scores.items():

            def frac(z, met="daily", stat="rms", arm=arm):
                return z[met][arm][stat] / z[met]["solar"][stat] - 1.0

            own = {k: frac(v["all"]) for k, v in r["sites"].items() if v.get("all")}
            monthly = {
                k: frac(v) for k, v in r["all"].items() if k.startswith("month") and v
            }
            errors = [
                frac(r["all"][band], m, s)
                for band in ("all", "second", "14")
                for m, s in (("daily", "rms"), ("daily", "mae"), ("hourly", "rms"))
            ]
            spaced = frac(r["all"]["all_spaced"])
            good = (
                max(errors) < 0
                and spaced <= 0
                and max(max(own.values()), max(monthly.values())) <= 0.05
            )
            thermal = [
                z["0.0"]["rows"]
                for band in flags[group].values()
                for z in band.values()
            ]
            differences = [
                z[arm]["balanced"] - z["solar"]["balanced"]
                for z in thermal
                if z[arm]["balanced"] is not None
            ]
            record[group] = {
                "qualified": bool(good),
                "site_change": own,
                "month_change": monthly,
                "tests": errors,
                "spaced": spaced,
                "flag_tests": len(differences),
                "improved_flags": sum(float(x) < 0 for x in differences),
            }
            print(
                group,
                arm,
                good,
                np.round(
                    np.array(
                        [
                            errors[0],
                            errors[3],
                            errors[6],
                            spaced,
                            max(own.values()),
                            max(monthly.values()),
                        ]
                    )
                    * 100,
                    2,
                ).tolist(),
                record[group]["improved_flags"],
            )
    return out


def main():
    groups, _ = m.inputs()
    with np.load(Path(os.environ["RESEARCH"]) / "build/heat.npz") as z:
        scores, flags = collect(
            z["names"].tolist(),
            groups,
            z["truth"],
            z["pred"],
            ARMS,
            json.loads((sun.HERE / "summer.json").read_text()),
        )
    put("temperature-scores.json", scores)
    put("temperature-flags.json", flags)
    put("temperature-checks.json", evaluate(scores, flags, ARMS))


if __name__ == "__main__":
    main()
