"""Compare asymmetric temperature bounds and a separate median estimate."""

from pathlib import Path
import sys
import numpy as np
from pool import weights, mixture, predict
from support import KEYS, TARGETS, SITES, BANDS, earlier, observed, output, report, load


def signed(train, site):
    shared = weights(train, lambda r: True)
    same = weights(train, lambda r: r["site"] == site)
    n = int(np.count_nonzero(same))
    f = n / (n + 3.0)
    recency = np.array([2.0 ** KEYS.index(r["key"]) for r in train])

    def recent(w):
        raw = w * recency
        return raw / raw.sum() if raw.any() else raw

    methods = {
        "all_signed": shared,
        "partial_signed": (1.0 - f) * shared + f * same,
        "recent_signed": (1.0 - f) * recent(shared) + f * recent(same),
    }
    vals = [{"previous": r["residual"]["previous"]} for r in train]
    return {
        k: [mixture(vals, w, q) for q in (0.1, 0.5, 0.9)] for k, w in methods.items()
    }


def assess(diff, triple):
    lo, mid, hi = triple
    assert np.isfinite(triple).all() and np.all(lo <= mid) and np.all(mid <= hi)
    width = np.broadcast_to(np.subtract(hi, lo), diff.shape)
    miss = np.maximum(0.0, lo - diff) + np.maximum(0.0, diff - hi)
    return np.column_stack((miss == 0, width, width + 10 * miss, diff < lo, diff > hi))


def point(calls):
    def local(err):
        return dict(
            mae=float(abs(err).mean()),
            rmse=float(np.sqrt(np.mean(err**2))),
            observed_minus_model=float(err.mean()),
        )

    def combine(seq):
        return {k: float(np.mean([v[k] for v in seq])) for k in seq[0]}

    def table(rows, name):
        dates = {}
        stations = {s: [] for s in SITES}
        pairs = {}
        for k in TARGETS:
            day = {}
            for s in SITES:
                seq = [
                    r["point"][name] for r in rows if (r["key"], r["site"]) == (k, s)
                ]
                if seq:
                    day[s] = pairs[k + " " + s] = local(np.concatenate(seq))
                    stations[s].append(day[s])
            if day:
                dates[k] = combine(list(day.values()))
        return dict(
            equal=combine(list(dates.values())),
            starts=dates,
            sites={s: combine(v) for s, v in stations.items() if v},
            pairs=pairs,
        )

    methods = calls[0]["point"]
    groups = {
        "all": list(BANDS),
        "week_two": ["eight_thirteen", "last"],
        **{b: [b] for b in BANDS},
    }
    out = {
        g: {k: table([r for r in calls if r["band"] in parts], k) for k in methods}
        for g, parts in groups.items()
    }
    base = out["all"]["previous"]
    vet = {}
    for k, row in out["all"].items():
        fields = ("mae", "rmse")
        lost = [
            pair
            for pair, v in row["pairs"].items()
            if any(v[m] > base["pairs"][pair][m] * 1.05 for m in fields)
        ]
        overall = all(
            row["equal"][m] < out["all"][b]["equal"][m]
            for b in ("previous", "hold")
            for m in fields
        )
        late = all(
            out["week_two"][k]["equal"][m] <= out["week_two"]["previous"]["equal"][m]
            for m in fields
        )
        vet[k] = dict(
            losses=lost,
            overall=overall,
            week_two=late,
            passes=overall and late and not lost,
        )
    return dict(scores=out, checks=vet)


def run(rows, method=signed):
    calls, audit = [], []
    for r in rows:
        if r["key"] not in TARGETS:
            continue
        train = earlier(rows, r)
        radii, _ = predict(train, r["site"])
        item = observed(
            r, {k: radii[k] for k in ("previous", "hold", "base", "partial")}
        )
        item["point"] = dict(r["residual"])
        triples = method(train, r["site"])
        audit.append(
            dict(key=r["key"], site=r["site"], band=r["band"], offsets=triples)
        )
        diff = r["residual"]["previous"]
        for k, t in triples.items():
            item["scores"][k] = assess(diff, t)
            item["point"][k] = diff - t[1]
        calls.append(item)
    result = report(calls, audit)
    control = result["overall"]["previous"]
    for k, row in result["overall"].items():
        result["passed"][k] &= (
            row["colder"] < control["colder"] and row["coverage"] >= control["coverage"]
        )
    result["passed"] = {k: bool(v) for k, v in result["passed"].items()}
    result["point"] = point(calls)
    return result


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
