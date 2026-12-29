"""One stream must span the gap on its own. Do not infer reception times."""

import sys
from pathlib import Path
import os
from collections import Counter
import numpy as np
import thermal_memory as tm
from thermal_recovery import cycles, residuals
from thermal_guard import plateau

sys.path.insert(0, str(tm.HERE.parent / "bay_thermal_consensus_20261228"))
from evidence import pair, agreement
from continuity import LIMIT_C
from paired import check, available

H = 3600


def select(a, b, t, receipt):
    # A candidate can lose paired coverage without losing its own coverage.
    decision = check(a, b, t, receipt=receipt)
    if decision.status != "sustained":
        return None
    data = [available(v, t, receipt=receipt) for v in (a, b)]
    x, y = data
    ts, i, j = np.intersect1d(x[:, 0], y[:, 0], return_indices=True, assume_unique=True)
    both = np.column_stack([x[i, 1], y[j, 1]])
    gap = both[:, 0] - both[:, 1]
    ok = np.flatnonzero(abs(gap) <= LIMIT_C)
    if not len(ok) or t - ts[ok[-1]] > 24 * H:
        return None
    k = ok[-1]
    if np.any(gap[k + 1 :] * np.sign(gap[-1]) <= LIMIT_C):
        return None
    choose = []
    for p, q in ((0, 1), (1, 0)):
        block = data[p]
        z = block[block[:, 0] >= ts[k]]
        if (
            np.diff(z[:, 0]).max() <= H
            and np.max(abs(np.diff(z[:, 1]))) <= LIMIT_C
            and np.max(abs(z[:, 1] - z[0, 1])) <= LIMIT_C
            and abs(both[k + 1, q] - both[k, q]) > LIMIT_C
        ):
            choose.append(p)
    return choose[0] if len(choose) == 1 else None


def run():
    a, b, records, support = pair()
    info = Counter()
    matched = []
    for stamp, x, y in records:
        t = int(stamp)
        u, v = agreement.context(a, t), agreement.context(b, t)
        p = select(u, v, t, False)
        q = select(v, u, t, False)
        assert (p is None and q is None) or (p is not None and q == 1 - p)
        if p is not None:
            assert abs(x - y) > LIMIT_C
            matched.append([t, p])
        if select(u, v, t, True) is not None:
            info["received"] += 1
    usgs = dict(b[:, :2])
    groups, data = tm.inputs()
    with np.load(Path(os.environ["RESEARCH"]) / "build/heat.npz") as z:
        j = z["names"].tolist().index("FPT")
        reference = z["pred"][:, j].reshape(len(tm.ISSUES), 336, -1)
        obs = z["truth"][:, j].reshape(len(tm.ISSUES), 336)
    scores = []
    used = []
    for i, t in enumerate(tm.ISSUES):
        base = reference[i]
        if not np.isfinite(base).all():
            continue
        before = plateau(data["FPT"], t)
        u, v = agreement.context(a, t), agreement.context(b, t)
        pick = select(u, v, t, False)
        if pick == 1 and before is not None and t in usgs:
            d, w = residuals(before, t)
            seasonal = base[:, 4] - base[:, 2]
            pre = d[-1] + cycles(tm.sun.HOURS) @ w + seasonal
            linked = (
                usgs[t]
                + (cycles(tm.sun.HOURS) - cycles(np.array([0.0]))) @ w
                + seasonal
            )
            used.append(i)
        else:
            pre = linked = base[:, 4]
        models = np.column_stack((base[:, 1], base[:, 4], pre, linked))
        other = np.array([usgs.get(stamp, np.nan) for stamp in t + tm.sun.HOURS * H])
        for day in range(14):
            ix = np.arange(day * 24, (day + 1) * 24)
            ok = ix[np.isfinite(obs[i, ix]) & np.isfinite(other[ix])]
            if len(ok) < 18:
                continue
            mean = models[ok].mean(0)
            scores.append(
                (day + 1, len(ok), mean - obs[i, ok].mean(), mean - other[ok].mean())
            )
    results = {}
    for key, selec in (
        ("all", range(1, 15)),
        ("first", range(1, 8)),
        ("second", range(8, 15)),
        ("14", [14]),
    ):
        rows = [v for v in scores if v[0] in selec]
        item = results[key] = dict(n=len(rows), hours=sum(r[1] for r in rows))
        for num, label in enumerate(("CDEC", "USGS"), 2):
            vals = np.array([r[num] for r in rows])
            item[label] = dict(
                zip(
                    ("mean", "solar", "preceding", "reference"),
                    np.sqrt(np.mean(vals**2, axis=0)).tolist(),
                    strict=True,
                )
            )
    tm.put(
        "peer-temperature.json",
        dict(
            n=len(records),
            received=info["received"],
            decisions=matched,
            used=used,
            stats=results,
            source=support,
        ),
    )
    print(len(records), len(matched), info["received"], used, results["all"])


if __name__ == "__main__":
    run()
