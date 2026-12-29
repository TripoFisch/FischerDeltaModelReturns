"""Sensitivity of the prelaunch freshwater estimate to missing data and filtering."""

import numpy as np
from admittance import astronomy
from frozen import CUTS
from launches import DATES, read, save

from discharge import GAUGES, K, filtered, history_only, residual, usgs


def checks(db, t):
    a = residual(db, t)
    values = np.array(
        [
            [db[key].get(int(at), (np.nan,))[0] for key in GAUGES]
            for at in t - 900 * np.arange(289, -1, -1)
        ]
    )
    tri = values[:, :3].sum(1)
    z = astronomy(t - 900 * np.arange(289, -1, -1))
    x = np.column_stack([np.ones(len(K)), z.real, z.imag])
    vals = []
    for q in values.T:
        valid = np.isfinite(q)
        fit, _, rank, _ = np.linalg.lstsq(x[valid], q[valid], rcond=None)
        w = K[valid]
        if rank != 5 or w.sum() < 0.8:
            return None
        vals.append(float(fit[0] + w @ (q[valid] - x[valid] @ fit) / w.sum()))
    return {
        "renormalized": sum(vals),
        "three": sum(a["stations"][:3]) if None not in a["stations"][:3] else None,
        "godin_three": filtered(tri),
        "completed_25": float(tri[-100:].mean())
        if np.isfinite(tri[-100:]).all()
        else None,
        "four": a["net"],
        "four_filter": a["filtered"],
    }


def run(db, t):
    daily = []
    for i in range(5, -1, -1):
        stamps = t - i * 86400 - 900 * np.arange(95, -1, -1)
        values = np.array(
            [[db[key].get(int(at), (np.nan,))[0] for key in GAUGES] for at in stamps]
        )
        a = astronomy(stamps)
        x = np.column_stack([np.ones(len(stamps)), a.real, a.imag])
        estimate = 0.0
        for q in values.T:
            ok = np.isfinite(q)
            b, _, rank, _ = np.linalg.lstsq(x[ok], q[ok], rcond=None)
            if rank != 5 or ok.sum() < 0.8 * 96:
                estimate = None
                break
            estimate += float(b[0])
        daily.append(estimate)
    early = checks(db, t - 72 * 3600)
    recent = checks(db, t)
    change = {}
    if early and recent:
        for k in early:
            change[k] = (
                None if early[k] is None or recent[k] is None else recent[k] - early[k]
            )
    return {"daily": daily, "early": early, "recent": recent, "change": change}


def main():
    db, _ = usgs()
    before = read("discharge.json")["history"]
    record = {}
    for c in DATES:
        record[c] = {}
        for cut in CUTS:
            end = before[c][cut]["clear"]["recent"]["through"]
            info = run(history_only(db, end + 900 * CUTS[cut], end), end)
            record[c][cut] = info
    save("filtering", record)


if __name__ == "__main__":
    main()
