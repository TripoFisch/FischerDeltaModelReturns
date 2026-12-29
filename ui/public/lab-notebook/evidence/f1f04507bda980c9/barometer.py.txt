"""A bounded, coherent atmospheric correction with no post-issue gauge forcing."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from pyproj import Transformer

from atmos import DATES, LEADS, H
from forecast_strait import STORE
from outage import KEPT
from score_strait import BANDS, panel
from shore import metadata
from support_strait import LEVELS, dump, timestamp

RHO = 1025
GRAVITY = 9.80665


def forcing(day):
    doc = json.loads(Path("weather-" + day + ".json").read_bytes())
    p = doc.get("earlier", {})
    met = doc["fields"]
    if (
        p.get("hours", 0) < 58
        or [f["lead"] for f in met] != LEADS
        or not all(f.get("eligible") for f in met)
    ):
        return None
    origin = timestamp(day) + 9 * H
    assert max(f["latest_timestamp"] for f in met) <= origin
    assert timestamp(p["last_hour"]) <= origin - H
    h = np.arange(9, 9 + 337)

    def interp(name, i):
        return np.interp(h, LEADS, [f[name][i] for f in met])

    pressure = interp("pressure", 0)
    uv = np.stack([interp(name, 1) for name in ("east", "north")], axis=1)
    stress = uv * np.linalg.norm(uv, axis=1)[:, None] * 1.225 * 0.0013
    return p["mean_pa"], p["recent_pa"], pressure, stress


def memory(x, previous, tau):
    out = []
    gain = np.exp(-1 / tau)
    for v in x:
        previous = previous * gain + (1 - gain) * v
        out.append(previous)
    return np.array(out)


def effect(mean, last, pressure, stress):
    """Pressure in Pa. Pressure subtracted from the 72-hour local setup at each gauge."""
    unfiltered = -(pressure[1:] - mean) / (RHO * GRAVITY)
    filtered = -(memory(pressure[1:], last, 24) - mean) / (RHO * GRAVITY)
    project = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    site = metadata()
    geom = np.array([project.transform(site[s]["lon"], site[s]["lat"]) for s in LEVELS])
    lever = geom - geom[0]
    tilt = (stress[1:] - stress[0]) @ lever.T / (RHO * GRAVITY * 10)
    wind = memory(tilt, np.zeros(len(LEVELS)), 12)
    return {
        "inverse": unfiltered[:, None],
        "slow": filtered[:, None],
        "setup": filtered[:, None] + wind,
    }


def compare(y, pred, valid, sites, variants=("inverse", "slow", "setup")):
    if not valid.any() or not sites.any():
        return {"launches": 0}
    results = panel(
        y[valid][:, :, sites],
        {k: v[valid][:, :, sites] for k, v in pred.items()},
        BANDS,
        np.array(LEVELS)[sites].tolist(),
    )
    out = {"launches": int(valid.sum()), "results": results}
    # For a deletion where a site has no other valid observations, retain
    # the missing deletion explicitly rather than assigning a zero error.
    for k in variants:
        deletion = []
        for i in np.flatnonzero(valid):
            take = valid.copy()
            take[i] = False
            target = y[take][:, :, sites]
            all_ok = np.isfinite(target).sum(1) >= 0.9 * target.shape[1]
            if not np.all(all_ok.sum(0) > 0):
                deletion.append(None)
                continue
            tmp = panel(
                target,
                {m: v[take][:, :, sites] for m, v in pred.items()},
                {"whole": BANDS["whole"]},
                np.array(LEVELS)[sites].tolist(),
            )["whole"]["models"]
            deletion.append(tmp[k]["equal_rmse"] - tmp["control"]["equal_rmse"])
        diff = {
            n: a["models"][k]["equal_rmse"] / a["models"]["control"]["equal_rmse"] - 1
            for n, a in results.items()
        }
        worst = max(
            max(
                np.array(a["models"][k]["rmse"])
                / np.array(a["models"]["control"]["rmse"])
                - 1
            )
            for a in results.values()
        )
        complete = all(min(z["complete"]) >= 4 for z in results.values())
        passed = bool(
            complete
            and max(diff["whole"], diff["week2"]) <= -0.01
            and max(diff["short"], diff["day14"]) <= 0
            and worst <= 0.05
            and all(v is not None and v < 0 for v in deletion)
        )
        out[k] = {
            "remove_each_launch_m": deletion,
            "changed": diff,
            "worst": worst,
            "enough": complete,
            "passed": passed,
        }
    return out


def run(year):
    sample = "develop" if year == 2023 else "transfer"
    stage = np.load(STORE / f"outage-{sample}-1.npz")
    days = [d for d in DATES if d.startswith(str(year))]
    inputs = [forcing(d) for d in days]
    row = np.searchsorted(stage["origins"], [timestamp(d) + 9 * H for d in days])
    assert np.all(stage["origins"][row] == [timestamp(d) + 9 * H for d in days])
    met = np.array([i is not None for i in inputs])
    x = stage["long"][row]
    y = stage["obs"][row]
    pred = {"control": x, "published": stage["published"][row]}
    for name in ("inverse", "slow", "setup"):
        pred[name] = np.full_like(x, np.nan)
    for i, value in enumerate(inputs):
        if value is None:
            continue
        for name, v in effect(*value).items():
            pred[name][i] = x[i] + v
    valid = stage["valid"][row]
    report = {"days": days, "met": met.tolist(), "ready": valid.tolist(), "issues": {}}
    for name, sites in (("all", np.ones(len(LEVELS), dtype=bool)), ("six", KEPT)):
        origin = met & valid[:, sites].all(1)
        if origin.sum() < 4:
            report[name] = {
                "launches": int(origin.sum()),
                "status": "insufficient starts",
            }
        else:
            report[name] = compare(y, pred, origin, sites)
        report["issues"][name] = [d for d, m in zip(days, origin) if m]
    station_n = (valid & met[:, None] & (np.isfinite(y).sum(1) >= 0.9 * 336)).sum(0)
    report["counts_by_site"] = station_n.tolist()
    report["independent"] = compare(y, pred, met, station_n >= 4)
    np.savez_compressed(
        STORE / f"weather-{year}.npz",
        **pred,
        days=np.array(days),
        eligible=valid & met[:, None],
        obs=y,
    )
    dump(sample + "-weather", report)
    for k in ("all", "six", "independent"):
        print(
            year,
            k,
            report[k]["launches"],
            [
                round(v["equal_rmse"] * 100, 3)
                for v in report[k]
                .get("results", {})
                .get("whole", {})
                .get("models", {})
                .values()
            ],
        )


def test_inverse_direction():
    q = effect(101325, 101325, np.full(337, 101225.0), np.zeros((337, 2)))
    assert np.all(q["inverse"] > 0)
    assert 0.0098 < q["inverse"][0, 0] < 0.0101
    np.testing.assert_allclose(q["setup"][:, 0], q["slow"][:, 0])


def test_zero_forcing():
    q = effect(101325.0, 101325.0, np.full(337, 101325.0), np.full((337, 2), 2.0))
    for v in q.values():
        np.testing.assert_allclose(v, 0, atol=1e-10)


if __name__ == "__main__":
    for yr in (2023, 2024):
        run(yr)
