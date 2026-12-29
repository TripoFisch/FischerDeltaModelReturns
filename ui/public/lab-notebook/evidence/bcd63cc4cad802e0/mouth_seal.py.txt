"""Freeze local nonlinear discharge predictions, including null controls.

Build a separate, volume-neutral diagnostic at four archived solver traces.
Inputs for the point estimates are sampled strictly through their cutoff.
"""

import json
import sys
from datetime import datetime, timezone

import numpy as np

from lunar import assemble, clocks
from meter_tides import CHANNEL, DAY, HERE, SCR, SITES, TR, fit_ok, read
from river_mode import digest, local
from sherman import save

WORK = SCR / "broad"
WORK.mkdir(exist_ok=True)
YEARS = (2022, 2023, 2024, 2026, 2016, 2020)


def series(year):
    assert year in YEARS
    src = json.loads((HERE / f"discharge-archive-{year}.json").read_text())
    assert set(src) == set(SITES)
    for site, row in src.items():
        yield site, read([x for x in row["sources"] if "sha256" in x])


def starts(year):
    if year in (2016, 2020):
        return [
            (
                f"month{m}",
                int(datetime(year, m, 1, 8, tzinfo=timezone.utc).timestamp()),
                336,
            )
            for m in (6, 12)
        ]
    return clocks(year)


def fast(v):
    # Same endpoint convention as meter_tides.hydraulic.
    left = np.maximum(np.arange(len(v)) - 50, 0)
    right = np.minimum(np.arange(len(v)) + 50, len(v))
    total = np.r_[0.0, np.cumsum(v)]
    return v - (total[right] - total[left]) / (right - left)


def water(site, label, t):
    ch = next(i for i, c in CHANNEL.items() if c == site)
    a = json.loads((TR / "public-flow.json").read_text())[str(ch)]
    assert a["site"] == site
    with np.load(TR / (label + "-usgs.npz")) as z:
        np.testing.assert_array_equal(t, z["t"])
    with np.load(SCR / (label + "-original-water.npz")) as z:
        q = a["fraction"]
        flux = z["flux"][:, z["keys"].tolist().index(ch)] @ np.array([1 - q, q])
        return np.interp(t, z["time"] - 150, flux)


def primary(v, h):
    out = assemble(v, h)
    names = ("steady", "mean", "clock21", "quarter")
    pred = {k: out[k] for k in names}
    base = pred["quarter"]
    tail = v[-28 * DAY :]
    signal = base - pred["mean"]
    sigma = float(np.sqrt(np.mean(signal**2)))
    nonlinear = extra = np.zeros_like(h)
    if fit_ok(tail):
        fields, _, _ = local(tail, h)
        nonlinear = fields["tensor"] * 0.25
        extra = fields["added"] * 0.25
    cap = min(1.0, 0.05 * sigma / max(1e-10, np.sqrt(np.mean(nonlinear**2))))
    for key, change in dict(
        tensor=nonlinear,
        added=extra,
        mix=0.5 * (nonlinear + extra),
        cap=cap * nonlinear,
        eighth=0.5 * nonlinear,
        full=4 * nonlinear,
        negative=-nonlinear,
    ).items():
        pred[key] = base + change
    return pred, dict(active=fit_ok(tail), cap=float(cap), tidal_scale=sigma)


def overlay(raw, p):
    ref = fast(raw)
    inc = fast(p["tensor"] - p["quarter"])
    swap = fast(p["tensor"]) - ref
    out = dict(solver=raw)
    for k, a in dict(bump=inc, inverse=-inc, partial=0.25 * swap, swap=swap).items():
        out[k] = raw + (a - a.mean())
    residual = max(
        abs((a - raw).sum()) / max(1.0, np.abs(raw).sum()) for a in out.values()
    )
    assert residual < 1e-12
    return out, float(residual)


def seal(year):
    cases = {}
    inputs = {}
    for site, (data, metadata) in series(year):
        inputs[site] = metadata
        for lab, issue, hours in starts(year):
            t = issue + np.arange(1, 4 * hours + 1) * 900
            raw = (
                water(site, lab, t)
                if year == 2026 and site in CHANNEL.values()
                else None
            )
            for embargo in (0, 24):
                stop = issue - embargo * 3600
                ti = stop + np.arange(1 - 60 * DAY, 1) * 900
                assert ti.max() == stop and stop <= issue < t.min()
                v = np.array([data.get(int(i), [np.nan])[0] for i in ti])
                tag = f"{site}-{lab}-{embargo}"
                row = cases[tag] = dict(
                    site=site,
                    case=lab,
                    last=int(stop),
                    start=int(issue),
                    hours=int(hours),
                    delay=embargo,
                    support=int(np.isfinite(v).sum()),
                )
                try:
                    p, info = primary(v, (t - stop) / 3600)
                except ValueError as ex:
                    if str(ex) not in ("history", "inadequate complete windows"):
                        raise
                    row["skip"] = str(ex)
                    continue
                if raw is not None:
                    aug, fraction = overlay(raw, p)
                    p.update(aug)
                    row["fractional_residual"] = fraction
                assert all(np.isfinite(q).all() for q in p.values())
                np.savez_compressed(WORK / f"{year}-{tag}.npz", **p)
                row.update(**info, checks={k: digest(a) for k, a in p.items()})
    save(f"mouth-seal-{year}.json", dict(inputs=inputs, cases=cases))
    print(year, len(cases), flush=True)


if __name__ == "__main__":
    for year in map(int, sys.argv[1:]):
        seal(year)
