"""Bridge control in the Rječina. Approximate reading of figures 6-7.

Krvavica, Kožar, Travaš and Ožanić (2017), JHH 65, 49-59.
https://doi.org/10.1515/johh-2016-0039
All coordinates read on page 8 rendered to 1072 x 1516 with PDFium.
These are digitized scenario inputs and field readings. No reproduced art.
"""

import os, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import brentq
from itertools import product

HERE = Path(__file__).resolve().parent
sha = "27780274d8b195723f65298245ca4f91ace19127767fd2c82328ecbac74a85fe"
# (x,y) pixels at independent bed and width vertices in figure 6.
Z = [
    [277, 178],
    [285, 188],
    [288, 193],
    [293, 224],
    [297, 222],
    [304, 210],
    [308, 211],
    [313, 219],
    [315, 228],
    [321, 222],
    [326, 220],
    [334, 227],
    [341, 224],
    [355, 227],
    [362, 230],
    [369, 240],
    [373, 239],
    [380, 230],
    [387, 225],
    [390, 231],
    [394, 248],
    [401, 289],
    [404, 291],
    [408, 251],
    [417, 261],
    [420, 248],
    [426, 251],
    [428, 249],
    [430, 250],
    [454, 250],
    [459, 252],
    [462, 257],
    [465, 283],
    [470, 281],
    [474, 286],
    [488, 286],
    [497, 295],
    [506, 298],
    [511, 316],
    [515, 317],
    [521, 298],
    [526, 295],
]
W = [
    [587, 330],
    [588, 290],
    [593, 271],
    [596, 270],
    [600, 283],
    [604, 290],
    [609, 290],
    [616, 280],
    [622, 281],
    [626, 275],
    [641, 281],
    [650, 276],
    [662, 266],
    [670, 262],
    [675, 265],
    [682, 270],
    [688, 271],
    [693, 261],
    [699, 260],
    [703, 252],
    [707, 211],
    [709, 205],
    [711, 214],
    [713, 210],
    [716, 210],
    [719, 200],
    [723, 195],
    [728, 199],
    [733, 200],
    [750, 194],
    [762, 192],
    [769, 213],
    [772, 214],
    [781, 198],
    [788, 188],
    [793, 185],
    [799, 190],
    [803, 198],
    [806, 199],
    [808, 197],
    [810, 203],
    [812, 207],
    [816, 201],
    [819, 201],
    [825, 211],
]
# Q in m3/s, pixel at 200 m and 1000 m, pixel at 0 and -4 m,
# downstream stage from drawn boundary, then the hollow *circles* only.
OBS = [
    (
        5.1,
        577.5,
        802.5,
        505,
        646,
        0.05,
        [
            (675, 530),
            (682, 531),
            (692, 529),
            (702, 532),
            (707, 530),
            (746, 531),
            (752, 528),
            (799, 530),
            (809, 524),
            (825, 521),
        ],
    ),
    (
        10.0,
        269.5,
        499,
        789.5,
        934.5,
        0.11,
        [(441, 833), (447, 831), (495, 830), (505, 820), (522, 816)],
    ),
    (
        16.3,
        580,
        811,
        789.5,
        934.5,
        0.17,
        [(759, 849), (807, 846), (817, 831), (834, 826)],
    ),
]
g = 9.81
gp = g * 0.025


def axes(p, x0, x1, y0, scale):
    a = np.array(p)
    return np.maximum(0, 1000 * (a[:, 0] - x0) / (x1 - x0)), (y0 - a[:, 1]) * scale


bed = axes(Z, 277.5, 507.5, 203.5, 1 / 27.9)
width = axes(W, 577.5, 807.5, 342.8, 45 / 195.5)


def obs():
    for q, start, last, zero, four, stage, points in OBS:
        for x, y in points:
            yield dict(
                Q=q,
                pixel_x=x,
                pixel_y=y,
                x=200 + (x - start) * 800 / (last - start),
                z=(zero - y) * 4 / (four - zero),
                eta=stage,
            )


def solve(q, eta, step, law, widthscale, Cd, wall):
    n = round(1080 / step)
    x = np.linspace(1080, 0, n + 1)
    z = np.interp(x, *bed)
    w = widthscale * np.interp(x, *width)
    if law in ("rectangle", "bed"):
        w[:] = w[0]
    if law in ("rectangle", "width"):
        z[:] = z[0]
    H = eta - z
    hc = (q * q / gp / w**2) ** (1 / 3)
    E = 1.5 * hc[0]
    h = hc[0]
    end = 0
    zeta = np.full(len(x), np.nan)
    problem = "upstream"
    worst = 0.0
    for j in range(n + 1):
        c = hc[j]
        if H[j] <= c:
            problem = "blocked"
            break
        if E < 1.5 * c - 1e-8:
            problem = "critical"
            break

        def residual(depth):
            return depth + 0.5 * c**3 / depth**2 - E

        if residual(H[j]) <= 0:
            problem = "dry"
            break
        h = brentq(residual, c, H[j]) if E - 1.5 * c > 1.0e-12 else c
        worst = max(worst, abs(residual(h)))
        zeta[j] = eta - h
        end = j
        # d(h+U²/2g')/ds in the landward direction. Both layers feel
        # the same interfacial stress. Wall stress on the upper layer
        # uses only the vertical walls. The stationary lower bed does no work.
        shear = Cd * (1 / h + 1 / (H[j] - h))
        if wall:
            R = w[j] * h / (w[j] + 2 * h)
            shear += 2 * g * 0.025**2 / R ** (1 / 3) / w[j]
        E += step * shear * (q / (w[j] * h)) ** 2 / gp
    assert worst < 1.0e-7 and np.nanmin(zeta - z) >= -1.0e-6
    return (
        x,
        zeta,
        dict(
            toe=x[end],
            L=1080 - x[end],
            flag=problem,
            closure=worst,
            froude=(q / w[0]) / np.sqrt(gp * H[0] ** 3),
            critical_depth=hc[0],
        ),
    )


def main():
    assert (
        hashlib.sha256(
            (Path(os.environ["SCR"]) / "rjecina.pdf").read_bytes()
        ).hexdigest()
        == sha
    )
    a = pd.DataFrame(obs())
    a.to_csv(HERE / "rijeka-readings.csv", index=False)
    rows = []
    details = []
    for q, d in a.groupby("Q"):
        for law, step, ws, deta, cd, wall in product(
            ("rectangle", "width", "bed", "survey"),
            (10, 2, 0.5),
            (0.9, 1.0, 1.1),
            (0.0, -0.10, 0.10, None),
            (0.0, 0.00025, 0.001, 0.004),
            (False, True),
        ):
            if law != "survey" and (
                ws != 1 or deta != 0 or wall or cd not in (0, 0.001)
            ):
                continue
            if ws != 1 and deta != 0:
                continue
            eta = d.eta.iloc[0] + deta if deta is not None else 0.0
            x, s, meta = solve(q, eta, step, law, ws, cd, wall)
            finite = np.isfinite(s)
            # The steadiest result may miss a field point. No fictitious depth
            # is assigned to a missing wedge. Mouth station within chart tolerance.
            zhat = np.interp(
                np.minimum(1080.0, d.x), x[finite][::-1], s[finite][::-1], left=np.nan
            )
            if law == "rectangle" and cd == 0:
                assert np.ptp(s) < 1.0e-8
            common = dict(
                q=q,
                shape=law,
                dx=step,
                width=ws,
                datum=deta,
                eta=eta,
                cd=cd,
                side=wall,
                **meta,
            )
            for xx, zz, yp in zip(d.x, d.z, zhat):
                details.append(dict(**common, x=xx, z=zz, predicted=yp))
            err = zhat - d.z.to_numpy()
            mae = np.nanmean(abs(err)) if np.isfinite(err).any() else np.nan
            rows.append(
                dict(
                    **common,
                    n=len(d),
                    supported=np.isfinite(err).sum(),
                    mae=mae,
                    excess=np.nanmean(np.maximum(0.0, abs(err) - 0.08))
                    if np.isfinite(err).any()
                    else np.nan,
                )
            )
    frame = pd.DataFrame(rows)
    frame.to_csv(HERE / "rijeka-geometry.csv", index=False)
    pd.DataFrame(details).to_csv(HERE / "rijeka-match.csv", index=False)
    fr = frame[(frame.dx == 0.5) & (frame.width == 1) & (frame.datum == 0)]
    for k in fr[(fr["shape"] == "rectangle")].groupby("q"):
        assert np.all(np.diff(k[1].sort_values("cd").L) <= 0)
    print(
        fr[fr["shape"] == "survey"][
            ["q", "cd", "side", "L", "flag", "n", "supported", "mae", "froude"]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
