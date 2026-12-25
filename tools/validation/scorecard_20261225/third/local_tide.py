"""Gauge forecast. Fit only past errors in the daily and twice daily tide bands."""

import numpy as np
from fetch import DATES
from puget import SITES, compare, interpolate, iso, last, series
from support import save, stamp


def offsets(history, cutoff, valid):
    # The free surface anomaly is shared between Port Townsend and the local
    # gauge. The tide-table residual also includes location-specific harmonics.
    def harmonic(t):
        phase = np.outer((t - cutoff) / 3600, 2 * np.pi / np.array([24, 12.4206]))
        return np.column_stack([np.ones(len(t)), np.cos(phase), np.sin(phase)])

    common = []
    for t, e in history:
        ok = (t <= cutoff) & (t > cutoff - 72 * 3600) & np.isfinite(e)
        x, y = t[ok], e[ok]
        if len(x) < 540 or cutoff - x[-1] > 720:
            return np.full(len(valid), np.nan)
        H = harmonic(x)
        coef = np.linalg.lstsq(H, y, rcond=None)[0]
        recent = x > cutoff - 3600
        if recent.sum() < 5:
            return np.full(len(valid), np.nan)
        common.append(np.mean((y - H @ coef)[recent]))
    # The final harmonic fit belongs to the target station.
    return harmonic(valid) @ coef + np.mean(common)


def evaluate(a, start, days=14):
    targets = stamp(start) + 3600 * np.arange(days * 24)
    result = []
    obs = {s: series(a, s, "water_level") for s in SITES}
    tides = {s: series(a, s, "predictions") for s in SITES}

    def errors(site):
        t, v = np.asarray(obs[site]).T
        return t, v - interpolate(tides[site], t, max_gap=0)

    for s in SITES[1:]:
        y = interpolate(obs[s], targets, max_gap=0)
        tide = interpolate(tides[s], targets, max_gap=0)
        history = [errors(i) for i in (SITES[0], s)]
        for delay in [30, 60, 90]:
            issued = targets[0] - 3 * 3600 + 3600 * np.arange(len(targets) + 2)
            pred = np.array(
                [
                    offsets(history, t - delay * 60, t + 3600 * np.arange(1, 4))
                    for t in issued
                ]
            )
            for lead in [1, 2, 3]:
                _, hold = last(obs[s], targets - lead * 3600 - delay * 60)
                delta = pred[3 - lead : 3 - lead + len(y), lead - 1]
                row = compare(y, tide, delta, hold)
                result.append(
                    dict(date=start, lead=lead, delay=delay, station=s, **row)
                )
    return result


def run(name, windows, days=14):
    rows = [r for a, start in windows for r in evaluate(a, start, days)]
    tests = [r for r in rows if r["delay"] <= 60]
    print(
        len(tests), sum(r["passes"] for r in tests), min(r["coverage"] for r in tests)
    )
    print(
        [
            (
                r["station"],
                r["date"],
                r["lead"],
                r["delay"],
                round(r["coverage"], 2),
                *[
                    round(100 * r[x][k], 1)
                    for k in ("rmse", "centered")
                    for x in ("table", "corrected")
                ],
            )
            for r in tests
            if not r["passes"]
        ][:12]
    )
    save(
        name,
        {
            "total": len(tests),
            "passed": sum(r["passes"] for r in tests),
            "scores": rows,
        },
    )


if __name__ == "__main__":
    # Short development runs omit the first three days of each original window.
    from datetime import date, timedelta

    run(
        "local_development",
        [
            (a, (date.fromisoformat(iso(a)) + timedelta(days=4)).isoformat())
            for a in DATES
        ],
        days=11,
    )
