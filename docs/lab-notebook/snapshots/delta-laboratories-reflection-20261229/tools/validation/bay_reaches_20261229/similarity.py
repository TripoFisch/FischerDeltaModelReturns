"""Geometric similarity and moving interface tests in private validation."""

from pathlib import Path
import sys, itertools
import numpy as np
import pandas as pd
import fdmr_py as f
from roma import G, R, T, H, W, ROME, measure, toe, sal

HERE = Path(__file__).resolve().parent


def tank(
    length, gate, h1, s1, h2, s2, target_dx, scale, n=0.025, ci=1e-3, reverse=False
):
    # Keep the gate and walls exact when choosing integral cell counts.
    X = np.r_[
        np.linspace(0.0, gate, round(gate / target_dx) + 1),
        np.linspace(gate, length, round((length - gate) / target_dx) + 1)[1:],
    ]
    dx = np.diff(X) * scale
    cx = (X[1:] + X[:-1]) * 0.5 * scale
    assert abs(np.sum(h1) - H) < 1e-12 and abs(np.sum(h2) - H) < 1e-12
    N = len(dx)
    w = W * scale
    if reverse:
        dx = dx[::-1]
        cx = scale * length - cx[::-1]
        gate = length - gate
        h1, h2 = h2, h1
        s1, s2 = s2, s1
    cells = [([0.0, 0.35 * scale], [w, w], [w, w + 0.7 * scale], d) for d in dx]
    faces = [
        (i, i + 1, (dx[i] + dx[i + 1]) * 0.5, 90.0, i - 1, i + 1 if i < N - 2 else -1)
        for i in range(N - 1)
    ]
    tank = f.Layered(
        cells, faces, 0, layers=len(s1), manning=n * scale ** (1 / 6), interfacial=ci
    )
    for i, x in enumerate(cx):
        h, s = (h1, s1) if x < gate * scale else (h2, s2)
        tank.set_cell(i, (w * np.asarray(h) * scale).tolist(), s)
    return tank, dx, cx


def release(u, buffer):
    if buffer < 0:
        return [0, H], [0, u], [H, 0], [0, u]
    return (
        [H * buffer, H * (1 - buffer)],
        [u, u],
        [H * (1 - buffer), H * buffer],
        [0, 0],
    )


def sample(
    length, gate, dx, scale, init, delta, dt, tmax, n=0.025, ci=0.001, reverse=False
):
    block, D, x = tank(length, gate, *init, dx, scale, n, ci, reverse)
    niter = round(tmax / dt)
    s = sal(delta)
    cut = sal(0.01 * delta) / s
    left = x < scale * (length - gate if reverse else gate)
    outside = left if reverse else ~left
    m0 = block.totals()[1]
    rows = []
    for t, r, z, var, a, S, ve, se in measure(
        block, D, x, s, dt * np.sqrt(scale), niter
    ):
        # also require 1 mm resolved physical thickness for a detector.
        deep = np.where(a > 1e-3 * W * scale**2, S, 0.0).max(axis=1)
        mass = np.sum((a * S * s).sum(axis=1)[outside] * D[outside]) / m0
        xf = (length - x[::-1] / scale) if reverse else x / scale
        rr = r[::-1] if reverse else r
        zz = z[::-1] if reverse else z
        y = deep[::-1] if reverse else deep
        rows.append(
            [
                t / np.sqrt(scale),
                toe(xf, rr, cut),
                toe(xf, rr, 0.1),
                toe(xf, zz, cut),
                toe(xf, y, cut),
                var,
                mass,
                ve,
                se,
            ]
        )
    return pd.DataFrame(
        rows, columns="t tip tenth column thick loss gate water salt".split()
    )


def rome(label):
    rows = []
    if label == "scales":
        tasks = itertools.product(
            [0.025, 0.0125, 0.00625], [1.0, 10.0, 100.0], [-1, 0.5], [0.0, 0.001]
        )
    else:
        assert label == "film"
        tasks = itertools.product(
            [0.025, 0.0125, 0.00625], [1.0, 10.0, 100.0], [0.001, 0.01, 0.1], [0.001]
        )
    for d, q, b, c in tasks:
        print(d, q, b, c, flush=True)
        for j, (rho, a, _, ref, F) in enumerate(ROME, 1):
            delta = rho / 1000 - 1
            L = 0.15
            u = np.sqrt(G * H * delta)
            dt = 0.04
            tmax = int(L * a / u / dt) * dt
            p = sample(3.0, L, d, q, release(sal(delta), b), delta, dt, tmax, ci=c)
            for k in ["tip", "tenth", "column", "thick"]:
                for skip in [0.0, 2.0]:
                    sel = p.t * u / L >= skip
                    vel = np.polyfit(p.t[sel], p[k][sel], 1)[0]
                    rows.append(
                        dict(
                            run=j,
                            dx=d,
                            scale=q,
                            buffer=b,
                            ci=c,
                            detection=k,
                            skip=skip,
                            speed=vel,
                            reference=ref,
                            error_pct=100 * (vel / ref - 1),
                            F=vel / u,
                            measured_F=F,
                            gate=p.gate.iloc[-1],
                            loss=p.loss.iloc[-1],
                            water=p.water.max(),
                            salt=p.salt.max(),
                        )
                    )
    a = pd.DataFrame(rows)
    a.to_csv(HERE / f"rome-{label}.csv", index=False)
    assert a.water.max() < 1e-7 and a.salt.max() < 1e-7 and np.isfinite(a.speed).all()
    print(
        a.query("detection=='tip' and skip==0")
        .pivot_table(index=["ci", "scale", "buffer"], columns="dx", values="error_pct")
        .round(1)
    )


if __name__ == "__main__":
    rome(sys.argv[1])
