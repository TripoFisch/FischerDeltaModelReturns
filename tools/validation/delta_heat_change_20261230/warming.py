"""Frozen, pre-issue tests of thermal regime signals on existing point forecasts."""

import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from contrast import AGREEMENT, KEYS, generate, matched
from fdmr_plugins.river_routing import heat
from judge import checks
from measure import connect
from memory import REF, SITES, STEP, delta, digest, oq, readings
from parcels import verify
from replay import SEPTEMBER
from shares import share
from validate import load

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_renewal_20261230"
TESTS = ("flux", "coherence", "thermometer")
CONTROLS = ("base", "moving", "partition")
METHODS = (*CONTROLS, "average", *TESTS)


def weights(day, temp, flux):
    n = len(day)
    fallback = {k: 0.5 for k in TESTS}
    if n < 5:
        return fallback, {"days": n}
    x = np.asarray(day, dtype=float)
    x -= x.mean()
    change = (x @ np.asarray(temp)) / (x @ x)
    f = float(np.mean(flux))
    scale = float(np.sqrt(np.mean(np.square(flux))))
    ans = {
        "flux": 0.5 - 0.5 * np.sign(f),
        "coherence": 0.5 - 0.5 * f / scale if scale else 0.5,
        "thermometer": 0.5 - 0.5 * np.sign(change),
    }
    assert all(-1e-12 <= v <= 1.0 + 1e-12 for v in ans.values())
    return {k: float(np.clip(v, 0.0, 1.0)) for k, v in ans.items()}, {
        "days": n,
        "slope_C_day": float(change),
        "mean_W_m2": f,
        "rms_W_m2": scale,
    }


def surface(work, root, d, issue):
    if d == "09-18":
        f = root / "season" / d / oq.INPUT
        pin = load(SEPTEMBER)["input_sha256"]
    else:
        f = (work if d == "11-19" else work / d) / "wired" / oq.INPUT
        pin = load(REF)[d]["checks"]["operated_quality"]["inputs_sha256"]
    assert digest(f) == pin
    data = load(f)
    assert data["issue"] == issue and not any(v["forecast"] for v in data["weather_support"].values())
    scalars = delta.load(Path.cwd() / "regions/sf-bay-delta")["temperature"]["scalars"]
    clock = issue + np.arange(1 - 7 * 96, 1, dtype=int) * STEP
    idx = (clock - data["start"]) // STEP
    assert idx.min() >= 0 and np.array_equal(data["start"] + idx * STEP, clock)
    fields = {
        k: np.array(data["weather"][k])[idx]
        for k in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    return oq.surface_exchange.Atmosphere(fields, clock, scalars), clock, pin


def signal(air, t, rows):
    assert max(rows, default=t[-1]) <= t[-1]
    z = np.array([rows.get(int(stamp), (np.nan, None))[0] for stamp in t])
    flux = heat.net_flux(z, air.air, air.dew, air.wind, air.sun, air.cloud)
    valid = np.isfinite(z)
    assert np.isfinite(flux[valid]).all()
    days = []
    temp = []
    means = []
    for j in range(7):
        mask = valid & (np.arange(len(t)) // 96 == j)
        if mask.sum() >= 80:
            days.append(j)
            temp.append(float(z[mask].mean()))
            means.append(float(flux[mask].mean()))
    w, stats = weights(days, temp, means)
    stats.update(
        n=len(rows),
        by_issue=sum(v[1] is not None and v[1] <= int(t[-1]) for v in rows.values()),
        last=max(rows, default=None),
        weights=w,
    )
    return w, stats


def run(work, root, db, out):
    verify(root)
    folder = out / "point"
    folder.mkdir(exist_ok=True)
    previous = load(PRIOR / "shares.json")
    with closing(connect(db)) as conn:
        for d in KEYS:
            generate(root / "heatrenewal", folder, d, conn, share)
            path = folder / (d + ".json")
            meta = load(path)
            old = previous["issues"][d]["meta"]
            for k, v in meta.items():
                assert v == old[k]
            issue = meta["issue"]
            air, t, pin = surface(work, root, d, issue)
            meta.update(inputs=pin, signals={})
            with np.load(path.with_suffix(".npz")) as f:
                arrays = {k: f[k] for k in (*CONTROLS, "times", "sites")}
            m = arrays["moving"]
            p = arrays["partition"]
            arrays["average"] = 0.5 * (m + p)
            for method in TESTS:
                arrays[method] = arrays["base"].copy()
            for i, site in enumerate(SITES):
                if meta["history"][site]["offset"] is None:
                    continue
                w, stats = signal(air, t, readings(conn, site, t[0], issue))
                meta["signals"][site] = stats
                for k, a in w.items():
                    arrays[k][:, i] = a * m[:, i] + (1.0 - a) * p[:, i]
            np.savez(path.with_suffix(".npz"), **arrays)
            path.write_text(json.dumps(meta, allow_nan=False) + "\n")
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", METHODS):
        report = pairing.summary(folder, db)
    matched(report, load(AGREEMENT), TESTS)
    for d, r in report["issues"].items():
        for b, sites in r["metrics"].items():
            for s, row in sites.items():
                for name in (*CONTROLS, "hold"):
                    assert row[name] == previous["issues"][d]["metrics"][b][s][name]
    for method, v in report["checks"].items():
        ave = checks(report, method, "average")
        v["average"] = ave
        v["passed"] = v["passed"] and ave["wins"] >= 5 and min(ave["omissions"].values()) > 0
    (out / "changes.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["regions"]["all"])
    print(
        {
            k: (v["discount_wins"], v["hold"]["wins"], v["moving"]["wins"], v["average"]["wins"], v["passed"])
            for k, v in report["checks"].items()
        }
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
