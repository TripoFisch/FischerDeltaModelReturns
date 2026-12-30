"""Sensitivity of a two-height diagnostic to unresolved optical differences."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import bottle
import field
import numpy as np


def contrasts(levels, eps):
    if not 0 <= eps < 1:
        raise ValueError("Impossible optical uncertainty")
    _, a, b, t = levels.T
    g = np.log((1 + eps) / (1 - eps))
    m = 0.5 * (a + b)
    common = (np.sign(a) == np.sign(b)) & (np.minimum(abs(a), abs(b)) > g)
    return {
        "same_concentration": np.zeros_like(a),
        "simultaneous": m,
        "resolve": np.where(common, m, 0.0),
        "minimum": np.where(common, np.sign(m) * (np.minimum(abs(a), abs(b)) - g), 0.0),
        "time": np.sign(m) * np.maximum(0.0, abs(m) - abs(t) - g),
    }


def scores(pairs, levels, days, reverse, eps):
    n = len(days)
    ix = np.arange(n)
    c = contrasts(np.array(levels), eps)
    target, original = bottle.estimates(pairs, levels, reverse)

    def sample(error):
        y, base = bottle.estimates(pairs, levels, reverse, error)
        z = {
            k: base["same_concentration"] * np.exp((-1 if reverse else 1) * r)
            for k, r in c.items()
        }
        np.testing.assert_allclose(z["simultaneous"], base["joint_mean"])
        return y, z

    dest, methods = sample(0.0)
    np.testing.assert_array_equal(dest, target)
    np.testing.assert_array_equal(
        methods["same_concentration"], original["same_concentration"]
    )
    groups = {
        "all": ix >= 0,
        "first": ix < n // 2,
        "last": ix >= n // 2,
        **{s: np.array([d["season"] == s for d in days]) for s in ("warm", "cool")},
    }
    tables = {k: bottle.errors(dest, methods, v)["results"] for k, v in groups.items()}
    omission = [bottle.errors(dest, methods, ix != j)["results"] for j in ix]
    stress = {
        str(e): bottle.errors(*sample(e), ix >= 0)["results"] for e in (-0.1, 0.1)
    }
    guards = {}
    for m in c:
        count = int(sum(c[m] != 0.0))

        def delta(row, metric, m=m):
            return row[m][metric] - row["same_concentration"][metric]

        worst = {k: max(delta(r, k) for r in omission) for k in bottle.METRICS}
        checks = {
            "coverage": count >= 5,
            "overall": all(delta(tables["all"], k) < 0 for k in bottle.METRICS),
            "groups": all(
                delta(r, k) <= 0 for k in bottle.METRICS for r in tables.values()
            ),
            "visit_omission": bool(max(worst.values()) <= 0.0),
            "measurement_error": all(
                delta(r, k) <= 0 for k in bottle.METRICS[:2] for r in stress.values()
            ),
            "improves_over_optical": any(
                tables["all"][m][k] < tables["all"]["simultaneous"][k]
                for k in bottle.METRICS
            ),
        }
        guards[m] = {
            "active": count,
            "unchanged": n - count,
            "worst_omission_change": worst,
            "checks": checks,
            "passes": all(checks.values()),
        }
    return {"groups": tables, "laboratory_stress": stress, "guards": guards}


def compare(pairs, levels, days, reverse):
    return {str(e): scores(pairs, levels, days, reverse, e) for e in (0.05, 0.1, 0.15)}


if __name__ == "__main__":
    with patch.object(bottle, "compare", compare):
        data = {
            site: bottle.run(Path(sys.argv[1]), site) for site in (field.BEN, field.MAL)
        }
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for site, r in data.items():
        for level in ("to_lower", "to_upper"):
            for key, d in r[level].items():
                print(
                    site,
                    level,
                    key,
                    [
                        (
                            k,
                            v["active"],
                            round(float(d["groups"]["all"][k]["rmse"]), 2),
                            v["passes"],
                        )
                        for k, v in d["guards"].items()
                    ],
                )
