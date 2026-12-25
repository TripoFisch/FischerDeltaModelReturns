"""Replace C135's prescribed target curves with paired RWS records."""

import json
import math

import fdmr_py
import numpy as np
from fdmr_adapters import rws
from fdmr_plugins import layered
from stage import interpolate
from support import DATA, save, stats, utc

DX, DT, N = 750.0, 600, 44
SITE = 29
UPSTREAM = "krimpenaandelek.lek"
MOUTH = "hoekvanholland"
LEK = "rotterdam.lekhaven"


def gauge(period, site, depth=None):
    kind = "Cl" if depth else "z"
    raw = json.loads((DATA / "more" / f"lek_{period}_{site}_{kind}.json").read_bytes())
    return [(p.t, p.value) for p in rws.parse(raw, 1 if depth else 0.01, depth)]


def exchange(x, y, v, w, secs, tau):
    """Exact decay of the concentration difference between well-mixed volumes."""
    if min(v, w) <= 0:
        return x, y
    dm = (x - y) * (-math.expm1(-secs / tau)) * v * w / (v + w)
    return x - dm / v, y + dm / w


def replay(period, pocket, deep, *, corridor=None, braked=False, site=SITE):
    cells = [
        (
            [-15.5 + 0.09 * i, -10.0, -4.5, 6.0],
            [380.0, 420.0, 450.0, 490.0],
            [395.0, 435.0, 465.0, 510.0],
            DX,
        )
        for i in range(N)
    ]
    if corridor is not None:
        cells = corridor
    n_cells = len(cells)
    dx = cells[0][3]
    faces = (
        [(-1, 0, dx, 90.0, -1, 1)]
        + [(i, i + 1, dx, 90.0, i, i + 2 if i + 2 < n_cells else -1) for i in range(n_cells - 1)]
        + [(n_cells - 1, -2, dx, 90.0, n_cells - 1, -1)]
    )
    block = fdmr_py.Layered(
        cells,
        faces,
        2,
        layers=3,
        manning=0.028,
        interfacial=1.4e-4,
        entrainment=1.5e-5,
        exchange=7.2e-6,
        instability_exchange=1.0e-3,
        dispersion=22.0,
    )
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(9.5, 3.0)
    block.set_geometry_form_drag(True)
    if braked:
        block.set_ri_braked_exchange(True)
    block.set_still(0.0, [-3.5, -8.5], [0.25, 4.0, 14.0])
    dock = [0.25, 14.0]
    levels = gauge(period, MOUTH)
    times = levels[0][0] + np.arange(1441) * DT
    boundary = np.array(
        [
            interpolate(d, times, max_gap=6000)
            for d in (
                levels,
                gauge(period, UPSTREAM),
                *(gauge(period, MOUTH, z) for z in (-250, -450, -900)),
            )
        ]
    )
    if not np.isfinite(boundary).all():
        raise ValueError((period, "incomplete forcing", np.isnan(boundary).sum(1)))

    def bc(i):
        a, b, *chloride = boundary[:, i]
        return [
            ("level", a, [-4.0, -7.0], (np.array(chloride) / 554.0).tolist()),
            ("level", b, [-3.5, -6.75] if deep else [-4.5, -14.0], [0.16] * 3),
        ]

    sensors = [(LEK, z, site) for z in (-250, -500, -700)]
    if corridor is None and site == SITE:
        sensors += [("spijkenisse.oudemaas.brug", z, 34) for z in (-250, -450, -900)]
    net = 0.0
    out = []
    maximum = 0.0
    flags = steps = 0
    export = 0.0
    spin = 2 * 86400 // DT
    for k in range(1, len(times)):
        n, bad, ports = block.advance(DT, bc(k - 1), bc(k), (0.0, 0.0), (0.0, 0.0))
        steps += n
        flags += bad
        if pocket:
            a = block.areas()[site]
            s = list(block.salinities()[site])
            for i, j, w, tau, weight in (
                (0, 0, 1.25e6 * 6.5, 12600, 0.5),
                (1, 0, 1.25e6 * 6.5, 12600, 0.5),
                (2, 1, 0.6e6 * 5, 18000, 1.0),
            ):
                v = a[i] * dx
                x, y = s[i], dock[j]
                s[i], dock[j] = exchange(x, y, v, w, weight * DT, tau)
                maximum = max(maximum, abs((s[i] - x) * v + (dock[j] - y) * w))
            block.set_cell(site, a, s)
        if k > spin:
            export += ports[1][3] * 1e-3
            net += ports[1][0] - ports[1][1]
            z, s = block.levels(), block.salinities()
            out.append(
                [
                    554.0 * layered.sample_p1_profile(z[i], s[i], depth / 100)
                    for _, depth, i in sensors
                ]
                + [554.0 * dock[0], 554.0 * dock[1]]
            )
    # Fixed elevations in NAP. No empirical scaling at either scoring site.
    result = {}
    for j, (site, depth, i) in enumerate(sensors):
        observed = interpolate(
            gauge(period, site, depth), times[spin + 1 :], max_gap=DT
        )
        result[f"{site}_{depth}"] = stats(observed, np.array(out)[:, j])
        if pocket and j in (0, 2):
            result[f"dock_{depth}"] = stats(observed, np.array(out)[:, len(sensors) + j // 2])
    return dict(
        start=utc(times[0]),
        end=utc(times[-1]),
        scores=result,
        unstable_steps=flags,
        cell_steps=steps * n_cells,
        mean_upstream_input_m3s=net / (len(out) * DT),
        exchange_residual_psu_m3=maximum,
        salt_out_inland_tonnes=export,
    )


if __name__ == "__main__":
    results = {}
    for period in ("autumn", "pia", "oct"):
        for dock in (False, True):
            for deep in (False, True):
                name = f"{period}_dock{int(dock)}_deep{int(deep)}"
                r = results[name] = replay(period, dock, deep)
                print(
                    name,
                    r["unstable_steps"],
                    [round(i.get("rmse", -1)) for i in r["scores"].values()],
                    flush=True,
                )
    save("lekhaven", results)
