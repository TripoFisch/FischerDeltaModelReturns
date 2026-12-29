"""Check the dated USGS summaries before comparing daily heat and flow."""

import json
from collections import Counter
from datetime import date, timedelta
from functools import lru_cache

import numpy as np

from ah_source import CACHE, PARAMS, check, items, save

YEARS = (1987, 1988, 1989)
LABELS = {
    ("00010", "00001"): "maximum",
    ("00010", "00002"): "minimum",
    ("00010", "00003"): "mean",
    ("00060", "00003"): "q",
}


def data():
    check()
    out = {}
    for k in PARAMS:
        p = CACHE / (k + ".receipt")
        if not p.exists():
            continue
        rows = items(k)
        report = {"source": json.loads(p.read_bytes()), "n": len(rows)}
        for key in (
            "statistic_id",
            "unit_of_measure",
            "approval_status",
            "qualifier",
            "time_series_id",
        ):
            report[key] = dict(Counter(str(r.get(key)) for r in rows))
        out[k] = report
    save("sources", out)


@lru_cache
def daily(year):
    assert year in YEARS
    start = date(year, 1, 1)
    count = (date(year + 1, 1, 1) - start).days
    values = np.empty(
        count, dtype=[("day", "U10"), *((v, "f8") for v in LABELS.values())]
    )
    for v in LABELS.values():
        values[v] = np.nan
    values["day"] = [(start + timedelta(days=i)).isoformat() for i in range(count)]
    seen = set()
    for key in PARAMS:
        for row in items(key):
            day = date.fromisoformat(row["time"][:10])
            if day.year != year:
                continue
            label = LABELS.get((key, row.get("statistic_id")))
            if label is None or row.get("value") in (None, ""):
                continue
            unit = row.get("unit_of_measure")
            assert unit in ({"ft^3/s", "ft3/s"} if label == "q" else {"degC"})
            i = (day - start).days
            assert (i, label) not in seen
            seen.add((i, label))
            v = float(row["value"])
            assert np.isfinite(v)
            if label == "q":
                assert v >= 0
                v *= 0.3048**3
            else:
                assert -1 <= v <= 45
            values[label][i] = v
    return values


def stats(x):
    valid = x[np.isfinite(x)]
    return {
        "n": len(valid),
        "mean": valid.mean() if len(valid) else None,
        "range": np.quantile(valid, [0, 0.25, 0.5, 0.75, 1]) if len(valid) else None,
    }


def thermal(y):
    d = daily(y)
    summer = d[(d["day"] >= f"{y}-05-01") & (d["day"] <= f"{y}-07-31")]
    hi = summer["maximum"]
    lo = summer["minimum"]
    assert not (hi < lo).any()
    mean = summer["mean"]
    early = hi[:61]
    weeks = np.lib.stride_tricks.sliding_window_view(early, 7).mean(-1)
    status = weeks > 20
    lengths = np.where(
        status,
        np.arange(1, len(status) + 1)
        - np.maximum.accumulate(np.where(status, 0, np.arange(1, len(status) + 1))),
        0,
    )
    return {
        "year": y,
        "temperature": stats(mean),
        "day_max": stats(hi),
        "day_min": stats(lo),
        "half_range": stats((hi - lo) / 2),
        "mean_minus_mid": stats(mean - (hi + lo) / 2),
        "maximum_dates": summer["day"][hi == np.nanmax(hi)].tolist()
        if np.isfinite(hi).any()
        else [],
        "flow_m3s": stats(summer["q"]),
        "weekly": stats(weeks),
        "above": status.sum(),
        "longest_endpoints": lengths.max(),
    }


def verify_extrema(y):
    # These published water-year maxima were visible during station selection.
    assert y in (1988, 1989)
    obs = daily(y)
    subset = np.concatenate([daily(y - 1)[-92:], obs[obs["day"] < f"{y}-10-01"]])
    expected = {1988: (25.5, [14], 5.0), 1989: (24.5, [23, 24, 25], 4.5)}[y]
    maximum = stats(subset["maximum"])
    minimum = stats(subset["minimum"])
    high = maximum["range"][-1]
    low = minimum["range"][0]
    dates = [f"{y}-06-{d:02d}" for d in expected[1]]
    actual = subset["day"][subset["maximum"] == high].tolist()
    return {
        "observed_high": high,
        "observed_low": low,
        "observed_dates": actual,
        "reported_high": expected[0],
        "reported_dates": dates,
        "reported_low": expected[2],
        "match": bool(high == expected[0] and low == expected[2] and actual == dates),
        "expected_n": len(subset),
        "maximum_count": maximum["n"],
        "minimum_count": minimum["n"],
    }


if __name__ == "__main__":
    data()
    save("reports", {str(y): verify_extrema(y) for y in (1988, 1989)})
    for y in YEARS:
        save(f"thermal-{y}", thermal(y))
