"""Day-specific empirical intervals, with and without a forward time arrow.

Years in this exercise are identified by the water year of issue. Do not
use an earlier issuance with even one verification time after the cutoff.
"""

from sherman import SCR, HERE
from collections import defaultdict
from datetime import datetime, timezone
import numpy as np, pandas as pd


def load():
    data = defaultdict(list)
    for f in sorted((SCR / "lunar").glob("*.npz")):
        with np.load(f) as z:
            year, site, window, embargo = f.stem.split("-")
            t = z["time"]
            lead = t - int(z["issue"])
            assert np.array_equal(lead, np.arange(1, len(t) + 1) * 900)
            dt = datetime.fromtimestamp(int(z["issue"]), tz=timezone.utc)
            wy = dt.year + int(dt.month >= 10)
            past = z["level"]
            prev = past[np.isfinite(past)]
            if not len(prev):
                continue
            swing = np.ptp(prev)
            center = np.mean(prev)
            rev = min(np.mean(prev < 0), np.mean(prev > 0))
            regime = (
                "reversing"
                if rev > 0.20
                else (
                    "pulse"
                    if abs(prev[-1] - prev[0]) > 0.5 * max(1.0, swing)
                    else "other"
                )
            )
            for name in ["mean", "clock21", "quarter", "astro28"]:
                if name not in z["methods"]:
                    continue
                e = z["obs"] - z["forecast"][:, z["methods"].tolist().index(name)]
                if np.isfinite(e).sum() < 0.80 * 1344:
                    continue
                data[site, name, int(embargo)].append(
                    dict(
                        start=int(z["issue"]),
                        stop=int(z["issue"]) + 14 * 86400,
                        year=wy,
                        window=window,
                        swing=swing,
                        center=center,
                        rev=rev,
                        regime=regime,
                        error=np.pad(
                            e, (0, 1344 - len(e)), constant_values=np.nan
                        ).reshape(14, 96),
                    )
                )
    return data


def assess():
    rows = []
    for (site, name, embargo), slices in load().items():
        for x in slices:
            for kind in ("earlier", "other"):
                ref = [
                    z
                    for z in slices
                    if (
                        z["stop"] <= x["start"] - 3600 * embargo
                        if kind == "earlier"
                        else z["year"] != x["year"]
                    )
                ]
                if len(ref) < 3:
                    continue
                prior = np.array([z["error"] for z in ref])
                for i, day in enumerate(x["error"]):
                    current = day[np.isfinite(day)]
                    series = prior[:, i, :]
                    good = np.isfinite(series).sum(1) >= 72
                    if good.sum() < 3 or len(current) < 72:
                        continue
                    previous = series[good]
                    # Classify low excursions using historical ranges at the same station.
                    low = x["swing"] < np.quantile([z["swing"] for z in ref], 0.25)
                    for style in ("asymmetric", "absolute"):
                        if style == "asymmetric":
                            lo, hi = np.nanquantile(previous, [0.10, 0.90])
                        else:
                            hi = np.nanquantile(abs(previous), 0.80)
                            lo = -hi
                        under = np.maximum(0.0, lo - current)
                        over = np.maximum(0.0, current - hi)
                        rows.append(
                            dict(
                                site=site,
                                water_year=x["year"],
                                window=x["window"],
                                start=x["start"],
                                method=name,
                                delay=embargo,
                                basis=kind,
                                band=style,
                                day=i + 1,
                                flow=x["regime"],
                                small=low,
                                n=len(current),
                                earlier=good.sum(),
                                total=np.isfinite(previous).sum(),
                                lower=lo,
                                upper=hi,
                                width=hi - lo,
                                below=(under > 0).sum(),
                                above=(over > 0).sum(),
                                coverage=np.mean(under + over == 0),
                                score=hi - lo + 10.0 * np.mean(under + over),
                            )
                        )
    a = pd.DataFrame(rows)
    for method, b in a.groupby("method"):
        b.to_csv(
            HERE / f"lunar-intervals-{method}.csv", index=False, float_format="%.8g"
        )
    parts = []
    for key in ["day", "flow", "water_year", "small"]:
        tab = (
            a.groupby(["method", "delay", "basis", "band", key])
            .agg(
                count=("site", "size"),
                n=("n", "sum"),
                covered=("coverage", "mean"),
                width=("width", "mean"),
                score=("score", "mean"),
            )
            .reset_index()
        )
        tab["group"] = key
        parts.append(tab.rename(columns={key: "value"}))
    pd.concat(parts).to_csv(HERE / "lunar-coverage.csv", index=False)


if __name__ == "__main__":
    assess()
