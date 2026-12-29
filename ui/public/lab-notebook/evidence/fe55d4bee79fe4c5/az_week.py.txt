"""Historical weekly scheduling diagnostic. A negative residual cannot identify pumping."""

from datetime import UTC, datetime

import numpy as np
from source_hours import DAY

from az_records import hourly, records
from az_source import YEARS, check, save


def summary(x):
    x = x[np.isfinite(x)]
    return (
        {
            "n": len(x),
            "positive": (x > 0).sum(),
            "negative": (x < 0).sum(),
            "mean": x.mean(),
            "p10_50_90": np.quantile(x, [0.1, 0.5, 0.9]),
        }
        if x.size
        else {"n": 0}
    )


def forecast(x, launch):
    out = {}
    for lead in (1, 3, 7, 14):
        idx = launch[launch + lead < len(x)]
        off = idx + lead
        repeated = off - 7 * ((lead + 6) // 7)
        assert (repeated <= idx).all()
        y = x[off]
        a = x[idx]
        b = x[repeated]
        steps = np.arange(1, lead + 1)
        # Repeat each of the previous seven daily increments in order.
        prior = idx[:, None] - 6 + (steps - 1) % 7
        assert (prior <= idx[:, None]).all() and prior.min() > 0
        c = a + (x[prior] - x[prior - 1]).sum(axis=1)
        ok = np.isfinite(y + a + b + c)
        table = {}
        for name, v in (("persist", a), ("same_weekday", b), ("repeat_change", c)):
            d = v[ok] - y[ok]
            table[name] = {
                "n": d.size,
                "rmse": np.sqrt(np.mean(d * d)) if d.size else None,
            }
        out[str(lead)] = table
    return out


def weekly(y):
    rows, _ = records(y)
    t, m, f, _ = hourly(y, rows)
    volume = m["TAB15"][:, -1].copy()
    volume[(~(np.isfinite(m["TAB15"]) & ~f["TAB15"]).all(-1))] = np.nan
    diff = np.diff(volume, prepend=np.nan) / DAY
    released = m["TAB272"].mean(-1)
    released[f["TAB272"].any(-1)] = np.nan
    index = np.arange(8, len(t))
    # The 08 UTC daily endpoint is midnight of the following local day.
    weekdays = np.asarray(
        [datetime.fromtimestamp(int(d - DAY), UTC).weekday() for d in t]
    )
    out = {}
    for name, x in (
        ("release", released),
        ("change", diff),
        ("net", diff + released),
        ("storage_m3", volume),
    ):
        out[name] = {
            "all": summary(x[index]),
            "weekday": summary(x[index[weekdays[index] < 5]]),
            "weekend": summary(x[index[weekdays[index] >= 5]]),
            "by_day": [summary(x[index[weekdays[index] == k]]) for k in range(7)],
            "future": forecast(x, index),
        }
    return out


if __name__ == "__main__":
    check("chosen")
    save("weekly", {str(y): weekly(y) for y in YEARS})
