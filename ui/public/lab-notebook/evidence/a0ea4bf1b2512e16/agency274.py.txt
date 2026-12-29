"""Sample the current Reclamation coordinates on the archived 274 profile."""

import json, numpy as np
from shapely.geometry import Point
from dutch_storage import geometry
from dutch_map import XY
from dsj_receipt import report, CASES, HERE, SCR, csv_rows, save, assembly, read, BANDS


def main():
    lines = geometry()[0]
    line = lines[274][1]
    pt = Point(*XY.transform(-121.667, 38.01361))
    pts = json.loads((HERE / "dutch-paths.json").read_text())["sites"]
    loc = {k: v["fraction"] for k, v in pts.items()}
    loc.update(upstream=0.0, junction223=1.0)
    f = line.project(pt, normalized=True)
    x = sorted(loc.values())
    h = np.searchsorted(x, f)
    l, r = x[h - 1 : h + 1]
    assert l <= f <= r and h > 0
    frac = (f - l) / (r - l)
    anchors = [list(loc)[list(loc.values()).index(v)] for v in [l, r]]
    src = json.loads((HERE / "discharge-archive-2026.json").read_text())["11313433"]
    db, _ = read(src["sources"])
    rows = []
    for c in CASES:
        t, y, _, names, pred = assembly(c, ["narrowcut", "typicalcut"])
        j = [i for i, a in enumerate(names) if a.startswith("Dutch Slough")][0]
        p = np.load(SCR / (c + "-dutch-prof.npz"))
        a = np.load(SCR / (c + "-dutch-stage.npz"))
        tt = p["t"]
        obs = np.array([db.get(v, [np.nan])[0] for v in tt])
        np.testing.assert_array_equal(tt, a["clock"][2::3])
        np.testing.assert_array_equal(p["ec"][:, 0], pred["prior"][:, j])
        assert list(loc) == p["names"].tolist()
        i, k = [list(loc).index(v) for v in anchors]
        for key, values, target in [
            ("flow", p["q"], obs),
            ("ec", p["ec"], y[:, j]),
            ("native", a["q"][2::3, :5], obs),
        ]:
            approx = values[:, i] * (1 - frac) + values[:, k] * frac
            end = values[:, 3] * (1 - f) + values[:, 4] * f
            for title, z in [
                ("local", approx),
                ("endpoints", end),
                ("model", values[:, 0]),
                ("DWR", values[:, 1]),
                ("USGS", values[:, 2]),
            ]:
                for band, (lo, hi) in BANDS.items():
                    m = (t > lo) & (t <= hi)
                    s = report(target[m], z[m], t[m])
                    if s:
                        rows.append(
                            dict(case=c, kind=key, method=title, band=band, **s)
                        )
    csv_rows("dsj-agency", rows)
    save(
        "dsj-agency.json",
        dict(
            lon=-121.667,
            lat=38.01361,
            fraction=f,
            offset=pt.distance(line),
            along=(f - loc["model"]) * line.length,
            site=loc,
            anchors=anchors,
            weight=frac,
        ),
    )
    print(f, pt.distance(line), (f - loc["model"]) * line.length, anchors)
    import pandas as pd

    print(
        pd.DataFrame(rows)
        .query('band=="whole"')
        .groupby(["kind", "method"])[["bias", "rmse"]]
        .mean()
        .round(2)
    )


if __name__ == "__main__":
    main()
