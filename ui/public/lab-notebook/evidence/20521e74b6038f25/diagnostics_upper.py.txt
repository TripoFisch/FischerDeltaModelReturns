"""Describe verification after the held comparison, without modifying a forecast."""

from datetime import UTC, datetime

import numpy as np

from collect_source import CHALLENGE, HERE, read, save
from dynamic_source import CONTROLS, forecast
from evaluate_source import PRIMARY
from forcing_source import DAY, DISCHARGE, FEATHER, NAMES, SAC, SEASONS, launch
from freeze_source import verify


def date(t):
    return datetime.fromtimestamp(int(t), UTC).date().isoformat()


def components(e, g):
    good = np.isfinite(e) & np.isfinite(g)
    if not good.any():
        return None
    a = e[good]
    b = g[good] - a
    source = np.sum(a * a)
    path = np.sum(b * b)
    cross = 2 * np.sum(a * b)
    total = np.sum(g[good] ** 2)
    np.testing.assert_allclose(total, source + path + cross, rtol=1e-12, atol=1e-10)
    return {
        "n": len(a),
        "source": source,
        "path": path,
        "cross": cross,
        "total": total,
        "same_sign": np.mean((a * b) > 0),
    }


def energy(models, y, ids):
    results = {}
    for name in (*CONTROLS, PRIMARY["temp"]):
        e = models[name] - y
        record = results[name] = {}
        for j in ids[1:]:
            data = record[NAMES[j]] = {}
            for label, a, b in (
                ("all", 0, 14),
                ("week1", 0, 7),
                ("week2", 7, 14),
                ("day14", 13, 14),
            ):
                data[label] = components(e[:, ids[0], a:b], e[:, j, a:b])
    return results


def details(y, j, lo, hi):
    value = NAMES[j]
    path = HERE / f"water-{y}.npz"
    with np.load(path) as z:
        t = z["hours"]
        info = {
            name: z[name]
            for name in (
                value,
                "KWK20" if j in (8, 9) else "THA85",
                "BND20" if j in (8, 9) else "GRL20",
                "SHA15" if j in (8, 9) else "ORO15",
            )
        }
        flags = z[value + "_flags"]
    series = []
    for d in range(int(lo) - DAY, int(hi) + 2 * DAY, DAY):
        idx = np.where((t <= d) & (t > d - DAY))[0]
        if not len(idx):
            continue
        row = {"end": date(d), "available": len(idx)}
        for name, v in info.items():
            obs = v[idx]
            good = np.isfinite(obs)
            row[name] = {
                "count": good.sum(),
                "mean": np.nanmean(obs) if good.sum() >= 18 else None,
            }
            if name == value:
                row["flags"] = {
                    str(tag): np.sum(flags[idx] == tag) for tag in np.unique(flags[idx])
                }
                for key, f in (
                    ("min", np.nanmin),
                    ("max", np.nanmax),
                    ("median", np.nanmedian),
                ):
                    row[key] = f(obs) if good.any() else None
        series.append(row)
    return series


def discharge(y, t, target, models, indices):
    days = t[:, None] + DAY * np.arange(1, 15)
    dates, ix = np.unique(days, return_inverse=True)
    ix = ix.reshape(days.shape)
    methods = (*CONTROLS, PRIMARY["flow"])
    report = {}
    for j in indices:
        v = report[NAMES[j]] = {}
        squares = {}
        for k in methods:
            x = (models[k][:, j] - target[:, j]) ** 2
            ok = np.isfinite(x)
            squares[k] = np.bincount(ix[ok], x[ok], minlength=len(dates))
        primary = squares[PRIMARY["flow"]]
        x = (models[PRIMARY["flow"]][:, j] - target[:, j]) ** 2
        ok = np.isfinite(x)
        if not primary.sum():
            continue
        for n in (1, 7):
            begin = np.argmax(np.convolve(primary, np.ones(n), mode="valid"))
            end = begin + n - 1
            take = (ix >= begin) & (ix <= end) & ok
            peak = np.unravel_index(np.argmax(np.where(take, x, -1)), x.shape)
            v[str(n)] = {
                "first": date(dates[begin]),
                "last": date(dates[end]),
                "days": take.sum(),
                "issue_at_peak": date(t[peak[0]]) + "T08:00Z",
                "lead": int(peak[1]) + 1,
                "observed": target[:, j][peak],
                "forecast": models[PRIMARY["flow"]][:, j][peak],
                "contributions": {
                    k: {"sum": z.sum(), "part": z[begin : end + 1].sum()}
                    for k, z in squares.items()
                },
            }
            if n == 7:
                v["evidence"] = details(y, j, dates[begin], dates[end])
    return report


def main():
    fit = read("source-fits.json")["main"]
    a, b = {}, {}
    for year in CHALLENGE:
        for season in SEASONS:
            x, y, _n = launch(year, season)
            models = forecast(x, fit, "main")
            for label, temp, q in zip(
                ("sac", "feather"), (SAC, FEATHER), DISCHARGE, strict=True
            ):
                key = f"{year}-{season}-{label}"
                a[key] = energy(models, y, temp)
                b[key] = discharge(year, x["time"], y, models, q)
    save("path-budget.json", a)
    save("episode-budget.json", b)


if __name__ == "__main__":
    verify()
    main()
