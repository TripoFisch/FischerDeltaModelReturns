"""Duration of measured overbank opportunity before a satellite overpass."""

from datetime import datetime, timedelta
import numpy as np
from inputs import HERE, read, emit, digest
from history import collect, decode, records, ZONES, FOOT, ZERO

BANDS = (0.0, -0.12, 0.12, -0.5, 0.5)


def duration(values, now, days):
    begin = now - timedelta(days=days)
    ts = sorted(t for t in values if begin <= t <= now)
    age = lambda t: (now - t).total_seconds() / 3600.0
    limit = days * 24
    bins = {min(limit - 1, int(age(t))) for t in ts}
    breaks = [begin, *ts, now]
    maxgap = max((b - a).total_seconds() for a, b in zip(breaks, breaks[1:])) / 3600.0
    ok = maxgap <= 3.0 and len(bins) >= 0.95 * limit and begin.year == now.year
    out = dict(
        samples=len(ts),
        hours=len(bins),
        max_gap_hours=maxgap,
        full=ok,
        truncated=begin.year != now.year,
    )
    if not ok:
        return out
    out.update(
        peak_m=max(values[t] for t in ts), hours_since_last=age(ts[-1]), bands={}
    )
    span = np.array([age(t) for t in ts])
    y = np.array([values[t] for t in ts])
    for delta in BANDS:
        above = y > 3.89 + delta
        # Trapezoids on the exceedance indicator approximate duration,
        # without extrapolation beyond the first and last measured instant.
        hours = float(
            np.sum(np.diff(-span) * (above[:-1].astype(float) + above[1:]) * 0.5)
        )
        assert 0 <= hours <= limit and bool(above.any()) == (
            out["peak_m"] > 3.89 + delta
        )
        out["bands"][str(delta)] = dict(
            hours=hours, last_hours=float(span[above][-1]) if above.any() else None
        )
    return out


def checks():
    t = datetime.fromisoformat("2019-04-02T12:00:00-08:00")
    samples = {t - timedelta(hours=k): 4.1 if k > 12 else 3.6 for k in range(25)}
    samples[t + timedelta(minutes=1)] = 7.0
    r = duration(samples, t, 1)
    assert (
        r["full"]
        and r["samples"] == 25
        and r["bands"]["0.0"] == dict(hours=11.5, last_hours=13.0)
    )
    assert r["peak_m"] == 4.1
    assert not duration(
        {
            d: v
            for d, v in samples.items()
            if not 9 < (t - d).total_seconds() / 3600.0 < 13
        },
        t,
        1,
    )["full"]
    x = dict(
        stationId="YBY",
        SENSOR_NUM=1,
        durCode="E",
        sensorType="RIV STG",
        units="FEET",
        obsDate="2019-04-02 12:00",
        value=11.0,
        dataFlag=" ",
    )
    start, stop = t.date(), t.date() + timedelta(days=1)
    assert decode([x, dict(x, dataFlag="fill")], start, stop) == (
        {t: 11.0 * FOOT + ZERO},
        1,
    )
    try:
        decode([x, x], start, stop)
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate accepted")
    return dict(duplicate=True, flag=True, future=True, falling=True, coverage=True)


def run():
    tests = checks()
    data, sources = collect()
    ret = read(HERE / "retention.json")["dates"]
    result = {}
    for d, row in records().items():
        t = datetime.fromisoformat(row["time"]).astimezone(ZONES["standard"])
        assert str(t.date()) == d
        snapshots = {str(days): duration(data, t, days) for days in (7, 14, 28)}
        result[d] = dict(
            stage=row["standard"]["stage"],
            time=t.isoformat(),
            windows=snapshots,
            missed={
                k: ret[d]["reach_" + k]["now"][3] for k in ("green_nir", "green_swir")
            },
        )
    totals = {}
    for era in ("first", "later"):
        rows = [v for d, v in result.items() if (d[:4] < "2020") == (era == "first")]
        assert len(rows) == 13
        totals[era] = {}
        for days in ("7", "14", "28"):
            ok = [v for v in rows if v["windows"][days]["full"]]
            passes = totals[era][days] = dict(supported=len(ok), bands={})
            for dz in BANDS:
                no = [v for v in ok if v["windows"][days]["peak_m"] <= 3.89 + dz]
                k = passes["bands"][str(dz)] = dict(no_crest=len(no))
                for sensor in ("green_nir", "green_swir"):
                    k[sensor] = [
                        sum(v["missed"][sensor] for v in group)
                        for group in (no, ok, rows)
                    ]
    return dict(
        tests=tests,
        sources=sources,
        dates=result,
        totals=totals,
        prior=digest(HERE / "retention.json"),
    )


if __name__ == "__main__":
    payload = run()
    for key, by_days in payload["totals"].items():
        for d, r in by_days.items():
            print(key, d, r["supported"], r["bands"]["0.0"])
    for d, w in payload["dates"].items():
        if w["missed"]["green_nir"] > 200:
            print(
                d,
                w["missed"]["green_nir"],
                round(w["stage"], 2),
                [
                    (k, round(v.get("peak_m", 0.0), 2), v.get("bands", {}).get("0.0"))
                    for k, v in w["windows"].items()
                ],
            )
    emit(payload, "duration")
