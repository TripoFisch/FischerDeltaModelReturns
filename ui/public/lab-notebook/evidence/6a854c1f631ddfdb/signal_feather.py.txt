"""Distinguish thermal level, timing and sustained exposure at launch."""

import sys

import numpy as np

from assess_feather import SPLIT, years
from feather_data import launch
from feather_inputs import DAY, read, save
from flow_feather import avg
from merge_feather import merged
from skill_feather import daily, exposures, point


def signal(x, q, h):
    days = np.arange(1, 15)
    air = x["met"].mean(-1)
    near = air[:, 1:] - air[:, :1]
    current = x["days"][:, -1, 3, None]
    trend = (current - x["days"][:, -4, 3, None]) / 3
    warmer = np.where((trend > 0) & (near > 0), trend, 0.0)
    change = warmer * np.cumsum(np.exp(-days / 3))
    pulse = np.where(abs(near) < 2.0, current, q)
    recent = x["hours"][:, -3:, 3]
    lows = recent[:, :, :8].min(-1)
    cold = avg(lows, axis=1)[:, None]
    # Estimate the slowly changing lower boundary using prior nights only.
    # The projected thermal excursion then supplies the daily mean departure.
    floor = q - h[:, :, :8].min(-1)
    change_floor = cold + floor
    valid = np.isfinite(lows).sum(1) >= 2
    anchored = np.where(valid[:, None], change_floor, q)
    estimates = {"base": q, "stable": pulse, "warm": q + change, "night": anchored}
    return {
        key: np.where(np.isfinite(q), v.clip(0.5, 35), np.nan)
        for key, v in estimates.items()
    }


def tally(x, z, candidates, cycle, c):
    measured = z["daily"][:, :, 3]
    wave = z["observed"][:, :, 3]
    continued = x["days"][:, -1, 3, None] > c
    out = {}
    for name, value in candidates.items():
        out[name] = {
            "all": daily(value, measured, c),
            "new": daily(value, np.where(continued, np.nan, measured), c),
            "ongoing": daily(value, np.where(continued, measured, np.nan), c),
            "clean": daily(value, measured, c, z["clean"][:, :, 3], 0.3),
            "duration": exposures(cycle + value[..., None], wave, c),
        }
    return out


def diagnostic(x, q, h, truth, c):
    ok = np.isfinite(h).all(-1) & np.isfinite(truth).all(-1)
    mean = truth.mean(-1)
    level = truth - mean[..., None]
    prediction = h - q[..., None]
    distance = ((truth - h)[ok] ** 2).sum()
    first = ((mean - q)[ok] ** 2).sum() * 24
    second = ((level - prediction)[ok] ** 2).sum()
    assert np.isclose(first + second, distance)
    area = mean > c
    marks = (truth > c).sum(-1) >= 6
    forecasts = (h > c).sum(-1) >= 6
    missed = ok & marks & ~forecasts
    degree = truth > c + 0.3
    clear = missed & (degree.sum(-1) >= 6)
    stamps = x["start"][:, None] + DAY * np.arange(1, 15)
    issue = x["days"][:, -1, :4] > c
    meter = issue[:, None, :]
    return {
        "n": int(ok.sum()),
        "mean_share": float(first / distance) if distance > 0 else None,
        "warm_daily": int((area & ok).sum()),
        "warm_hours_days": int((marks & ok).sum()),
        "missing": int(missed.sum()),
        "unambiguous": int(clear.sum()),
        "new_missing": int((missed & ~meter).sum()),
        "continuing_missing": int((missed & meter).sum()),
        "distinct_missed": sum(
            len(np.unique(stamps[missed[:, :, j]])) for j in range(4)
        ),
        "actual": exposures(h, truth, c),
        "later_mean": exposures(mean[..., None] + prediction, truth, c),
        "later_profile": exposures(q[..., None] + level, truth, c),
    }


def main(y):
    overall = {}
    tests = {}
    for mode in ("main", "civil", "embargo", "warm", "cold"):
        x, z = launch(y, mode)
        q, h = merged(x, mode)
        candidates = signal(x, q[:, :, 3], h[:, :, 3])
        wave = h[:, :, 3] - q[:, :, 3, None]
        p = {name: point(v, z["daily"][:, :, 3]) for name, v in candidates.items()}
        report = {
            "river_error": p,
            "warm": tally(x, z, candidates, wave, 17.5),
            "higher": tally(x, z, candidates, wave, 20.5),
        }
        if mode == "main":
            if y == 2023:
                option = min(
                    ("night", "stable", "warm"), key=lambda n: p[n]["all"]["rmse"]
                )
                save("signal-choice", {"method": option})
            chosen = read("signal-choice")["method"]
            for k, ix in {"entire": np.arange(len(q)), **SPLIT}.items():
                detail = {}
                u = {name: v[ix] for name, v in x.items()}
                for c in (17.5, 20.5):
                    detail[str(c)] = diagnostic(u, q[ix], h[ix], z["observed"][ix], c)
                overall[k] = detail
            print(
                y,
                {k: round(v["all"]["rmse"], 4) for k, v in p.items()},
                chosen,
                report["warm"][chosen]["all"],
            )
            for c, r in overall["entire"].items():
                print(
                    c,
                    r["mean_share"],
                    r["missing"],
                    r["unambiguous"],
                    r["new_missing"],
                    [
                        r[k]["six"]["miss"]
                        for k in ("actual", "later_mean", "later_profile")
                    ],
                )
        tests[mode] = report
    save("causes-" + str(y), overall)
    save("signal-" + str(y), tests)


if __name__ == "__main__":
    for y in years(sys.argv[1]):
        main(y)
