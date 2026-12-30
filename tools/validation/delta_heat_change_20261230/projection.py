"""Predict a reversal in heating using weather known to the forecast cycle."""

import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from contrast import AGREEMENT, KEYS, matched
from fdmr_plugins.river_routing import heat
from judge import checks
from measure import connect
from memory import SITES, STEP, oq, readings
from sky import prepare
from validate import load
from warming import signal, surface

VARIANTS = ("residual", "sky", "joint")
CONTROL = ("base", "moving", "partition", "average", "coherence")


def factor(x):
    rms = float(np.sqrt(np.mean(np.square(x))))
    return float(np.clip(0.5 - 0.5 * np.mean(x) / rms, 0.0, 1.0)) if rms else 0.5


def combine(stats, depth, flux):
    if stats["days"] < 5:
        return {k: 0.5 for k in VARIANTS}, {}
    if not (depth > 0 and np.isfinite(depth) and len(flux) == 7 and np.isfinite(flux).all()):
        raise ValueError("Expected wet section and complete projected flux")
    missing = heat.RHO_CP * depth * stats["slope_C_day"] / 86400.0 - stats["mean_W_m2"]
    projected = factor(flux)
    w = {
        "residual": factor(flux + missing),
        "sky": projected,
        "joint": projected * stats["weights"]["coherence"],
    }
    return w, {"depth_m": depth, "residual_W_m2": missing, "daily_demand_W_m2": flux.tolist()}


def make(work, root, conn, out, d):
    point = out / "point"
    folder = out / "project"
    path = point / (d + ".json")
    meta = load(path)
    issue = meta["issue"]
    case, packet, previous, receipt = prepare(d, work, root)
    _, water, cfg, _, g, w, geom, clock = case
    assert water == meta["water"] and previous["issue"] == issue
    earlier, t0, pin = surface(work, root, d, issue)
    assert pin == meta["inputs"]
    pre = (clock > issue - 7 * 86400) & (clock <= issue)
    assert pre.sum() == 7 * 288
    depth = {}
    for val in cfg["temp_checks"]:
        j = g.channel_ids.index(val["channel"])
        depth[val["site"]] = float(
            np.sum(w.volume[pre, j], dtype=float) / np.sum(geom.surface[pre, j], dtype=float)
        )
    t = issue + np.arange(1, 673) * STEP
    idx = (t - packet["start"]) // STEP
    assert np.array_equal(packet["start"] + idx * STEP, t) and t[-1] <= issue + receipt["supported_h"] * 3600
    fields = {
        k: np.array(packet["weather"][k])[idx]
        for k in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    air = oq.surface_exchange.Atmosphere(fields, t, cfg["temperature"]["scalars"])
    meta.update(cycle=receipt["cycle"], driver=receipt["driver_sha256"], estimates={})
    with np.load(path.with_suffix(".npz")) as f:
        arrays = {k: f[k] for k in (*CONTROL, "sites", "times")}
    assert list(arrays["sites"]) == list(SITES)
    for name in VARIANTS:
        arrays[name] = arrays["base"].copy()
    for i, s in enumerate(SITES):
        if s not in meta["signals"]:
            continue
        rows = readings(conn, s, t0[0], issue)
        assert max(rows) <= issue
        _, stats = signal(earlier, t0, rows)
        assert stats == meta["signals"][s]
        last = [v[0] for k, v in rows.items() if issue - k < 25 * 3600]
        assert len(last) >= 80 and len(last) == meta["history"][s]["n"]
        flux = (
            heat.net_flux(np.mean(last), air.air, air.dew, air.wind, air.sun, air.cloud)
            .reshape(7, 96)
            .mean(axis=1)
        )
        weights, rec = combine(stats, depth[s], flux)
        meta["estimates"][s] = {**rec, "weights": weights}
        for k, a in weights.items():
            arrays[k][:, i] = a * arrays["moving"][:, i] + (1.0 - a) * arrays["partition"][:, i]
    np.savez(folder / (d + ".npz"), **arrays)
    (folder / path.name).write_text(json.dumps(meta, allow_nan=False) + "\n")


def run(work, root, db, out):
    folder = out / "project"
    folder.mkdir(exist_ok=True)
    previous = load(out / "changes.json")
    with closing(connect(db)) as conn:
        for d in KEYS:
            make(work, root, conn, out, d)
    evaluate(folder, db, out, "projection", previous, CONTROL, VARIANTS, ("average", "coherence"))


def evaluate(folder, db, out, study, previous, controls, variants, references):
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", (*controls, *variants)):
        report = pairing.summary(folder, db)
    matched(report, load(AGREEMENT), variants)
    for d, row in report["issues"].items():
        for b, sites in row["metrics"].items():
            for s, r in sites.items():
                for m in (*controls, "hold"):
                    assert r[m] == previous["issues"][d]["metrics"][b][s][m]
    for method, v in report["checks"].items():
        for name in references:
            ref = checks(report, method, name)
            v[name] = ref
            v["passed"] = v["passed"] and ref["wins"] >= 5 and min(ref["omissions"].values()) > 0
    (out / (study + ".json")).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["regions"]["all"]["mean"])
    print(
        {
            k: (
                v["discount_wins"],
                v["hold"]["wins"],
                v["moving"]["wins"],
                v["average"]["wins"],
                v["coherence"]["wins"],
                v["passed"],
            )
            for k, v in report["checks"].items()
        }
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
