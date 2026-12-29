"""A fixed-height wave test with a prescribed canopy and no fitted hydrodynamics."""

from pathlib import Path
import itertools
import numpy as np
import pandas as pd
from scipy.integrate import quad
import fdmr_py as f

# Möller et al. (2014) manuscript lines 74–80, normal and RMS heights.
POINTS = [
    ("regular", 0.1, 1.5, 0.0),
    ("regular", 0.3, 3.6, 19.5),
    ("regular", 0.6, 3.6, 13.8),
    ("regular", 0.7, 5.1, 16.9),
    ("regular", 0.9, 4.1, 16.9),
    ("irregular", 0.6, 4.0, 14.7),
    ("irregular", 0.7, 6.2, 16.9),
]
BASE = Path(__file__).resolve().parent
G = 9.81
depth = 2.0
distance = 40.0


def eval_wave(kind, H, T, Y, h=0.70, diam=0.0013, n=49 / 0.04, setting="rigid"):
    irregular = kind == "irregular"
    w = 2 * np.pi / T
    k = f.wave_solve_wavenumber(w, depth)
    check, phase, group = f.wave_phase_and_group_speed(T, depth)
    assert np.isclose(w * w, G * k * np.tanh(k * depth), rtol=0.001)
    assert np.isclose(phase, w / k, rtol=0.001)
    # Invariant check only. The equal-depth native operator has no plant term.
    hs = H * np.sqrt(2.0) if irregular else H
    bare, coef, breaking = f.wave_shoal_significant_height(hs, T, depth, depth)
    assert not breaking and np.isclose(coef, 1) and np.isclose(k, check)
    assert np.isclose(bare, hs, atol=1.0e-8)
    unit = 0.5 * w / np.sinh(k * depth)
    reynolds = unit * H * diam / 1.0e-6
    if setting == "fit":
        # Deliberately labeled same-study fitted comparator only.
        cd = (
            0.159 + (227.3 / reynolds) ** 1.615
            if irregular
            else -0.046 + (305.5 / reynolds) ** 0.977
        )
    elif setting == "independent":
        # Seagrass comparison in the source, supplementary table 2.
        cd = 0.06 + (153.0 / reynolds) ** 1.45
    elif setting == "native":
        cd = 0.0
    else:
        cd = 1.0
    if setting == "half":
        h *= 0.5
    # Integral per unit width of the cube of orbital speed, normalized by H^3.
    u = np.sinh(k * h)
    moment = unit**3 * (u + u**3 / 3.0) / k
    assert np.isclose(moment, quad(lambda z: (unit * np.cosh(k * z)) ** 3, 0, h)[0])
    # d(E Cg)/dx = -rho Cd n D /2 * <int |u|^3 dz>. E = rho g H^2/8.
    factor = (3 * np.sqrt(np.pi) / 4) if irregular else 1.0
    loss = 8 / (3 * np.pi * G * group) * cd * n * diam * moment * factor
    final = H / (1 + loss * distance * H)
    reduction = 100 * (1.0 - final / H)
    assert 0 <= reduction <= 100
    return dict(
        wave=kind,
        H=H,
        T=T,
        group=group,
        Re=reynolds,
        stems=n,
        height=h,
        diameter=diam,
        model=setting,
        drag=cd,
        observed=Y,
        predicted=reduction,
        error=reduction - Y,
    )


def main():
    rows = []
    for args in POINTS:
        for name in ("native", "rigid", "half", "independent", "fit"):
            base = eval_wave(*args, setting=name)
            corners = [
                eval_wave(*args, h, d, n / 0.04, setting=name)["predicted"]
                for h, d, n in itertools.product(
                    (0.69, 0.71), (0.0010, 0.0016), (26, 72)
                )
            ]
            rows.append(dict(**base, min_corner=min(corners), max_corner=max(corners)))
    a = pd.DataFrame(rows)
    a.to_csv(BASE / "gwk-wave.csv", index=False)
    print(
        a.pivot_table(
            index=["wave", "H", "T", "observed"], columns="model", values="predicted"
        )
        .round(1)
        .to_string()
    )
    print(a.groupby("model").error.agg(["mean", lambda x: x.abs().mean()]).round(2))


if __name__ == "__main__":
    main()
