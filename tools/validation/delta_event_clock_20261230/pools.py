"""Check raw opening, withdrawal and volume histories before any resampling."""

import json
import sys
from pathlib import Path

import numpy as np
from archive import DATES, read


def rounding(a):
    assert a.dtype == np.float32 and np.isfinite(a).all()
    return 0.5 * np.maximum(
        np.nextafter(a, np.inf, dtype=np.float32) - a,
        a - np.nextafter(a, -np.inf, dtype=np.float32),
    ).astype(float)


def run(root, day):
    g, w, c = read(root, day)
    rows = []
    for p, name in enumerate(g.pool_names):
        a = w.pool_volume[c[0] : c[-1] + 1, p]
        links = w.opening_flow[c[0] : c[-1] + 1][:, g.net.open_pool == p]
        direct = w.qext[c[0] : c[-1] + 1][:, (g.qext_at == p) & g.qext_pool]
        v = a.astype(float)
        q = links.astype(float).sum(axis=1)
        u = direct.astype(float).sum(axis=1)
        bound = (
            rounding(a)[1:]
            + rounding(a)[:-1]
            + 300 * (rounding(links)[1:].sum(axis=1) + rounding(direct)[1:].sum(axis=1))
        )
        r = np.diff(v) - 300 * (q[1:] + u[1:])
        j = int(np.argmax(abs(r)))
        t = abs(r) > bound
        z = {
            "name": name,
            "steps": len(r),
            "above": int(t.sum()),
            "worst": float(abs(r[j])),
            "worst_bound": float(bound[j]),
            "max_fraction": float((abs(r) / v[1:]).max()),
            "max_aggregate": float(abs(r.reshape(-1, 3).cumsum(axis=1)).max()),
            "signed": float(r.sum()),
            "mae": float(abs(r).mean()),
            "large": int((abs(r) > 100).sum()),
            "worst_step": int(j + 1),
            "direct": direct.shape[1],
            "rms": float(np.mean(r**2) ** 0.5),
        }
        if direct.size:
            z["lags"] = {}
            for lag in (-1, 0, 1):
                delta = np.diff(v)[1:-1] / 300

                def rmse(qq, uu, delta=delta):
                    return float(np.mean((delta - qq - uu) ** 2) ** 0.5)

                z["lags"][str(lag)] = [
                    rmse(np.roll(q, -lag)[2:-1], u[2:-1]),
                    rmse(q[2:-1], np.roll(u, -lag)[2:-1]),
                ]
            z["omit"] = float(np.mean((np.diff(v) / 300 - q[1:]) ** 2) ** 0.5)
            z["endpoint_average"] = float(
                np.mean((np.diff(v) / 300 - (q[1:] + q[:-1] + u[1:] + u[:-1]) / 2) ** 2)
                ** 0.5
            )
            z["at_max"] = {
                "delta": float((v[j + 1] - v[j]) / 300),
                "opening": q[j + 1].item(),
                "direct": u[j + 1].item(),
                "residual": float(r[j] / 300),
            }
            z["adjacent"] = [
                {
                    "step": s + 1,
                    "q": float(q[s + 1]),
                    "external": float(u[s + 1]),
                    "residual": float(r[s] / 300),
                }
                for s in range(max(j - 3, 0), min(j + 4, len(r)))
            ]
        rows.append(z)
    return rows


if __name__ == "__main__":
    out = {day: run(Path(sys.argv[1]), day) for day in DATES}
    Path(sys.argv[2]).write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for d, rows in out.items():
        r = rows[0]
        print(
            d,
            "first",
            {
                k: r[k]
                for k in (
                    "above",
                    "large",
                    "worst",
                    "worst_bound",
                    "signed",
                    "rms",
                    "lags",
                    "omit",
                    "endpoint_average",
                    "at_max",
                )
            },
        )
        print(
            "others", [(a["name"], a["above"], round(a["worst"], 2)) for a in rows[1:]]
        )
        if d == "10-18":
            print(r["adjacent"])
