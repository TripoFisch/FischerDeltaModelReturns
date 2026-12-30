"""Let the sign of surface heating evolve with a forced water column."""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat
from parcels import verify
from projection import (
    CONTROL,
    KEYS,
    SITES,
    STEP,
    connect,
    evaluate,
    factor,
    load,
    oq,
    prepare,
    readings,
)

NAMES = ("constant", "renewal", "none")
REFS = (*CONTROL, "residual")


def evolve(air, initial, depth, extra):
    capacity = heat.RHO_CP * depth
    temp = initial
    flux = []
    for step, added in enumerate(extra):
        q = air.flux(step, temp) + added
        flux.append(q)
        temp += STEP * q / capacity
    closure = abs((temp - initial) * capacity - STEP * sum(flux)) / max(1.0, STEP * sum(abs(v) for v in flux))
    assert np.isfinite(temp) and closure < 1.0e-8
    days = np.arange(0, len(extra), 96)
    means = [float(np.mean(flux[i : i + 96])) for i in days]
    assert len(days) >= 7
    values = [factor(means[max(i, 6) - 6 : max(i, 6) + 1]) for i in range(len(days))]
    mid = (days + np.minimum(len(flux), days + 96)) / 2.0
    weights = np.interp(np.arange(len(flux)) + 0.5, mid, values)
    return weights, {"closure": float(closure), "means": means, "weights": values}


def forecast(d, work, root, out, conn, folder):
    path = out / "project" / (d + ".json")
    meta = load(path)
    issue = meta["issue"]
    case, packet, _, rec = prepare(d, work, root)
    assert case[1] == meta["water"] and rec["driver_sha256"] == meta["driver"]
    n = int(rec["supported_h"] * 4)
    t = issue + np.arange(1, n + 1) * STEP
    idx = (t - packet["start"]) // STEP
    assert np.array_equal(packet["start"] + idx * STEP, t)
    fields = {
        k: np.asarray(packet["weather"][k])[idx]
        for k in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    air = oq.surface_exchange.Atmosphere(fields, t, case[2]["temperature"]["scalars"])
    with np.load(path.with_suffix(".npz")) as orig, np.load(root / "tags" / (d + ".npz")) as tags:
        arrays = {k: orig[k] for k in (*REFS, "sites", "times")}
        np.testing.assert_array_equal(tags["times"][:n], t)
        np.testing.assert_array_equal(orig["times"][:n], t)
        assert list(tags["sites"]) == list(orig["sites"]) == list(SITES)
        u = np.clip(tags["initial"][:n].astype(float), 0.0, 1.0)
    meta.update(columns={})
    for name in NAMES:
        arrays[name] = arrays["base"].copy()
    for i, s in enumerate(SITES):
        if s not in meta["estimates"]:
            continue
        old = meta["estimates"][s]
        z = readings(conn, s, issue - 99 * STEP, issue)
        assert len(z) == meta["history"][s]["n"] and max(z) <= issue
        temp = float(np.mean([a for a, _ in z.values()]))
        meta["columns"][s] = {}
        for name, wt in zip(NAMES, (np.ones(n), u[:, i], np.zeros(n)), strict=True):
            a, summary = evolve(air, temp, old["depth_m"], old["residual_W_m2"] * wt)
            meta["columns"][s][name] = summary
            arrays[name][:n, i] = a * arrays["moving"][:n, i] + (1.0 - a) * arrays["partition"][:n, i]
    np.savez(folder / (d + ".npz"), **arrays)
    (folder / path.name).write_text(json.dumps(meta, allow_nan=False) + "\n")


def run(work, root, db, out):
    verify(root)
    folder = out / "column"
    folder.mkdir(exist_ok=True)
    with closing(connect(db)) as conn:
        for d in KEYS:
            forecast(d, work, root, out, conn, folder)
    evaluate(
        folder,
        db,
        out,
        "column",
        load(out / "projection.json"),
        REFS,
        NAMES,
        ("average", "coherence", "residual"),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
