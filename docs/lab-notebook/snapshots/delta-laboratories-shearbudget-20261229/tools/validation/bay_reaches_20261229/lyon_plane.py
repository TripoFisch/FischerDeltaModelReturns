"""Lock release rotated into a river cross section at known travel time.

This is a diagnostic using bulk inflow values. Equal widths stand for equal
discharge shares. The surveys do not prescribe a time history of forcing.
"""

from lyon import labels, INFO, DIST, here
from plane import Plane
from scipy.fft import dct, idct, dst, idst
import numpy as np, pandas as pd, sys, time


def binning(m, n):
    # m output bins by n input cells.
    x = np.linspace(0, 1, n + 1)
    b = np.linspace(0, 1, m + 1)[:, None]
    w = m * np.maximum(0.0, np.minimum(x[1:], b[1:]) - np.maximum(x[:-1], b[:-1]))
    np.testing.assert_allclose(w.sum(1), 1.0)
    np.testing.assert_allclose(w.sum(0), m / n)
    return w


def tidal(tank, end, extra, on_velocity, quantum):
    nx, nz, dx, dz = tank.shape
    start = tank.t
    if end <= start:
        return
    reps = max(1, int(np.ceil((end - start) / quantum))) if extra else 1
    d = (end - start) / reps
    if extra:
        k = np.arange(nx)
        mu = 4 * np.sin(0.5 * np.pi * k / nx) ** 2 / dx**2
        factor = np.exp(-0.5 * d * extra * mu)

        def diffuse():
            # Neumann scalar, zero exterior vorticity on free-slip side walls.
            a = tank.c
            a[:] = idct(dct(a, norm="ortho", axis=1) * factor, norm="ortho", axis=1)
            if on_velocity:
                a = tank.om[1:-1, 1:-1]
                a[:] = idst(
                    dst(a, type=1, norm="ortho", axis=1) * factor[1:],
                    type=1,
                    norm="ortho",
                    axis=1,
                )

    for j in range(reps):
        if extra:
            diffuse()
        tank.advance(start + d * (j + 1))
        if extra:
            diffuse()
    tank.velocities()


def run(month, n, setting):
    width, h, u, q1, q2, main, trib, _, _, drho = INFO[month]
    f = q2 / (q1 + q2)
    flip = drho > 0
    depth_average = 0.4 / 6 * h * 0.05 * u
    diffusivity = depth_average * dict(less=0.25, more=4.0, clear=0.0).get(setting, 1.0)
    K = diffusivity + 1.5e-9
    nu = diffusivity + 1.0e-6
    ratio = 1 if setting == "square" else 2
    gp = 0 if setting == "blank" else 9.81 * abs(drho)
    wall = setting == "wall"
    use_split = setting.startswith(("all", "tracer"))
    extra = (0.15 * h * 0.05 * u - depth_average) if use_split else 0.0
    vel = setting.startswith("all")
    quantum = 5.0 if "fine" in setting else 20.0
    B = Plane(width, h, n, gp, nu, K, solid=wall, ratio=ratio)
    gate = width * (1.0 - f if flip else f)
    B.fill(gate, mirror=flip)
    nx, nz, dx, dz = B.shape
    S = binning(20, nx)
    T = binning(3, nz)
    rows = []
    for j, dist in sorted(DIST.items(), key=lambda t: t[1]):
        if j == 1 and month != "mars" or j == 45 and month != "octobre":
            continue
        tidal(B, dist / u, extra, vel, quantum)
        data = B.record(gate, rev=flip)
        # Preserve the actual bank order. Density is positive relative to
        # the light stream. Conductivity is higher in the Saône in all runs.
        saone = 1.0 - B.c if flip else B.c
        a = T @ saone[::-1, :] @ S.T
        err = abs(a.mean() - f)
        assert err < 1.0e-8
        for tier in range(3):
            for b in range(20):
                rows.append(
                    dict(
                        month=month,
                        section=j,
                        bin=b,
                        tier=tier,
                        tag=setting,
                        nz=n,
                        nx=nx,
                        time=B.t,
                        steps=B.n,
                        mixing=K,
                        viscosity=nu,
                        gravity=gp,
                        extra=extra,
                        salt=data["salt"],
                        energy=data["energy"],
                        div=data["div"],
                        cfl=data["cfl"],
                        lower=data["low"],
                        peak=data["peak"],
                        balance=err,
                        source=a[tier, b],
                        ec=main + (trib - main) * a[tier, b],
                    )
                )
    print(month, n, setting, B.n, data["salt"], data["cfl"], flush=True)
    return rows


if __name__ == "__main__":
    n = int(sys.argv[1])
    for setting in sys.argv[2:]:
        allrows = []
        for m in labels:
            allrows.extend(run(m, n, setting))
        pd.DataFrame(allrows).to_csv(here / f"lyon-roll-{n}-{setting}.csv", index=False)
