"""Balance and causal-rate diagnostics for the preregistered two-meter comparison."""

import sys
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import median

from inventory import keep
from meters import AF, DAY, read, regular


def summarize(rows):
    volume = sum(w.total for w in rows)
    east = sum(w.east for w in rows)
    west = sum(w.west for w in rows)
    days = sum(w.days for w in rows)
    assert abs(east + west - volume) < 1e-5
    return {
        "intervals": len(rows),
        "days": days,
        "total_af": volume / AF,
        "mean_m3_s": volume / (days * DAY),
        "east_fraction": east / volume,
        "east_nonzero": sum(w.east > 0 for w in rows),
        "west_nonzero": sum(w.west > 0 for w in rows),
        "east_largest_interval_share": max(w.east / w.total for w in rows if w.total),
        "volume_m3_omitted_without_east": east,
        "volume_m3_omitted_without_west": west,
    }


def groups(rows):
    yield "all", rows
    for season in ("winter", "warm"):
        group = [
            q
            for q in rows
            if (q.finish.month in (11, 12, 1, 2, 3)) == (season == "winter")
        ]
        if group:
            yield season, group
    for year in sorted({q.finish.year for q in rows}):
        yield str(year), [q for q in rows if q.finish.year == year]


def average(points, f, axis):
    return sum(getattr(q, axis) * f for q in points) / (
        sum(q.days for q in points) * DAY
    )


def predictions(prior, fe=1.0, fw=1.0):
    assert len(prior) == 4
    e = average(prior, fe, "east")
    w = average(prior, fw, "west")
    last = prior[-1]
    oldest = prior[0]

    def total(v):
        return (fe * v.east + fw * v.west) / (v.days * DAY)

    return {
        "last": total(last),
        "repeat_four": total(oldest),
        "smooth_both": e + w,
        "smooth_east": e + fw * last.west / (last.days * DAY),
        "smooth_west": w + fe * last.east / (last.days * DAY),
    }


def evaluate(pairs, fe=1.0, fw=1.0):
    scores = []
    for prior, target in pairs:
        assert prior[-1].finish == target.start
        expected = predictions(prior, fe, fw)
        observed = (fe * target.east + fw * target.west) / (target.days * DAY)
        scores.append((target.days, {k: v - observed for k, v in expected.items()}))
    count = sum(t for t, _ in scores)
    ret = {}
    for k in scores[0][1]:
        mae = sum(t * abs(d[k]) for t, d in scores) / count
        bias = sum(t * d[k] for t, d in scores) / count
        delta = [abs(d["last"]) - abs(d[k]) for _, d in scores]
        ret[k] = {
            "mae_m3_s": mae,
            "bias_m3_s": bias,
            "net_excess_m3": bias * count * DAY,
            "closer": sum(x > 1e-10 for x in delta),
            "worse": sum(x < -1e-10 for x in delta),
        }
    return {"intervals": len(pairs), "days": count, "rules": ret}


def replay(segments):
    pairs = [(p[i - 4 : i], p[i]) for p in segments for i in range(4, len(p))]
    records = {}
    for label, items in groups([t for h, t in pairs]):
        days = {t.finish for t in items}
        selected = [(h, t) for h, t in pairs if t.finish in days]
        assert len(selected) == len(items)
        records[label] = evaluate(selected)
    # Fixed calibration multipliers for all intervals of each meter.
    comparisons = {}
    for e, w in product((0.98, 1.02), repeat=2):
        s = evaluate(pairs, e, w)["rules"]
        comparisons[f"{e}/{w}"] = {k: r["mae_m3_s"] for k, r in s.items()}
    records["calibration_mae_m3_s"] = comparisons
    return records


def balance(volumes, days):
    # Positive discrepancy fills storage. Offset every ordinate by -min
    # to get the smallest nonnegative trajectory with this input rate.
    rate = sum(volumes) / sum(days)
    errors = [rate * t - v for t, v in zip(days, volumes)]
    y = list(accumulate(errors, initial=0.0))
    assert abs(y[-1]) < 1e-6
    y[-1] = 0.0
    return {
        "span_m3": max(y) - min(y),
        "initial_m3": -min(y),
        "peak_day": sum(days[: y.index(max(y))]),
        "low_day": sum(days[: y.index(min(y))]),
        "absolute_m3": sum(abs(e) for e in errors),
        "closure_m3": abs(sum(errors)),
    }


def burden(part):
    d = [q.days for q in part]
    v = [q.total for q in part]
    pool = balance(v, d)
    split = sum(
        balance([getattr(q, k) for q in part], d)["span_m3"] for k in ("east", "west")
    )
    assert split + 1e-6 >= pool["span_m3"]
    corner = [
        balance([n * f for n, f in zip(v, case)], d)["span_m3"]
        for case in product((0.98, 1.02), repeat=4)
    ]
    # Calibration may perturb the endpoints in opposite directions. Vertex
    # extremes are scenarios, not a tight lower bound over continuous factors.
    return dict(
        start=part[0].start.isoformat(),
        finish=part[-1].finish.isoformat(),
        days=sum(d),
        **pool,
        separate_m3=split,
        corner_min_m3=min(corner),
        corner_max_m3=max(corner),
    )


def blocks(segments, offset):
    rows = [
        burden(part[i : i + 4])
        for part in segments
        for i in range(offset, len(part) - 3, 4)
    ]
    days = sum(w["days"] for w in rows)
    largest = max(rows, key=lambda w: w["span_m3"])
    summary = {
        "blocks": len(rows),
        "days": days,
        "median_m3": median(w["span_m3"] for w in rows),
        "max_m3": largest["span_m3"],
        "largest_start": largest["start"],
        "uniform_mae_m3_s": sum(w["absolute_m3"] for w in rows) / (days * DAY),
        "maximum_absolute_budget_error_m3": max(w["closure_m3"] for w in rows),
        "split_larger": sum(w["separate_m3"] > w["span_m3"] + 1e-6 for w in rows),
        "max_separate_minus_pool_m3": max(
            w["separate_m3"] - w["span_m3"] for w in rows
        ),
    }
    if not offset:
        summary["windows"] = rows
    return summary


def study(segments):
    rows = [q for part in segments for q in part]
    assert all(all(a.finish == b.start for a, b in pairwise(part)) for part in segments)
    assert all(q.days > 0 and q.total >= 0 for q in rows)
    return {
        "meters": {k: summarize(items) for k, items in groups(rows)},
        "segments": [len(part) for part in segments],
        "timing": replay(segments),
        "buffer": {str(j): blocks(segments, j) for j in range(4)},
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    segments, receipt = read(Path(sys.argv[1]))
    out = {"all": study(segments), "regular": study(regular(segments))}
    for k, s in out.items():
        print(k, s["meters"]["all"])
        print(
            {
                j: (
                    q["blocks"],
                    round(q["median_m3"]),
                    round(q["max_m3"]),
                    q["uniform_mae_m3_s"],
                )
                for j, q in s["buffer"].items()
            }
        )
        print(
            {
                j: (
                    q["intervals"],
                    q["days"],
                    {k: round(t["mae_m3_s"], 4) for k, t in q["rules"].items()},
                )
                for j, q in s["timing"].items()
                if "rules" in q
            }
        )
    keep("results.json", out)
