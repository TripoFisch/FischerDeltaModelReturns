"""Test physical round trips, peer exclusion and common point forecast criteria."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_networklag import validate_inputs
from weather_review import BEFORE, campaign, finish, load


def inspect(folder):
    keys = ("inverse", "surface", "tendency")
    raw, out = campaign(folder, "heatimpulse", keys)
    source = load(ROOT / "networklag.json")
    sites = load(BEFORE / "pondchannels.json")["details"]
    maxima = {k: [] for k in keys}
    missed = {k: 0 for k in keys}
    errors = []
    for d, entry in raw["issues"].items():
        m = entry["meta"]
        validate_inputs(m, d)
        assert m["inputs"] == source["issues"][d]["meta"]["inputs"]
        assert m["donors"] == source["issues"][d]["meta"]["lags"]["0"]["donors"]
        assert m["max_inverse_error"] < 1.0e-10
        errors.append(m["max_inverse_error"])
        for s, row in m["targets"].items():
            assert row["peers"] == sorted(set(m["donors"]) - {sites[s]["channel"]})
            assert 0 <= m["issue"] - row["last"] <= 14400
            for k in row["rejected"]:
                missed[k] += 1
            for k, (p, x) in row["magnitude"].items():
                assert 0 <= p <= x
                maxima[k].append((p, x))
    out["maximum_inversion_error"] = max(errors)
    out["fallback"] = missed
    out["peak_q95_and_max"] = {
        k: [max(p for p, x in v), max(x for p, x in v)] for k, v in maxima.items()
    }
    for group in ("additional", "earlier"):
        for method in keys:
            x = out[group]["tests"][method]
            x["criteria"]["direct"] = (
                out[group]["all"]["mean"][method] < out[group]["all"]["mean"]["routine"]
            )
            x["criteria"]["supported"] = missed[method] == 0
            x["passes"] = all(x["criteria"].values())
    return out


if __name__ == "__main__":
    finish("heatimpulse", inspect)
