"""Linear wind setup diagnostic on the unmodified C102 curves."""

import json
from unittest.mock import patch

import numpy as np
from stage import interpolate
from support import DATA, ROOT, experiment, save, stamp, stats


def paths():
    channels = json.loads((ROOT / "regions/ny-harbor/tidal.json").read_bytes())[
        "channels"
    ]
    for side in ("east", "west"):
        c = next(x for x in channels if x["id"] == "raritan-bay-" + side)
        area, width = [], []
        for s in c["sections"]:
            z = np.array(s["z"])
            zv = np.r_[z[z < 0], 0.0]
            w = np.interp(zv, z, s["w"])
            area.append(np.trapezoid(w, zv))
            width.append(w[-1])
        h = sum(area) / sum(width)
        a, b = c["coords"][0], c["coords"][-1]
        dx, dy = (np.array(b) - a) * 111195 * np.array([np.cos(np.radians(a[1])), 1.0])
        yield dict(dx=dx, dy=dy, depth=h, travel=c["length_m"] / np.sqrt(9.81 * h))


def setup(legs, times, period, *, gauge=None):
    # Kings Point is continuous across Sandy, unlike Sandy Hook. Wind is from
    # clockwise-from-north. Use a constant bulk coefficient, no fit to heights.
    date = "20240107" if period == "january" else "20121026"
    path = DATA / "more" / f"wind8516945_{date}.json"
    if gauge:
        event = "jan" if period == "january" else "sandy"
        path = DATA / "second" / f"{event}_wind_{gauge}.json"
    raw = json.loads(path.read_bytes())
    t, s, theta = np.array(
        [
            (stamp(x["t"]), float(x["s"]), np.deg2rad(float(x["d"])))
            for x in raw["data"]
            if x["s"] and x["d"]
        ]
    ).T
    grid = t[t <= times[-1]]
    dz = np.zeros(len(grid))
    for leg in legs:
        forcing = (
            -1.225
            * 0.0015
            * s[: len(grid)] ** 2
            * (
                leg["dx"] * np.sin(theta[: len(grid)])
                + leg["dy"] * np.cos(theta[: len(grid)])
            )
            / (1025 * 9.81 * leg["depth"])
        )
        r = 0.0
        for i in range(1, len(grid)):
            r += (1 - np.exp(-(grid[i] - grid[i - 1]) / leg["travel"])) * (
                forcing[i] - r
            )
            dz[i] += r
    return interpolate(list(zip(grid, dz)), times, max_gap=1800)


def main(*, output="setup", gauges=()):
    base = experiment(105).c102_mod
    base.c96.CACHE_DIR = DATA / "cache/c96"
    legs = list(paths())
    out = {"geometry": legs}

    def sample(arm, site, t, y, z):
        code = site.split("_")[1]
        window = (
            "2024-01-07_2024-01-17" if arm == "january" else "2012-10-26_2012-11-02"
        )
        records = json.loads(
            (base.c96.CACHE_DIR / f"usgs_stormtide_{code}_{window}.json").read_bytes()
        )
        y = interpolate(records, t, 720)
        peak = t[int(z.argmax())]
        covered = np.isfinite(y[np.abs(t - peak) <= 3600]).all()

        def score(v):
            ix = np.isfinite(y + v)
            crest_window = np.abs(t - peak) <= 3600
            if not covered or not ix[crest_window].all():
                return dict(
                    stats(y, v), crest=None, observed_peak=None, lag_minutes=[None] * 3
                )
            shape = base.crest_curve_shape_metrics(t[ix], v[ix])
            obs = base.crest_curve_shape_metrics(t[ix], y[ix])

            def timing(k):
                return (shape[k] - obs[k]) / 60.0 if shape[k] and obs[k] else None

            return dict(
                stats(y, v),
                crest=shape["crest_m"],
                observed_peak=obs["crest_m"],
                lag_minutes=[
                    timing(k + "_ts")
                    for k in ("rising_minus20cm", "crest", "falling_minus20cm")
                ],
            )

        rise = setup(legs[:1] if "keansburg" in site else legs, t, arm)
        extras = {}
        if gauges:
            extras = {
                sid: setup(legs[:1] if "keansburg" in site else legs, t, arm, gauge=sid)
                for sid in gauges
                if arm != "january" or sid != "8519483"  # No archived wind there for this event.
            }
            y = np.where(np.isfinite(rise + sum(extras.values())), y, np.nan)
        out.setdefault(arm, {})[site] = dict(
            base=score(z),
            wind=score(z + rise),
            peak_covered=bool(covered),
            unpaired=int(np.isnan(y).sum()),
        )
        for gauge, extra in extras.items():
            out[arm][site][gauge] = score(z + extra)
        print(arm, site, covered, score(z)["n"], flush=True)

    # The archive has no January South Amboy observations. Don't retry online
    # or substitute an interpolated crest. C102's three USGS queries are empty.
    with patch.object(base, "_ogc_query", return_value=[]):
        base.run_c102b_sandy_raritan_and_shoulder_timing(sample=sample)
        base.run_c102c_jan2024_extratropical_storm(sample=sample)
    save(output, out)


if __name__ == "__main__":
    main()
