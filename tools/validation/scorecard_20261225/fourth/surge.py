"""Raritan timing tests using only external information for boundary reconstruction."""

from dataclasses import replace
from unittest.mock import patch

import numpy as np
from storm import (
    DATA,
    KB,
    RIVERS,
    ROOT,
    SA,
    STORMS,
    compare,
    experiment,
    iso,
    level,
    open_network,
    save,
    stamp,
    usgs,
    utc,
)


def inputs():
    base = experiment(105).c102_mod
    base.c96.CACHE_DIR = DATA / "cache/c96"
    frozen = []
    drive = open_network.drive

    def take(region, name, source, start, steps):
        frozen.append(
            source("noaa-tides", "8531680", "water_level", start, start + steps * 300)
        )
        return drive(region, name, source, start, steps)

    with (
        patch.object(base, "_ogc_query", return_value=[]),
        patch.object(open_network, "drive", take),
    ):
        base.run_c102b_sandy_raritan_and_shoulder_timing()
    return base, frozen[-1]


def drive(base, key, sea=None):
    a, b = STORMS[key]
    start, end = stamp(iso(a)), stamp(iso(b))
    dt = 300
    steps = (end - start) // dt
    inlet = sea if sea is not None else level(key, "8531680")
    inflow = {s: usgs(key, s) for s in RIVERS if key != "sandy" or s != "01358000"}
    if key == "sandy":
        inflow["01358000"] = base.c96.fetch_usgs_series(
            "01358000", "00060", iso(a), iso(b)
        )
    streams = dict(inflow, **{"8531680": inlet, "8516945": level(key, "8516945")})

    def source(src, site, q, t0, t1):
        if q not in ("discharge", "water_level"):
            return []
        data = streams[site]
        if not data:
            raise ValueError(site)
        return base.c96.densify_for_drive(data, t0, t1, q, 0.0)

    drv = open_network.drive(ROOT / "regions/ny-harbor", "tidal", source, start, steps)
    return drv, start, end


def run(base, key, sea=None, dt=300):
    drv, start, end = drive(base, key, sea)
    r = drv.run
    count = (end - start) // dt

    def refine(seq):
        return [
            (
                i,
                np.interp(
                    np.arange(1, count + 1) * dt, np.arange(1, len(v) + 1) * r.dt, v
                ).tolist(),
            )
            for i, v in seq
        ]

    if dt != r.dt:
        drv = replace(
            drv,
            run=replace(
                r, dt=dt, steps=count, stage=refine(r.stage), inflow=refine(r.inflow)
            ),
        )
    sv = open_network.solver(drv)
    z = []
    for _ in range(count):
        sv.step([], [])
        z.append(sv.node_levels())
    z = np.array(z)
    actual = []
    for j, x in drv.run.stage:
        actual.append(
            [max(abs(z[:-1, j] - np.asarray(x)[i : i + count - 1])) for i in (0, 1)]
        )
    if max(x[0] for x in actual) > 1.0e-6:
        raise ValueError("stage clock")
    t = np.arange(start + 2 * 86400, end + 1, 360)
    if key == "sandy":
        t = t[(t >= stamp("2012-10-29T06")) & (t <= stamp("2012-10-31"))]
    ids = drv.net.node_ids

    def at(site):
        return np.interp(t, start + dt * np.arange(1, count + 1), z[:, ids.index(site)])

    return t, {SA: at("perth-amboy"), KB: at("great-kills-fairway")}, actual


def continuation(frozen, kind):
    # C102 extends the missing inlet by a delayed outer-coast surge plus an
    # eyewall pulse. Keep its post-event tail and the entire measured limb.
    ts, y = np.array(frozen).T.copy()
    gauge = level("sandy", "8531680")
    fail, last = gauge[-1]
    assert fail == stamp("2012-10-29T23:36") and last == 3.175
    t, z = np.array(gauge[-11:]).T
    slope = np.polyfit(t - fail, z, 1)[0]
    head = 0.274
    last + head
    mask = (ts > fail) & (y > last)
    if kind == "original":
        return frozen
    y[mask] = last + (y[mask] - last) * head / (y.max() - last)
    if kind == "mark":
        return list(zip(ts, y))
    # Shape uncertainty from the last observed rise and surveyed remaining rise.
    # The linear case bounds the earliest peak if that rise does not accelerate.
    # Deceleration to zero at constant rate gives the parabolic case.
    x = (ts - fail) * slope / head
    if kind == "linear":
        crest = 1.0 - abs(x - 1)
    elif kind == "wave":
        crest = np.sin(np.clip(x, 0, np.pi))
    elif kind == "rounded":
        crest = x - 0.25 * x * x
    else:
        raise ValueError(kind)
    # Join the receding outer-coast reconstruction at the first crossing
    # below the last live height. No changes to the interior station clock.
    y[mask] = last + head * np.maximum(0.0, crest[mask])
    return list(zip(ts, y))


def main():
    base, frozen = inputs()
    result = {}
    for key, kind, dt in [
        ("sandy", name, 300)
        for name in ("original", "mark", "linear", "rounded", "wave")
    ] + [
        ("sandy", "original", 60),
        ("sandy", "wave", 60),
        ("dec", "observed", 300),
        ("jan", "observed", 300),
    ]:
        sea = continuation(frozen, kind) if key == "sandy" else None
        t, values, error = run(base, key, sea, dt)
        case = key + "_" + kind + "_" + str(dt)
        entry = result[case] = {"clock_error": error}
        if sea:
            ti, hi = max(sea, key=lambda p: p[1])
            entry["inlet"] = [utc(ti), hi]
        for site in [SA, KB] if sea else [KB]:
            x = values[site]
            r = entry[site] = compare(base, key, site, t, x)
            r["shore"] = compare(base, key, site, t, x, True)
            z = r["wind"]
            print(
                case,
                site,
                round(z["rmse"], 4),
                z.get("peak"),
                z.get("lag_min"),
                r.get("peak_only"),
                flush=True,
            )
        save("surge", result)


if __name__ == "__main__":
    main()
