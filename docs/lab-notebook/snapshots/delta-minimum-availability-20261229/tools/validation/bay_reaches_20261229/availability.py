"""Coverage and one-point quality challenges chosen without prediction values."""

import numpy as np
from region_review import CASES, assembly, pr, csv_rows
from sherman import save


def flags(y):
    # A one-sample departure must both exceed six local time-difference
    # scales and reverse immediately. This is a challenge, never a deletion.
    # Use the same level-dependent 3% or 5 µS/cm scale as the prior restart.
    good = np.isfinite(y)
    variation = np.diff(y)
    step = np.abs(variation[np.isfinite(variation)])
    scale = np.median(step) if len(step) else 0.0
    edge = np.maximum(5.0, 0.03 * np.abs(y[1:-1]))
    threshold = np.maximum(6 * scale, edge)
    a, b = variation[:-1], variation[1:]
    spike = np.r_[
        False,
        (a * b < 0)
        & (np.minimum(abs(a), abs(b)) > threshold)
        & (abs(a + b) < threshold / 2),
        False,
    ]
    # Mark long flat runs (six hours or more). Quantization may cause
    # these even at a working gauge in stable fresh water.
    breaks = np.r_[0, np.flatnonzero(variation != 0) + 1, len(y)]
    flat = good & np.repeat(np.diff(breaks) >= 25, np.diff(breaks))
    return spike, flat


def tests():
    u = np.arange(100, dtype=float) + 200
    u[32] += 180
    u[51:82] = 115
    u[85] = np.nan
    u[86] = 800
    s, f = flags(u)
    assert np.flatnonzero(s).tolist() == [32] and f.sum() == 31 and not f[85]


def score(c):
    h, obs, hold, names, m = assembly(c, [])
    rows = []
    for j, n in enumerate(names):
        y = obs[:, j]
        x = m["prior"][:, j]
        valid = np.isfinite(y)
        a, b = flags(y)
        for mode in (
            "original",
            "threequarters",
            "even",
            "tides",
            "reversal",
            "flat",
            "both",
        ):
            keep = valid.copy()
            if mode in ("reversal", "both"):
                keep &= ~a
            if mode in ("flat", "both"):
                keep &= ~b
            ntime = int(keep.sum())
            base = np.isfinite(hold[j])
            eligible = ntime >= 24
            day = np.arange(len(y)) // 96
            unique, counts = np.unique(day[keep], return_counts=True)
            hours = np.arange(len(y)) // 48
            cells = np.unique(hours[keep])
            if mode == "tides":
                eligible &= len(cells) >= 0.9 * len(np.unique(hours))
            if mode == "threequarters":
                eligible &= ntime >= 0.75 * len(y)
            row = dict(
                case=c,
                site=n,
                mode=mode,
                n=ntime,
                expected=len(y),
                spikes=int(a.sum()),
                stagnant=int(b.sum()),
                days=len(unique),
                half_days=len(cells),
                eligible=int(eligible),
                excluded=2 <= j < 10,
            )

            def error(pred):
                if not eligible:
                    return None
                diff = pred - y
                if mode == "even":
                    return np.sqrt(
                        np.mean([np.mean(diff[keep & (day == k)] ** 2) for k in unique])
                    )
                return np.mean(diff[keep] ** 2) ** 0.5

            rows.append(
                dict(**row, model=error(x), hold=error(hold[j]) if base else None)
            )
    return rows


def overall():
    data = [s for c in CASES for s in score(c)]
    csv_rows("quality-cases", data)
    report = {}
    for mode in dict.fromkeys(r["mode"] for r in data):
        rows = [
            r
            for r in data
            if r["mode"] == mode and r["eligible"] and r["hold"] is not None
        ]

        def means(key):
            return {
                site: np.mean([s["model"] - s["hold"] for s in rows if s[key] == site])
                for site in sorted(set(s[key] for s in rows))
            }

        ref = np.array([s["hold"] for s in rows])
        x = np.array([s["model"] for s in rows])
        good = ref > 0
        gains = 100 * (1 - x[good] / ref[good])
        site, period = means("site"), means("case")
        report[mode] = dict(
            n=len(rows),
            wins=int((x < ref).sum()),
            station_wins=int(sum(v < 0 for v in site.values())),
            station_count=len(site),
            station_avg_gap=np.mean(list(site.values())),
            period_avg_gap=np.mean(list(period.values())),
            per_station=site,
            per_period=period,
            mean=x.mean(),
            hold=ref.mean(),
            nonzero=int(good.sum()),
            median_advantage=np.median(gains),
            median_win=np.median(gains[gains > 0]),
            median_loss=-np.median(gains[gains < 0]),
            spike_flags=sum(s["spikes"] for s in rows),
            flat_flags=sum(s["stagnant"] for s in rows),
            readings=sum(s["n"] for s in rows),
        )
        r = report[mode]
        print(
            mode,
            *(
                round(float(r[k]), 3)
                for k in [
                    "n",
                    "wins",
                    "station_wins",
                    "station_count",
                    "mean",
                    "hold",
                    "median_advantage",
                    "spike_flags",
                    "flat_flags",
                    "readings",
                ]
            ),
        )
    save("quality-review.json", report)


if __name__ == "__main__":
    tests()
    overall()
