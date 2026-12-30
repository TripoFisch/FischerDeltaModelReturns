"""Measured component activity and lagged farm-drainage comparisons outside New Hope."""

from datetime import timedelta
from itertools import pairwise
import numpy as np

from outlet_sources import ARCHIVE, METERS, emit, sha, read, DAY
from meter_precision import data, rate, boundaries
from meters import regular, Window
from rain import AREA, gauge

CODE = "USC00040232"
METHODS = ("last", "mean", "east_trend", "east_restore", "relax")


def weather():
    path = ARCHIVE.parent / "islandpump" / (CODE + ".csv")
    assert sha(path) == read(METERS / "rain-sources.json")["stations"][CODE]["sha256"]
    obs, status = gauge(path)
    return obs, status, sha(path)


def rain_rate(obs, w, offset):
    # Same dial dates as the previous study, with a one-day shift either way.
    rain = [obs.get(w.start + timedelta(days=k + offset)) for k in range(w.days)]
    if None in rain:
        return None
    return sum(rain) * 0.001 * AREA / (DAY * w.days)


def explained(groups, obs):
    rows = []
    for part in groups:
        for a, b in pairwise(part):
            scenario = [
                (rain_rate(obs, a, i), rain_rate(obs, b, i)) for i in (-1, 0, 1)
            ]
            if any(None in pair for pair in scenario):
                continue
            basis = boundaries(a, b)
            span = [y - x for x, y in scenario] + [0.0]
            limits = dict(
                same=(min(span), max(span)),
                separate=(-max(x for x, y in scenario), max(y for x, y in scenario)),
            )
            scores = {}
            for kind, (low, high) in limits.items():
                assert low <= 0 <= high
                for mode, (a0, a1) in basis["lohi"].items():
                    # Difference in other removal, if the entire metered rate
                    # were a rain-driven term plus a constant background flow.
                    minimum = max(0.0, a0 - high, low - a1)
                    scores[kind + "_" + mode] = minimum
            assert scores["same_point"] >= scores["separate_point"]
            rows.append((basis, scores))
    results = {}
    for split in ("all", "switch", "unchanged", "opposed"):
        cases = [
            s
            for r, s in rows
            if split == "all"
            or (split == "switch" and r["switch"])
            or (split == "unchanged" and not r["switch"])
            or (split == "opposed" and r["opposed"])
        ]
        results[split] = dict(
            pairs=len(cases),
            minimum_additional={
                key: dict(
                    outside=sum(w[key] > 1e-12 for w in cases),
                    maximum_m3s=max(w[key] for w in cases),
                )
                for key in rows[0][1]
            }
            if cases
            else {},
        )
    return results


def issue(past):
    if len(past) != 4 or any(a.finish != b.start for a, b in pairwise(past)):
        raise ValueError("Four consecutive past intervals required")
    p = np.array([[w.east, w.west] for w in past]) / DAY
    lengths = np.array([w.days for w in past], float)
    q = p / lengths[:, None]
    old, new = q[-2, 0], q[-1, 0]
    changed = bool(old > 0) != bool(new > 0)
    trend = new - old if changed else 0.0
    result = dict(
        last=rate(past[-1]),
        mean=float(p.sum() / lengths.sum()),
        east_trend=float(q[-1, 1] + max(0.0, new + trend)),
        east_restore=float(q[-1, 1] + (old if changed else new)),
        relax=float((q[-1] + q.min(axis=0)).sum() * 0.5),
    )
    assert min(result.values()) >= 0.0
    return result


def before(sequence, i):
    return issue(sequence[i - 4 : i])


def errors(groups):
    rows = []
    for part in groups:
        for i in range(4, len(part)):
            target = part[i]
            p = before(part, i)
            perturb = list(part)
            perturb[i] = Window(target.start, target.finish, 1.0e8, 1.0e8)
            assert before(perturb, i) == p
            assert (
                abs(
                    p["mean"]
                    - sum(r.total for r in part[i - 4 : i])
                    / (DAY * sum(r.days for r in part[i - 4 : i]))
                )
                < 1e-12
            )
            rows.append(
                dict(
                    winter=target.finish.month in (11, 12, 1, 2, 3),
                    changed=bool(part[i - 2].east) != bool(part[i - 1].east),
                    days=target.days,
                    error={k: p[k] - rate(target) for k in METHODS},
                )
            )
    results = {}
    for key in ("all", "winter", "warm", "changed", "stable"):
        pick = [
            v
            for v in rows
            if (key == "all")
            or (key in ("winter", "warm") and (key == "winter") == v["winter"])
            or (key in ("changed", "stable") and (key == "changed") == v["changed"])
        ]
        days = sum(v["days"] for v in pick)
        by = {}
        for name in METHODS:
            mae = sum(abs(v["error"][name]) * v["days"] for v in pick) / days
            volume = sum(v["error"][name] * v["days"] * DAY for v in pick)
            by[name] = dict(mae_m3s=mae, bias_m3=volume)
        results[key] = dict(intervals=len(pick), days=days, rules=by)
    return results


def run():
    groups, audit = data()
    obs, status, src = weather()
    sets = {"full": groups, "regular": regular(groups)}
    score = {k: errors(g) for k, g in sets.items()}
    totals = {k: explained(g, obs) for k, g in sets.items()}
    for k, n, d, expected in [("full", 62, 461, 0.0849), ("regular", 51, 356, 0.0808)]:
        actual = score[k]["all"]
        assert actual["intervals"] == n and actual["days"] == d
        assert abs(actual["rules"]["last"]["mae_m3s"] - expected) < 0.00005
    passed = {}
    for law in METHODS[1:]:

        def wins(test):
            a, b = test["rules"][law], test["rules"]["last"]
            return a["mae_m3s"] < b["mae_m3s"] and abs(a["bias_m3"]) < abs(b["bias_m3"])

        passed[law] = all(
            wins(score[k][s]) for k in sets for s in ("all", "winter", "warm")
        )
    emit(
        dict(
            station=CODE,
            sha256=src,
            status=status,
            area_m2=AREA,
            meter_pdf_sha256=audit["source_sha256"],
            rain_envelopes=totals,
            past_only=score,
            passed=passed,
            lead="Next reading, nominally seven days, with elapsed time for scoring only.",
        ),
        "supply",
    )
    for k in sets:
        print(k, score[k]["all"])
        print(
            k,
            totals[k]["all"]["pairs"],
            [
                (name, r["outside"])
                for name, r in totals[k]["all"]["minimum_additional"].items()
            ],
        )
    print("passes", passed)


if __name__ == "__main__":
    run()
