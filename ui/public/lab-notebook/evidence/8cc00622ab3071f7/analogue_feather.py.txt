"""Temperature paths from distinct, earlier summers. No launch-year matches."""

from datetime import UTC, datetime
from functools import lru_cache

import numpy as np
from source_hours import stamp

from feather_data import average, panel
from feather_inputs import DAY, H, read
from legacy_feather import DAYS, START, history

ANALOGUE = tuple(
    m + "_" + k
    for m in ("dates", "river", "hydro")
    for k in ("nearest", "five", "translate", "fade")
)
BRANCH = ("common", "separate", "gradient", "split", "half")
LEAD = np.arange(1, 15)


@lru_cache
def summers(civil):
    values = []
    # Calendar comparison against hourly summer means favors the nominal
    # daily label in both overlap years, separately for each measurement.
    checks = read("calendar-overlap")
    for year in ("2021", "2022"):
        for k in ("FRA25", "THA85", "ORO15"):
            best = min(
                ("-1", "0", "1"), key=lambda h: checks["main"][h][k][year]["rmse"]
            )
            assert best == "0"
    for y in range(START, 2023):
        source, events, _ = history(y)
        # Row labelled May 12 aligns to the hourly day ending May 13 at 08 UTC.
        v = source[:DAYS]
        if y >= 2021:
            fow = average(panel(y, civil)[1][:, 1])
        else:
            ticks = stamp(f"{y}-05-12") + H * (np.arange(1, 24 * DAYS + 1) + int(civil))
            fow = average(
                np.array([events.get(t, np.nan) for t in ticks]).reshape(-1, 24)
            )
        values.append(np.column_stack((v, fow)))
    return np.stack(values)


def features(w):
    n = np.isfinite(w).sum(-2)
    ave = np.where(n >= 4, np.nansum(w, axis=-2) / np.maximum(1, n), np.nan)
    return np.stack(
        [
            w[..., -1, 0],
            ave[..., 0],
            w[..., -1, 0] - w[..., 0, 0],
            np.log1p(ave[..., 1]),
            ave[..., 2],
            w[..., -1, 3],
            ave[..., 3],
            w[..., -1, 3] - w[..., 0, 3],
        ],
        axis=-1,
    )


@lru_cache
def bank(civil):
    years = summers(civil)
    days = np.arange(6, DAYS - 14)
    feature = features(years[:, days[:, None] + np.arange(-6, 1)])
    future = years[:, days[:, None] + LEAD]
    return days, feature, future


def closest(day, features_now, civil, method, limit=5):
    days, z, values = bank(civil)
    weights = np.array([1.0, 1.0, 1.0, 0.35, 3.0e8, 1.0, 1.0, 1.0])
    n = {"dates": 0, "river": 3, "hydro": 5, "pair": 8}[method]
    sq = ((z[:, :, :n] - features_now[:n]) / weights[:n]) ** 2
    gap = days - day
    dist = (gap[None, :] / 14) ** 2 + sq.sum(-1)
    # Require a complete historical trajectory of both targets where used.
    required = [0, 3] if method == "pair" else [0]
    admissible = np.isfinite(values[:, :, :, required]).all((2, 3)) & np.isfinite(
        z[:, :, 0]
    )
    dist = np.where(admissible & np.isfinite(dist) & (abs(gap) <= 21), dist, np.inf)
    ix = np.argmin(dist, axis=1)
    best = dist[np.arange(len(dist)), ix]
    years = np.flatnonzero(np.isfinite(best))
    # For exact ties use the latest admissible training year first.
    order = np.lexsort((-years, best[years]))
    chosen = years[order[:limit]]
    if len(chosen) < 5:
        return None
    j = ix[chosen]
    samples = values[chosen, j]
    first = z[chosen, j]
    return (
        samples,
        first,
        {
            "years": (chosen + START).tolist(),
            "days_from_may13": days[j].tolist(),
            "distance": np.sqrt(best[chosen]).tolist(),
        },
    )


def alternatives(x, case, parent):
    now = x["days"][:, -7:]
    states = features(now[:, :, [3, 4, 6, 1]])
    answer = {name: parent.copy() for name in (*ANALOGUE, *BRANCH)}
    notes = {}
    for i, u in enumerate(x["start"]):
        year = datetime.fromtimestamp(int(u), UTC).year
        d = int((u - stamp(f"{year}-05-13")) // DAY)
        recent = now[i, -1, :4]
        log = {}
        for method in ("dates", "river", "hydro", "pair"):
            z = closest(d, states[i], case == "civil", method)
            log[method] = z[-1] if z is not None else None
            if z is None:
                continue
            trajectories, starts, _ = z
            low = trajectories[:, :, 0]
            fitted = low.mean(0)
            shift = recent[3] - starts[:, 0].mean()
            fade = np.exp(-LEAD / 7)
            if method != "pair":
                for key, value in (
                    ("nearest", low[0]),
                    ("five", fitted),
                    ("translate", fitted + shift),
                    ("fade", fitted + fade * shift),
                ):
                    if x["ready"][i, 3]:
                        answer[method + "_" + key][i, :, 3] = value
                continue
            if not x["ready"][i, [1, 3]].all():
                continue
            combined = trajectories[:, :, 3].mean(0)
            branch_change = combined - starts[:, 5].mean()
            riffle_change = fitted - starts[:, 0].mean()
            offset = recent[1] - starts[:, 5].mean()
            for j in range(4):
                if not x["ready"][i, j]:
                    continue
                common = recent[j] + riffle_change
                split = fitted + fade * shift
                if j == 3:
                    separate = split
                    gradient = common
                else:
                    separate = combined + fade * (recent[j] - recent[1] + offset)
                    gradient = recent[j] + branch_change
                    # A paired thermal contrast, with the local initial
                    # offset, applied to the selected low-flow response.
                    split = (
                        parent[i, :, 3]
                        + recent[j]
                        - recent[3]
                        + branch_change
                        - riffle_change
                    )
                for key, value in (
                    ("common", common),
                    ("separate", separate),
                    ("gradient", gradient),
                    ("split", split),
                    ("half", 0.5 * (separate + parent[i, :, j])),
                ):
                    answer[key][i, :, j] = value
        notes[int(u)] = log
    for k, p in answer.items():
        assert np.array_equal(np.isfinite(p), np.isfinite(parent)), k
        answer[k] = p.clip(0.5, 35)
    return answer, notes
