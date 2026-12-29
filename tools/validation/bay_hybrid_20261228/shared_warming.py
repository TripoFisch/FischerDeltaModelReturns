"""Describe common temperature misses without attributing the weather."""

from datetime import datetime, UTC

import json
import numpy as np
from temperature_ranges import issues, sun, metrics, put, HERE
from fdmr_plugins.river_routing.temperature_range import intervals


def day(t):
    return datetime.fromtimestamp(float(t), UTC).date().isoformat()


def episode(data, sites):
    i, j, d, y, p, a, b = data
    warm = y > b
    cold = y < a

    def stats(ok):
        return dict(
            n=int(ok.sum()),
            warm=int(warm[ok].sum()),
            cold=int(cold[ok].sum()),
            mean_observed=float(y[ok].mean()),
            mean_model=float(p[ok].mean()),
            mean_shift=float((y - p)[ok].mean()),
        )

    parts = {
        label: stats(mask)
        for label, mask in (
            ("first", d < 2),
            ("three-to-five", (2 <= d) & (d < 5)),
            ("later", d >= 5),
        )
    }
    support = {
        site: stats(j == idx) for idx, site in enumerate(sites) if np.any(j == idx)
    }
    same = []
    available = set()
    for start, lag in sorted(set(zip(i, d, strict=True))):
        use = (i == start) & (d == lag)
        if use.sum() < 4:
            continue
        date = day(sun.ISSUES[start] + (lag + 1) * 86400)
        available.add(date)
        if warm[use].all() or cold[use].all():
            gap = np.maximum(a - y, y - b)[use]
            same.append(
                dict(
                    issue=day(sun.ISSUES[start]),
                    end=date,
                    lead=int(lag + 1),
                    minimum_gap=float(gap.min()),
                    **stats(use),
                )
            )
    dates = {s["end"] for s in same}
    return dict(
        sites=support,
        by_lead=parts,
        all=stats(i >= 0),
        eligible_dates=len(available),
        days=len(dates),
        hot_days=len({s["end"] for s in same if s["warm"]}),
        cold_days=len({s["end"] for s in same if s["cold"]}),
        common=same,
        strongest=max(same, key=lambda s: s["minimum_gap"]) if same else None,
    )


def evaluation(i, j, d, y, a, b):
    def pick(use):
        return metrics(y[use], a[use], b[use])

    report = {k: pick(use) for k, use in (("all", i >= 0), ("week2", d >= 7))}
    for name, values in (("leads", d + 1), ("blocks", i // 14), ("sites", j)):
        report[name] = {
            str(u): pick(values == u)
            for u in np.unique(values)
            if (values == u).sum() >= 100
        }
    return report


def sensitivity(t, truth, model, sites, worst):
    error = truth - model
    shape = truth.shape + (2,)
    default = np.full(shape, np.nan)
    recent = np.full(shape, np.nan)
    flank = np.full(shape, np.nan)
    no_signal = np.zeros(shape[:-1], bool)
    for m, stamp in enumerate(t):
        for lag in range(14):
            ans = intervals(
                int(stamp),
                lag + 1,
                model[m, :, lag],
                t,
                model[:, :, lag],
                truth[:, :, lag],
                replay=True,
            )
            default[m, :, lag] = ans
            if not np.isfinite(ans).any():
                continue
            stop = m - lag - 1
            assert m >= lag + 21
            pool = error[stop - 7 : stop, :, lag]
            radius = np.nanquantile(abs(pool), 0.8) if np.isfinite(pool).any() else 0.0
            center = model[m, :, lag]
            recent[m, :, lag, 0] = np.minimum(ans[:, 0], center - radius)
            recent[m, :, lag, 1] = np.maximum(ans[:, 1], center + radius)
            flank[m, :, lag] = ans
            if lag < 2:
                for k in range(6):
                    # The latest training day ends a day before this issue.
                    peers = np.delete(error[m - 2, :, 0], k)
                    peers = peers[np.isfinite(peers)]
                    if len(peers) >= 4:
                        shift = np.median(peers) * (1.0 - lag / 2)
                        flank[m, k, lag, int(shift > 0)] += shift
                    else:
                        no_signal[m, k, lag] = True
    mask = np.isfinite(truth) & np.isfinite(default[..., 0])
    i, j, d = np.where(mask)
    y = truth[mask]
    details = [i, j, d, y, model[mask], *default[mask].T]
    data = dict(
        history=episode(details, sites),
        missing=int(no_signal[mask].sum()),
        issue_days=int(len(t)),
    )
    if worst:
        data["problem"] = episode([v[i // 14 == 6] for v in details], sites)
        print(data["problem"]["by_lead"], data["problem"]["days"])
    for key, x in (("base", default), ("short", recent), ("direction", flank)):
        r = data[key] = evaluation(i, j, d, y, *x[mask].T)
        r["floor"] = min(
            v["coverage"]
            for group in ("blocks", "leads", "sites")
            for v in r[group].values()
        )
    return data


def main():
    saved = json.loads((HERE / "ranges-verified.json").read_text())
    out = {}
    for year in (2023, 2024, 2026):
        names, groups, p, y = issues(year)
        for label, sites in groups.items():
            key = f"{year}-{label}"
            ix = [names.index(s) for s in sites]
            x = out[key] = sensitivity(
                sun.ISSUES,
                y[:, ix],
                p[:, ix][:, :, :, 1],
                sites,
                key == "2024-interior",
            )
            assert x["base"]["all"]["coverage"] == saved[key]["all"]["coverage"]
            print(key, x["history"]["days"], x["missing"])
    for key in ("short", "direction"):
        print(
            key,
            sum(
                x[key][b]["score"] <= x["base"][b]["score"]
                for x in out.values()
                for b in ("all", "week2")
            ),
            min(x[key]["floor"] for x in out.values()),
        )
    put("shared-warming.json", out)


if __name__ == "__main__":
    main()
