"""Optimistic componentwise attainable error, without changing the measured samples."""

from decimal import Decimal
from math import log

import numpy as np
from sv_fold import fit

from id_lock import complete
from id_sections import singleton
from id_sources import STARTS, archive, save


def interval(r, name, value, mode):
    x = Decimal(r.props[name])
    if mode == "reported":
        dr = Decimal("0.5").scaleb(x.as_tuple().exponent)
    elif mode == "generous":
        dr = x * Decimal(".05")
    elif mode == "point":
        dr = Decimal(0)
    else:
        raise ValueError(mode)
    fraction = float(dr / x)
    return [value * (1.0 - fraction), value * (1.0 + fraction)]


def prediction(r, model, mode):
    q = interval(r, "channel_flow", r.m.flow, mode)
    a = interval(r, "channel_area", r.m.area, mode)
    w = interval(r, "channel_width", r.m.width, mode)
    if min(*q, *a, *w) <= 0:
        return None
    support = np.array(q + [model.q_break] if q[0] < model.q_break < q[1] else q)
    values = []
    for res, obs in (
        (model.area(support), a),
        (model.width(support), w),
        (model.depth(support), [a[0] / w[1], a[1] / w[0]]),
    ):
        # A positive power law takes its extrema at the endpoints
        # or at its sole continuous change in slope.
        lo, hi = min(res), max(res)
        lower, upper = obs
        values.append(max(0.0, log(lower / hi), log(lo / upper)))
    return values


def run():
    complete()
    annual = {}
    for year in (2023, 2024):
        by_site = {}
        for key, raw in archive().items():
            model, _ = fit(key, 2023)
            if model is None:
                continue
            records = [
                r
                for r in singleton(raw)
                if STARTS[year] <= r.t < STARTS[year + 1] and r.v.valid
            ]
            if not records:
                continue
            score = {}
            for mode in ("point", "reported", "generous"):
                rows = [prediction(r, model.shape, mode) for r in records]
                usable = [r for r in rows if r is not None]
                note = {"n": len(usable), "zero_crossing": len(rows) - len(usable)}
                if usable:
                    a = np.array(usable)
                    note.update(
                        rmsle=np.sqrt(np.mean(a * a, axis=0)).tolist(),
                        overlap=np.sum(a == 0.0, axis=0).tolist(),
                        over_10pct=np.sum(a > np.log(1.10), axis=0).tolist(),
                    )
                score[mode] = note
            by_site[key] = score
        summary = {}
        for mode in ("point", "reported", "generous"):
            support = [n[mode] for n in by_site.values() if n[mode]["n"]]
            n = sum(g["n"] for g in support)
            zeros = sum(n[mode]["zero_crossing"] for n in by_site.values())
            rmse = np.sqrt(
                np.mean(np.array([n["rmsle"] for n in support]) ** 2, axis=0)
            )
            over = np.sum([n["over_10pct"] for n in support], axis=0)
            summary[mode] = {
                "n": n,
                "sites": len(support),
                "rmsle": rmse.tolist(),
                "over_10pct": over.tolist(),
                "zero_crossing": zeros,
            }
        annual[year] = {"aggregate": summary, "sites": by_site}
        print(year, summary["reported"])
    save("precision", annual)


if __name__ == "__main__":
    run()
