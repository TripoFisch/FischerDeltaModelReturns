"""Compare cross-section velocities with uniform, streamtube and 2-D estimates."""

from rounded import D, here, bed
import numpy as np, pandas as pd, json
from scipy.optimize import brentq
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import RegularGridInterpolator


def lanes(x, y, n=None):
    # Use the measured bed geometry only, no speed observations. Entrances
    # are complete at the downstream sections used for this comparison.
    dx, xx, yy, z, _ = bed(4, 0, False)
    j = np.argmin(abs(xx - x))
    mask = np.isfinite(z[:, j])
    height = 0.13 - z[mask, j]
    grid = yy[mask]
    area = height.sum() * dx
    position = np.interp(y, grid, dx * (np.cumsum(height) - height / 2))
    unif = 0.06 / area
    if n is None:
        return np.full_like(y, unif)
    delta = (0.04 / 0.13) ** 2 - (0.02 / 0.13 * 0.5) ** 2
    # d(U^2)/dx = -2 g n^2 U^2 / H^(4/3) + common pressure term
    scale = np.exp(
        -2 * 9.81 * n * n * max(x, 0.0) / (area / (len(grid) * dx)) ** (4.0 / 3.0)
    )
    strength = delta * scale
    small = brentq(
        lambda b: 0.02 / b + 0.04 / np.sqrt(b * b + strength) - area, 1.0e-6, 10.0
    )
    fast = np.sqrt(small * small + strength)
    assert abs(0.02 / small + 0.04 / fast - area) < 1.0e-9
    return np.where(position < 0.02 / small, small, fast)


def sample(key, station):
    with np.load(D / (key + ".npz")) as f:
        x, y, z, p = [f[k] for k in ["x", "y", "z", "fields"]]
    coords = station[["y", "x"]].to_numpy()
    # Move only the interpolation stencil next to a wall. Flag any raw
    # location outside the closest wet cell for sensitivity reporting.
    c = tuple(
        distance_transform_edt(
            ~np.isfinite(z), return_indices=True, return_distances=False
        )
    )

    def point(u, method):
        return RegularGridInterpolator(
            (y, x), u, method=method, bounds_error=False, fill_value=None
        )(coords)

    valid = point(np.isfinite(z).astype(float), "nearest") > 0
    vals = []
    for col in [4, 5, 6]:
        a = np.full_like(z, np.nan)
        a.flat[p[:, 0].astype(int)] = p[:, col]
        vals.append(point(a[c], "linear"))
    return *vals, valid


def stats(r, pred, number, part, op, info):
    vel = r[["u", "v"]].to_numpy()
    if op == "unity" or op.startswith("law"):
        vel = r[["umean", "vmean"]].to_numpy()
        if op != "unity":
            pred = pred * r["profile" + op[3:]].to_numpy()[:, None]
    if op == "raw":
        vel[:, 0] = r.raw
    ok = np.isfinite(vel).all(1)
    vel = vel[ok]
    pred = pred[ok]
    if len(vel) < 3:
        return None
    d = pred - vel

    def rms(a):
        return float(np.mean(a * a) ** 0.5)

    return dict(
        method=number,
        part=part,
        operator=op,
        n=len(d),
        u=rms(d[:, 0]),
        v=rms(d[:, 1]),
        uv=np.mean((d * d).sum(1)) ** 0.5,
        ubias=d[:, 0].mean(),
        bias=d[:, 1].mean(),
        u_shape=rms(d[:, 0] - d[:, 0].mean()),
        predicted=rms(pred[:, 0]),
        measured=rms(vel[:, 0]),
        transverse_sign=np.mean(np.sign(vel[:, 1]) == np.sign(pred[:, 1])),
        **info,
    )


def run():
    a = pd.read_csv(here / "flume-observation.csv")
    rows = []
    matched = []
    for k in [
        "uniform",
        "separate",
        "friction",
        *[p.stem for p in sorted(here.glob("lig-*-*.json"))],
    ]:
        if k.startswith("lig-"):
            r = json.loads((here / (k + ".json")).read_text())
            if r["status"] or not r["rate"]:
                continue
            u, v, eta, ok = sample(k, a)
            z = a.copy()
            z["ETA"] = eta
            z["trial"] = k
            z["predict"] = u
            z["lateral"] = v
            z["inside"] = ok
            matched.append(
                z[
                    [
                        "trial",
                        "section",
                        "label",
                        "u",
                        "v",
                        "predict",
                        "lateral",
                        "inside",
                        "ETA",
                    ]
                ]
            )
            info = dict(stable=r["stable"], edge_count=int((~ok).sum()))
        else:
            u = np.zeros(len(a))
            v = u.copy()
            for j, b in a.groupby("section"):
                if j < 9:
                    continue
                u[b.index] = lanes(
                    b.x.iloc[0],
                    b.y.to_numpy(),
                    {"uniform": None, "separate": 0.0, "friction": 0.015}[k],
                )
            ok = np.ones(len(a), bool)
            info = dict(stable=True, edge_count=0)
        vel = np.stack([u, v], 1)
        for part, s in [
            ("post", a.section >= 9),
            ("branch", a.section < 3),
            ("merge", a.section.between(3, 8)),
            ("all", a.section > 0),
            ("inside", (a.section > 0) & ok),
        ] + [("S" + str(j), a.section == j) for j in range(1, 12)]:
            if not k.startswith("lig-") and a[s].section.min() < 9:
                continue
            for op in ["band", "raw", "unity", "law7", "law6", "law10"]:
                q = stats(a[s], vel[s], k, part, op, info)
                if q:
                    rows.append(q)
    result = pd.DataFrame(rows)
    result.to_csv(here / "flume-velocity.csv", index=False)
    pd.concat(matched).to_csv(here / "flume-paired.csv", index=False)
    print(
        result.query("part=='post' and operator=='band'")[
            ["method", "n", "u", "v", "uv", "ubias", "u_shape", "edge_count", "stable"]
        ]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    run()
