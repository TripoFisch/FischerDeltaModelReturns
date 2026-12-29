"""Daily flow interval coverage and ensemble-information checks on complete days."""

import sys

import numpy as np

from gridley_bench import cycle, initial, names
from gridley_history import change
from gridley_issued import groups, product
from gridley_predict import joined
from gridley_sources import CFS, DATES, save


def diversity(x):
    out = {"members": x.shape[1]}
    for hours in (24, 168, 336):
        z = x[1 : hours + 1]
        keep = np.isfinite(z).all(0)
        data = z[:, keep]
        note = {"complete": int(keep.sum())}
        if note["complete"]:
            spread = np.ptp(data, axis=1)
            # Round to one cubic foot per second only as a precision check.
            rounded = np.rint(data / CFS)
            event = change(x[0, keep], data)
            different = np.where(np.any(data != x[0, keep], axis=1))[0]
            note.update(
                unique=len(np.unique(data.T, axis=0)),
                unique_whole_cfs=len(np.unique(rounded.T, axis=0)),
                minimum_unique=int(min(len(np.unique(r)) for r in data)),
                maximum_unique=int(max(len(np.unique(r)) for r in data)),
                identical_hours=int((spread == 0.0).sum()),
                median_range=np.median(spread),
                max_range=np.max(spread),
                first=np.mean(x[0, keep]),
                last=np.mean(data[-1]),
                last_change_h=int(different[-1] + 1) if len(different) else 0,
                hours_with_threshold=int(np.any(event != 0, axis=1).sum()),
            )
        out[hours] = note
    return out


def daily(x):
    return x.reshape((14, 24) + x.shape[1:]).mean(axis=1)


def residuals():
    key = names()[0]
    result = {0: [], 1: [], 2: []}
    for row in initial("2023"):
        actual = daily(row["y"])
        f = daily(row["f"][key])
        diff = abs(actual - f) / max(10.0, row["base"])
        for i, value in enumerate(diff):
            if np.isfinite(value):
                result[0 if i == 0 else 1 if i < 7 else 2].append(float(value))
    assert min(len(v) for v in result.values()) > 0
    return result


def daily_forecasts(group, tag, empirical):
    data = product(group, tag, "ensemble")
    report = {
        k: diversity(product(group, tag, "ensemble", k)) for k in ("GRIC1", "ORDC1")
    }
    if not np.isfinite(data[0]).all():
        return [], report
    row, _ = cycle(group, tag)
    q = row["base"]
    if not np.isfinite(q):
        return [], report
    y = daily(row["y"])
    base = daily(data[1:])
    anchor = daily(np.column_stack([joined(v, q) for v in data.T]))
    offset = abs(data[0].mean() - q)
    rows = []
    for i, (obs, raw, adjusted) in enumerate(zip(y, base, anchor, strict=True)):
        if (
            not np.isfinite(obs)
            or not np.isfinite(raw).all()
            or not np.isfinite(adjusted).all()
        ):
            continue
        residuals = np.array(empirical[0 if i == 0 else 1 if i < 7 else 2]) * max(
            10.0, q
        )
        # Symmetric perturbations supplement the raw range. Zero truncation
        # is applied to flow and retained in the diagnostic of mean shift.
        options = {
            "raw": raw,
            "anchored": adjusted,
            "extra": np.maximum(0.0, np.r_[raw + offset, raw - offset]),
            "dispersion": np.maximum(
                0.0, (raw[:, None] + np.r_[residuals, -residuals]).ravel()
            ),
        }
        scores = {}
        actual = change(q, obs) != 0
        for name, members in options.items():
            lo, hi = np.quantile(members, [0.1, 0.9])
            width = hi - lo
            probability = np.mean(change(q, members) != 0)
            scores[name] = {
                "covered": int(lo <= obs <= hi),
                "width": width,
                "interval_score": width
                + 10.0 * max(0.0, lo - obs)
                + 10.0 * max(0.0, obs - hi),
                "brier": (probability - float(actual)) ** 2,
                "jump_probability": probability,
                "jump": int(actual),
                "absolute_mean_shift": abs(raw.mean() - members.mean()),
                "below": int(obs < lo),
                "above": int(obs > hi),
            }
        rows.append((tag, i + 1, scores))
    return rows, report


def aggregate(rows):
    if not rows:
        return {"days": 0}
    result = {"days": len(rows), "issues": len({tag for tag, day, s in rows})}
    for name in rows[0][2]:
        a = {k: np.mean([x[name][k] for _, _, x in rows]) for k in rows[0][2][name]}
        a.update(hits=sum(x[name]["covered"] for _, _, x in rows))
        result[name] = a
    return result


def bench(group, empirical):
    all_rows = []
    cases = {}
    for tag in DATES[group]:
        rows, info = daily_forecasts(group, tag, empirical)
        cases[tag] = {"products": info, "scores": aggregate(rows)}
        all_rows.extend(rows)
    return {
        "issues": cases,
        "all": aggregate(all_rows),
        "week2": aggregate([x for x in all_rows if x[1] > 7]),
        "leads": {
            day: aggregate([x for x in all_rows if x[1] == day]) for day in range(1, 15)
        },
    }


def main(mode):
    empirical = residuals()
    if mode == "open":
        save(
            "spread-training",
            {"absolute_relative_residuals": empirical, "name": names()[0]},
        )
    for group in groups(mode):
        z = bench(group, empirical)
        save("spread-" + group, z)
        print(group, z["all"]["days"], z["leads"][14]["days"])
        print([r["products"]["GRIC1"][336].get("unique") for r in z["issues"].values()])
        print(
            [
                round(float(z["all"][k]["covered"]), 3)
                for k in ("raw", "anchored", "extra", "dispersion")
                if k in z["all"]
            ]
        )


if __name__ == "__main__":
    main(sys.argv[1])
