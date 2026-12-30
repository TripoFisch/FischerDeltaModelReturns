"""Compare the two pressure experiments and a deliberately optimistic bound."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from pressure import NAMES, OPTIONS, SHAPES, drive, solution
from run import inputs, measurement, observations
from water import CASES, SITES, digest


def optimistic(candidates, y):
    # A retrospective inside-the-envelope calculation, never a model.
    ok = np.isfinite(y)
    if not np.any(ok):
        return {"n": 0}
    lo = candidates[ok].min(axis=1)
    hi = candidates[ok].max(axis=1)
    y = y[ok]
    miss = ((lo > 0) & (y < 0)) | ((hi < 0) & (y > 0))
    denominator = abs(y).sum()
    return {
        "n": len(y),
        "outside": int(((y < lo) | (y > hi)).sum()),
        "impossible": int(miss.sum()),
        "rmse": float(np.mean((y - np.clip(y, lo, hi)) ** 2) ** 0.5),
        "minimum_gross": float(abs(np.clip(0.0, lo, hi)).sum() / denominator),
        "maximum_gross": float(np.maximum(abs(hi), abs(lo)).sum() / denominator),
    }


def force(w, x, d, net):
    ref = CASES[d]
    src = (
        x / "season/09-18" if d == "09-18" else w if d == "11-19" else w / d
    ) / "network.pickle"
    assert digest(src) == ref["water_sha256"]
    with src.open("rb") as f:
        g, h, _, _ = pickle.load(f)
    t = clock_of(g, h)
    ix = np.flatnonzero((t >= ref["issue"]) & (t <= ref["last"]))
    return drive(g, h, ix, net)


def comparison(w, x, d):
    net, q, stage, v, _dz, plan = inputs(w, x, d)
    pressure = force(w, x, d, net)
    change, heads, deriv, bal, err = solution(net, q, stage, v, plan, pressure)
    data = {
        "day": d,
        "continuity": bal,
        "head_residual": err,
        "pressure": {},
        "tests": {},
        "envelopes": {},
    }
    for col, name in enumerate(OPTIONS):
        a = pressure[1:, col]
        data["pressure"][name] = {
            "minimum": float(a.min()),
            "maximum": float(a.max()),
            "rms": float((a @ a / len(a)) ** 0.5),
        }
    t = net["clock"]
    observed, _ = observations(x, d, t)
    mark = np.load(x / "heatreturns/pulse" / (d + ".npz"))
    keep = np.searchsorted(t, mark["t"])
    np.testing.assert_array_equal(t[keep], mark["t"])
    concentration = np.zeros(len(t))
    concentration[keep] = mark["base"][:, 1]
    present = concentration > 0.01
    rising = np.diff(concentration, prepend=0) > 0
    groups = {
        "rising": present & rising,
        "falling_or_steady": present & ~rising,
        "other": ~present,
    }
    previous = json.loads(
        (
            Path(__file__).resolve().parent.parent
            / "delta_turner_transient_20261230"
            / (d + ".json")
        ).read_bytes()
    )["tests"]
    for name in NAMES:
        data["tests"][name] = {"stations": {}}
    for s, (code, feet) in SITES.items():
        k = list(net["codes"]).index(code)
        frac = feet * 0.3048 / net["length"][k]
        a = net["start"][k]
        z = net["end"][k]
        cap = 0.5 * net["length"][k] * net["width"][k]
        current = (
            net[s + "q"][:, None]
            + change[:, k]
            + cap * ((1 - frac) * deriv[:, a] - frac * deriv[:, z])
        )
        level = net[s + "z"][:, None] + heads[:, a] * (1 - frac) + heads[:, z] * frac
        for j, name in enumerate(NAMES):
            trial = data["tests"][name]
            result = {
                "flow": measurement(current[:, j], observed[s, 20]),
                "stage": measurement(level[:, j], observed[s, 1], True),
            }
            trial["stations"][s] = result
            if name.endswith("_zero"):
                ref = previous[name.split("_")[0]]["stations"][s]
                for key, row in result.items():
                    for metric, value in row.items():
                        assert np.isclose(
                            value, ref[key][metric], atol=1e-7, rtol=1e-8
                        ), (d, s, key, metric, value, ref[key][metric])
            if s == "TRN":
                trial["passage"] = {
                    group: measurement(current[mask, j], observed[s, 20][mask])
                    for group, mask in groups.items()
                }
                for record in trial["passage"].values():
                    for key in ("delay", "amplitude", "truth_amp"):
                        record.pop(key, None)
        if s == "TRN":
            for shape, candidates in zip(
                SHAPES, np.split(current, len(SHAPES), axis=1), strict=True
            ):
                data["envelopes"][shape] = {
                    group: optimistic(candidates[mask], observed[s, 20][mask])
                    for group, mask in groups.items()
                }
                data["envelopes"][shape]["all"] = optimistic(
                    candidates, observed[s, 20]
                )
    return data


if __name__ == "__main__":
    day = sys.argv[4]
    data = comparison(Path(sys.argv[1]), Path(sys.argv[2]), day)
    (Path(sys.argv[3]) / (day + ".json")).write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n"
    )
    print(day, data["continuity"], data["head_residual"])
