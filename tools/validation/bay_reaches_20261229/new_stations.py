"""A later gauge cannot enter an earlier run. Its only role here is verification."""

import sys
import numpy as np
from region_review import SCR, HERE as HERE, BANDS, csv_rows, save, read, PRIOR


def supplement(label, arms):
    c = "nov19"
    with (
        np.load(SCR / "extended-obs.npz") as e,
        np.load(PRIOR / (c + "-observed.npz")) as z,
    ):
        t, sites, base = e["t"], e["sites"].tolist(), z["actual"]
        np.testing.assert_array_equal(t, z["t"])
        tests = {
            "merged": e["merged"],
            "later": np.where(np.isfinite(base), base, e["archive"]),
        }
    h = (t - t[0] + 900) / 3600
    new = np.isfinite(base).sum(0) < 24
    models = {}
    for a in ["prior", *arms]:
        with read(c, a) as z:
            np.testing.assert_array_equal(t, z["t"])
            models[a] = z["y"]
    rows = []
    for key, obs in tests.items():
        for band, (lo, hi) in BANDS.items():
            for j, s in enumerate(sites):
                good = (h > lo) & (h <= hi) & np.isfinite(obs[:, j])
                if good.sum() < 24:
                    continue
                row = dict(
                    agency=key, site=s, band=band, new=int(new[j]), n=int(good.sum())
                )
                for a, m in models.items():
                    row[a] = np.mean((m[good, j] - obs[good, j]) ** 2) ** 0.5
                rows.append(row)
    csv_rows(label + "-extended", rows)
    summary = {}
    for a in arms:
        result = summary[a] = {}
        for key in tests:
            eligible = [r for r in rows if r["agency"] == key]
            by_band = [r for r in eligible if r["new"] and r["band"] == "whole"]
            assert len(by_band) == 17

            def loss(s):
                return float(100 * (s[a] / s["prior"] - 1))

            avg = np.mean([loss(r) for r in by_band])
            worst = max(eligible, key=loss)
            result[key] = dict(
                mean_pct=avg,
                average_error=np.mean([r[a] for r in by_band]),
                reduced=sum(int(r[a] < r["prior"]) for r in by_band),
                losses=sum(int(r[a] > r["prior"]) for r in by_band),
                above_5=sum(loss(r) > 5 for r in eligible),
                worst_pct=loss(worst),
                where=[worst["site"], worst["band"]],
                clear=bool(avg <= 0 and loss(worst) <= 5),
            )
        m = result["merged"]
        print(
            a,
            round(m["mean_pct"], 6),
            m["above_5"],
            m["where"],
            round(m["worst_pct"], 4),
            m["clear"],
        )
    save(label + "-extended.json", summary)


if __name__ == "__main__":
    supplement(sys.argv[1], sys.argv[2:])
