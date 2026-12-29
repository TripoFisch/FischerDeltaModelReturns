"""Do not replace a meter when a nearby meter disagrees."""

import sys
from datetime import UTC, datetime

import gauges_rain
import numpy as np

from issued_orders import OPEN
from measure_orders import mean, series
from orders_source import DAY, RAIN, H, save
from state_orders import metrics


def run(k):
    hourly, _, _, _ = series(k)
    rates = hourly["KES23"]
    stream = hourly["KWK20"]
    overlap = sorted(u for u in rates if all(u + i * H in stream for i in range(-6, 7)))
    x = np.array([rates[u] for u in overlap])
    y = np.array([stream[u] for u in overlap])
    errors = {}
    for step in range(-6, 7):
        pred = np.array([stream[u + step * H] for u in overlap])
        errors[step] = metrics(pred - x)
    official = {}
    if k in ("early", "nov"):
        gauges_rain.CACHE = RAIN
        data, flags, _ = gauges_rain.series("check" if k == "early" else "dev")
        j = gauges_rain.PROBES.index("KWK")
        official = {
            d: z[j] for d, z in data.items() if np.isfinite(z[j]) and not flags[d][j]
        }
    rates_d = []
    stream_d = []
    from_national = []
    for t in sorted(rates):
        if t % DAY != 8 * H:
            continue
        a, na = mean(rates, t)
        b, nb = mean(stream, t)
        if min(na, nb) != 24:
            continue
        rates_d.append(a)
        stream_d.append(b)
        d = datetime.fromtimestamp(t, UTC).date()
        if d in official and (d.month in (1, 2, 12) or (d.month == 11 and d.day >= 4)):
            from_national.append((a - official[d], b - official[d]))
    r, s = np.asarray(rates_d), np.asarray(stream_d)
    q = {
        "shift_h": errors,
        "within_five": float(np.mean(abs(x - y) <= 0.05 * y)) if len(y) else None,
        "daily": metrics(s - r),
        "days_within_five": float(np.mean(abs(r - s) <= 0.05 * s)) if len(s) else None,
        "against_usgs": dict(
            zip(("KES23", "KWK20"), map(metrics, zip(*from_national, strict=True)))
        )
        if from_national
        else {},
    }
    print(k, len(y), q["within_five"], q["daily"], q["against_usgs"])
    save("offset-" + k, q)


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        for g in OPEN:
            run(g)
    elif sys.argv[1:] == ["challenge"]:
        from seal_orders import check

        check()
        run("new")
    else:
        raise ValueError("Specify development or challenge")
