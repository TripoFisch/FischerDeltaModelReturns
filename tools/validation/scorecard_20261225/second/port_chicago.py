"""C100C on matching clocks. Keep the historical NOAA score out of the computation."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benicia import WINDOWS, inputs
from stage import interpolate
from strait import profiles
from support import DATA, save, stamp, stats


def boundary(raw):
    # Preserve all measured water levels. In long gaps only, reconstruct
    # astronomical tide plus linearly interpolated non-tidal residual.
    pred = json.loads((DATA / "second/golden_gate_predictions.json").read_bytes())[
        "predictions"
    ]
    t, v = np.array([(stamp(row["t"]), float(row["v"])) for row in pred]).T
    a, b = np.array(raw).T
    tide = np.interp(a, t, v)
    ok = (t >= a[0]) & (t <= a[-1])
    return list(zip(t[ok], v[ok] + np.interp(t[ok], a, b - tide)))


def forcing(b, period, linear=False):
    a, m, e = WINDOWS[period]
    t = np.arange(stamp(a), stamp(e), 900)

    def wl(s):
        raw = b.c28.fetch_noaa_wl(s, a, e)
        if period == "flood" and s == "9414290":
            if linear:
                return b.interp_ts(t, raw)
            raw = boundary(raw)
        return interpolate(raw, t)

    def flow(sid):
        pts = b.fetch_usgs_unfiltered_00060(sid, a, e)
        if not pts:
            raise ValueError(sid)
        return b.interp_ts(t, pts) * b.CFS_TO_M3S

    inflow = np.clip(flow("11447650"), 90, 7500) + np.maximum(0, flow("11453000"))
    z = wl("9414290")
    if not np.all(np.isfinite(z)):
        raise ValueError("sea forcing gap")
    return {
        "tg": t,
        "spin": int(np.searchsorted(t, stamp(m))),
        "dt": 900.0,
        "z_gg": z,
        "q_sac": inflow,
        "q_sjr": np.clip(flow("11303500"), 15, 2500),
        "obs": {"port_chicago_wl": wl("9415144")},
        "z_pch_mod": np.zeros(len(t)),
    }


def solve(b, h, geo, mode, n):
    constructor = b.fdmr_py.SaintVenant

    def grid(nodes, chs, *args):
        if mode != "control":
            for i, start in [(3, 18), (4, 23)]:
                if i == 4 and mode == "strait":
                    continue
                a, j, length, mann, _ = chs[i]
                locations = [start + k for k in [0, 1, 2, 4, 5]]
                chs[i] = (
                    a,
                    j,
                    length,
                    n or mann,
                    [tuple(geo[k]["section"][:3]) for k in locations],
                )
        return constructor(nodes, chs, *args)

    def score(t, y, m):
        ok = np.isfinite(y + m)
        t, y, m = t[ok], y[ok], m[ok]

        def harmonic(x):
            a = (t - t[0]) * 2 * np.pi / (12.4206 * 3600)
            _, s, c = np.linalg.lstsq(
                np.stack([np.ones(len(a)), np.sin(a), np.cos(a)], axis=1), x, rcond=None
            )[0]
            return c + 1j * s

        r = harmonic(m) / harmonic(y)
        return dict(
            stats(y, m),
            m2_ratio=abs(r),
            lag_min=np.angle(r) * 12.4206 * 60 / (2 * np.pi),
        )

    with (
        patch.object(b.fdmr_py, "SaintVenant", grid),
        patch.object(b, "score_series", score),
        patch.object(b, "fetch_noaa_sfbofs", lambda *_: []),
    ):
        result = b.run_c100c_port_chicago_suisun_stage(h)
    return {k: v for k, v in result.items() if k.startswith("preissmann")}


if __name__ == "__main__":
    sections = profiles()
    b = inputs()
    out = {}
    for period in ("autumn", "flood", "flood_linear"):
        h = forcing(b, period.split("_")[0], linear=period.endswith("linear"))
        out[period] = {}
        for mode in ("control", "strait", "both"):
            for n in [None] if mode == "control" else [None, 0.018, 0.022, 0.026]:
                if period.endswith("linear") and n:
                    continue
                r = solve(b, h, sections, mode, n)
                out[period][f"{mode}_{n}"] = r
                print(
                    period,
                    mode,
                    n,
                    [
                        (round(v["centered"] * 100, 2), round(v["lag_min"]))
                        for v in r.values()
                    ],
                )
    save("port_chicago", out)
