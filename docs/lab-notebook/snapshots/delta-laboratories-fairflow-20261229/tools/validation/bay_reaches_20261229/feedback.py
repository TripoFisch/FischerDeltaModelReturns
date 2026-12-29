"""Bulk feedback and thermally reversed river-contact checks."""

from lyon_plane import Plane, binning, INFO, DIST, labels, here
import numpy as np, pandas as pd, sys
from sorting import test, cols
from pathlib import Path


def at(width, h, u, f, rho, shear, n, setting, sections):
    gp = 9.81 * abs(rho)
    if setting == "zero":
        gp = 0.0
    reverse = (rho > 0) != (setting == "flipped")
    gate = width * (1 - f if reverse else f)
    nominal = 0.4 / 6 * 0.05 * h * u
    scales = dict(half=0.5, jump=shear / u, combined=np.hypot(0.5, shear / u))
    scalar = nominal * scales.get(setting, 1.0)
    b = Plane(width, h, n, gp, scalar + 1.0e-6, scalar + 1.5e-9, ratio=2.0)
    b.fill(gate, mirror=reverse)
    nx, nz, dx, dz = b.shape
    S = binning(20, nx)
    T = binning(3, nz)
    spacing = 5.0 if setting.endswith("fine") else 20.0
    feedback = setting.startswith(("local", "bulk"))
    for j, x in sorted(sections.items(), key=lambda p: p[1]):
        goal = x / u
        while goal - b.t > 1.0e-9:
            if feedback:
                topbottom = b.c[0] - b.c[-1]
                strength = (
                    np.maximum(0.0, topbottom).mean()
                    if setting.startswith("local")
                    else max(0.0, topbottom.mean())
                )
                ri = strength * gp * h / (0.05 * u) ** 2
                nu = 1.0e-6 + scalar / (1.0 + 5.0 * ri) ** 2
                K = 1.5e-9 + scalar / (1.0 + 5.0 * ri) ** 3
                b.parts = (gp, nu, K, b.parts[-1])
                b.visc = 2 * max(nu, K) * (1 / dx**2 + 1 / dz**2)
            b.advance(min(goal, b.t + spacing) if feedback else goal)
        a = T @ b.c[::-1, :] @ S.T
        if reverse:
            a = 1.0 - a
        record = b.record(gate, rev=reverse)
        err = abs(a.mean() - f)
        assert err < 1.0e-8 and record["low"] >= -1e-7 and record["peak"] < 1.0000001
        assert record["div"] < 1.0e-8 and record["salt"] < 1.0e-8
        assert abs(b.t - goal) < 1.0e-8
        yield (
            j,
            a,
            dict(
                n=n,
                method=setting,
                steps=b.n,
                cfl=b.cfl,
                viscosity=b.parts[1],
                diffusion=b.parts[2],
                mean=f,
                rho=rho,
                flip=reverse,
                mistake=err,
                energy=(b.energy() / b.init_energy if b.init_energy else 0.0),
                low=record["low"],
                high=record["peak"],
                vorticity=float(np.max(abs(b.om))),
                peak=float(abs(b.u).max()),
                bed=float(b.u[0].mean()),
                top=float(b.u[-2].mean()),
                force=gp,
                time=b.t,
            ),
        )


def play(n, setting):
    rows = []
    for m in labels:
        w, h, u, q1, q2, _, _, _, _, rho = INFO[m]
        shear = dict(mars=0.833 - 0.555, mai=0.893 - 0.520, octobre=0.106 - 0.105)[m]
        sections = {
            j: x
            for j, x in DIST.items()
            if (j != 1 or m == "mars") and (j != 45 or m == "octobre")
        }
        for j, a, r in at(w, h, u, q2 / (q1 + q2), rho, shear, n, setting, sections):
            for l in range(3):
                for c in range(20):
                    rows.append(
                        dict(month=m, section=j, tier=l, bin=c, source=a[l, c], **r)
                    )
        print(n, m, setting, r["steps"], r["cfl"], flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(here / f"stabilityriver-{n}-{setting}.csv", index=False)


def quebec():
    # From upstream looking downstream, positive transverse coordinate
    # runs from the cold bank to the warm bank. Mirror checks stay implicit.
    rows = []
    for v, q, suffix in [(0.071, 0.0020, 1), (0.040, 0.0011, 2)]:
        h = 0.07
        B = 0.5
        U = (q + 0.002) / (B * h)
        s = 0.071 - v
        for label, rho in [("eq", 0.0), ("lo", 0.33), ("hi", 0.66)]:
            for n in (12, 24, 48):
                for treatment in ("primary", "bulk", "half", "jump"):
                    for _, a, r in at(
                        B,
                        h,
                        U,
                        0.002 / (0.002 + q),
                        -rho / 1000,
                        s,
                        n,
                        treatment,
                        {1: 4 * h},
                    ):
                        F = lambda u: (
                            u / np.sqrt(9.81 * h * rho / 1000.0) if rho else np.nan
                        )
                        if not rho:
                            assert r["peak"] < 1.0e-12
                        rows.append(
                            dict(
                                case=label + str(suffix),
                                V=v,
                                Q=q,
                                U=U,
                                FD=F(U),
                                Fl=F(v),
                                Fr=F(0.071),
                                span=4 * h / B / F(U) if rho else 0.0,
                                contrast=float((a[2] - a[0]).mean()),
                                **r,
                            )
                        )
    pd.DataFrame(rows).to_csv(here / "quebec-check.csv", index=False)


def review():
    files = sorted(here.glob("stabilityriver-*.csv"))
    table = pd.concat([pd.read_csv(f) for f in files])
    table["tag"] = table.n.astype(str) + "-" + table.method
    d = pd.read_csv(here / "lyon-depth.csv")
    prediction = table.pivot(index=cols, columns="tag", values="source")
    test(prediction, d, "feedback")
    for setting, name in [("primary", "primary"), ("zero", "blank")]:
        a = pd.read_csv(here / f"lyon-roll-24-{name}.csv").set_index(cols).source
        np.testing.assert_allclose(
            prediction["24-" + setting], a.loc[prediction.index], atol=1.0e-12, rtol=0.0
        )


if __name__ == "__main__":
    if sys.argv[1] == "review":
        review()
    elif sys.argv[1] == "quebec":
        quebec()
    else:
        play(int(sys.argv[1]), sys.argv[2])
