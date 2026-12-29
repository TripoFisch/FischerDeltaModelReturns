"""Blind salt-front measurements from a horizontal Perspex lock.

Data from Nogueira et al. (2011), Rome, tables 1 and 2. The measured density
ratio sets buoyancy. No observed trajectory enters the simulation. The latter
two levels exceed normal seawater. Treat these as numerical density equivalents.
"""

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from pathlib import Path
import fdmr_py as f

HERE = Path(__file__).resolve().parent
G = 9.81
W = 0.2
H = 0.2
T = 10.0
R = f.water_density_kg_m3(0.0, T)
# density in kg/m3, end of slumping time, distance, velocity and Froude.
ROME = [
    (1015, 20.8, 8.5, 0.071, 0.414),
    (1030, 14.7, 6.6, 0.111, 0.458),
    (1045, 18.1, 8.4, 0.141, 0.475),
    (1060, 20.4, 9.1, 0.156, 0.455),
]


def sal(delta):
    return brentq(lambda v: f.water_density_kg_m3(v, T) / R - 1 - delta, 0.0, 180.0)


def model(x, L, sL, sR, **opts):
    n = len(x)
    dx = np.diff(np.r_[0.0, x])
    centers = x - 0.5 * dx
    assert np.min(dx) > 0 and np.min(np.abs(x - L)) < 1e-9
    cells = [([0.0, 0.35], [W, W], [W, W + 0.7], d) for d in dx]
    faces = [
        (i, i + 1, (dx[i] + dx[i + 1]) / 2, 90.0, i - 1, i + 1 if i < n - 2 else -1)
        for i in range(n - 1)
    ]
    block = f.Layered(cells, faces, 0, layers=len(sL[0]), **opts)
    for i, cx in enumerate(centers):
        h, s = sL if cx < L else sR
        assert abs(np.sum(h) - H) < 1e-10
        block.set_cell(i, (np.asarray(h) * W).tolist(), s)
    return block, dx, centers


def toe(x, r, cut):
    j = np.flatnonzero(r >= cut)
    if not len(j):
        return np.nan
    k = j[-1]
    if k + 1 == len(x):
        return x[k]
    return x[k] + (x[k + 1] - x[k]) * (r[k] - cut) / (r[k] - r[k + 1])


def measure(block, dx, cx, s, dt, niter):
    v0, m0 = block.totals()
    vm = sm = 0.0
    for i in range(niter + 1):
        if i:
            block.advance(dt, [], [], (0.0, 0.0), (0.0, 0.0))
        a = np.asarray(block.areas())
        S = np.asarray(block.salinities())
        if not np.isfinite(a + S).all() or np.min(a) < -1e-11 or np.min(S) < -1e-9:
            raise ArithmeticError("invalid water or salt")
        v, m = block.totals()
        vm = max(vm, abs(v / v0 - 1))
        sm = max(sm, abs(m / m0 - 1))
        r = S / s
        maxc = np.where(a > 1e-6 * W, r, 0.0).max(axis=1)
        col = (a * r).sum(axis=1) / a.sum(axis=1)
        var = (a * r * (1 - r) * dx[:, None]).sum() / (m0 / s)
        yield i * dt, maxc, col, var, a, r, vm, sm


def rome(run, dx_nom, layers, method):
    rho, end, dist, ref, fr = ROME[run - 1]
    L = 0.15
    s = sal(rho / 1000.0 - 1)
    u = np.sqrt(G * H * (rho / 1000.0 - 1))
    endt = L * end / u
    ncell = round(3.0 / dx_nom)
    assert ncell % 20 == 0
    x = np.arange(1, ncell + 1) * 3.0 / ncell
    initial = ([H / layers] * layers, [s] * layers)
    empty = ([H / layers] * layers, [0.0] * layers)
    param = {}
    if method == "smooth":
        param = {"manning": 0.0}
    if method == "noshear":
        param = {"interfacial": 0.0}
    if method == "inviscid":
        param = {"manning": 0.0, "interfacial": 0.0}
    if method == "isolines":
        assert layers == 2
        initial = ([0.0, H], [0.0, s])
        empty = ([H, 0.0], [0.0, s])
    block, dx, cx = model(x, L, initial, empty, **param)
    v0, m0 = block.totals()
    assert abs(v0 - 3.0 * W * H) < 1e-10 and abs(m0 - L * W * H * s) < 1e-9
    rows = []
    cut1 = sal((rho / 1000.0 - 1) * 0.01) / s
    for t, r, z, var, a, S, ve, se in measure(block, dx, cx, s, 0.04, int(endt / 0.04)):
        mid = np.where(a > 1e-3 * W, S, 0.0).max(axis=1)
        rows.append(
            [
                t,
                toe(cx, r, cut1),
                toe(cx, r, 0.1),
                toe(cx, r, 0.5),
                toe(cx, z, cut1),
                toe(cx, mid, cut1),
                var,
                ve,
                se,
            ]
        )
    data = np.asarray(rows)
    pars = dict(run=run, dx=dx_nom, layers=layers, setting=method)
    times = pd.DataFrame(
        data, columns="t tip tenth half column deep mixed water salt".split()
    ).assign(**pars)
    out = []
    for name in "tip tenth half column deep".split():
        row = times[name]
        for skip in [0.0, 2.0]:
            sel = times.t * u / L >= skip
            slope, zero = np.polyfit(times.t[sel], row[sel], 1)
            out.append(
                dict(
                    **pars,
                    detection=name,
                    skip=skip,
                    reference=ref,
                    speed=slope,
                    error_pct=100 * (slope / ref - 1),
                    F=slope / u,
                    measured_F=fr,
                    distance_x0=(row.iloc[-1] - L) / L,
                    observed_x0=dist,
                    salinity_equivalent=s,
                    water=ve,
                    salt=se,
                    unmixed_loss=var,
                )
            )
    return times, out


if __name__ == "__main__":
    import sys

    name = sys.argv[1]
    tasks = [(0.025, 2, "default")]
    if name == "suite":
        tasks = [
            (d, n, k)
            for d in (0.025, 0.0125, 0.00625)
            for n, k in (
                (2, "default"),
                (4, "default"),
                (8, "default"),
                (2, "smooth"),
                (2, "noshear"),
                (2, "inviscid"),
                (2, "isolines"),
            )
        ]
    out = []
    failures = []
    traces = []
    for d, n, k in tasks:
        for run in range(1, 5):
            print(run, d, n, k, flush=True)
            try:
                tr, m = rome(run, d, n, k)
                out += m
                traces.append(tr)
            except Exception as e:
                failures.append(dict(run=run, dx=d, layers=n, setting=k, fail=str(e)))
                print(type(e), e)
    if failures:
        pd.DataFrame(failures).to_csv(HERE / f"rome-{name}-failures.csv", index=False)
    if out:
        pd.concat(traces).to_csv(HERE / f"rome-{name}-tracks.csv", index=False)
        pd.DataFrame(out).to_csv(HERE / f"rome-{name}.csv", index=False)
        print(
            pd.DataFrame(out).query("detection=='tip' and skip==0").round(5).iloc[:4].T
        )
