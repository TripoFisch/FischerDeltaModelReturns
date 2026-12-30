"""Summarize the same trusted network caches for harmonic response."""

import pickle
import sys
from pathlib import Path

import numpy as np
from components import OMEGA, components
from water import CASES, SITES, digest


def finite_drag(q):
    """Return equivalent |q| at the chosen frequency. No observed series."""
    mean_abs = np.abs(q).mean(axis=0)
    basis = np.exp(-1j * OMEGA * np.arange(len(q)) * 900) * 2 / len(q)
    first = basis @ (q - q.mean(axis=0))
    force = q * abs(q)
    second = basis @ (force - force.mean(axis=0))
    denom = abs(first) ** 2
    eligible = (abs(first) >= 0.05 * mean_abs) & (denom > 0)
    drag = np.divide(
        (second * first.conjugate()).real,
        denom,
        out=np.zeros_like(mean_abs),
        where=eligible,
    )
    use = eligible & (drag > 0)
    return np.where(use, 0.5 * drag, mean_abs), ~use


def extract(w, september, folder, date):
    from fdmr_plugins.dsm2 import operated_quality as oq

    ref = CASES[date]
    base = september if date == "09-18" else w if date == "11-19" else w / date
    source = base / "network.pickle"
    if digest(source) != ref["water_sha256"]:
        raise ValueError("Different hydraulic cache")
    with source.open("rb") as binary:
        g, water, ch, z = pickle.load(binary)
    clock = oq.clock_of(g, water)
    ids = np.flatnonzero((clock > ref["issue"]) & (clock % 900 == 0))
    net = g.net
    time = clock[ids]
    assert np.all(np.diff(time) == 900) and time[-1] == ref["last"]
    coverage = oq.surface_exchange.sections(ch, z, water)
    length = np.array(net.length, float)
    area = np.mean(water.volume[ids], axis=0, dtype=np.float64) / length
    width = np.mean(coverage.surface[ids], axis=0, dtype=np.float64) / length
    perimeter = np.mean(coverage.perimeter[ids], axis=0, dtype=np.float64)
    qmid = water.flow[ids].mean(axis=2, dtype=float)
    mean_abs = np.abs(qmid).mean(axis=0)
    effective, fallback = finite_drag(qmid)
    manning = coverage.manning
    data = {
        "clock": time,
        "length": length,
        "area": area,
        "width": width,
        "perimeter": perimeter,
        "effective": effective,
        "fallback": fallback,
        "abs_flow": mean_abs,
        "n": manning,
        "start": net.up,
        "end": net.down,
        "boundary": net.is_boundary,
        "codes": [n if isinstance(n, (int, np.integer)) else -1 for n in g.channel_ids],
    }
    for site, (code, feet) in SITES.items():
        k = g.channel_ids.index(code)
        fraction = feet * 0.3048 / length[k]
        q = water.flow[ids, k].astype(float)
        data[site + "q"] = q[:, 0] * (1 - fraction) + q[:, 1] * fraction
        pos = (z[k].shape[1] - 1) * fraction
        j = min(int(pos), z[k].shape[1] - 2)
        data[site + "z"] = z[k][ids, j].astype(float) * (1 - (pos - j)) + z[k][
            ids, j + 1
        ] * (pos - j)
    target = g.channel_ids.index(172)
    q = water.flow[ids, target].astype(float).mean(axis=1)
    heads = z[target][ids, 0].astype(float) - z[target][ids, -1].astype(float)
    data["q0"], data["head"] = components([q, heads])
    main = g.channel_ids.index(30)
    assert net.up[main] == net.down[target]
    data["main_stages"] = z[main][ids].astype(float)
    data["east_head"] = z[target][ids, -1].astype(float)
    assert all(np.isfinite(s).all() for s in data.values())
    print(
        date,
        len(length),
        sum(area <= 0),
        sum(perimeter <= 0),
        sum(width <= 0),
        sum(manning <= 0),
        len(time),
        flush=True,
    )
    np.savez(folder / (date + ".npz"), **data)


if __name__ == "__main__":
    extract(*map(Path, sys.argv[1:4]), sys.argv[4])
