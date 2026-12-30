"""Out-of-water-year comparison for the Woodland geometry and flow pairings."""

import math
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from development import channel, current, epoch, save, score, shape
from discharge import rows
from paired import combined
from scipy.interpolate import PchipInterpolator
from simultaneous import database


def season(r):
    d = datetime.fromisoformat(r["time"]).astimezone(ZoneInfo("America/Los_Angeles"))
    return d.year + int(d.month >= 10)


def curve(points, monotone=True, cubic=False):
    """Repeated flows receive one pooled value, weighted by observation count."""
    points = sorted(points)
    x = np.array(sorted({q for q, _ in points}))
    blocks = []
    for q in x:
        y = [math.log(y) for v, y in points if v == q]
        blocks.append((sum(y), len(y), 1))
        while monotone and len(blocks) > 1:
            a, b = blocks[-2:]
            if a[0] / a[1] <= b[0] / b[1]:
                break
            blocks[-2:] = [tuple(a[i] + b[i] for i in range(3))]
    logs = np.array([t / w for t, w, r in blocks for _ in range(r)])
    assert len(x) == len(logs) and min(x) > 0
    fn = PchipInterpolator(np.log(x), logs) if cubic and len(x) > 1 else None

    def value(q):
        qlog = math.log(min(max(q, x[0]), x[-1]))
        return math.exp(
            fn(qlog) if fn is not None else np.interp(qlog, np.log(x), logs)
        )

    return value


def build(train, dbsets):
    records = list(train.values())
    basic = shape(records)
    fits = {"restored": basic}
    for label, stored in dbsets.items():
        fits[label] = channel.fit([stored[epoch(v["time"])] for v in records])
    single = [v for v in records if v["components"] == 1]
    split = [v for v in records if v["components"] == 2]
    q0 = max(v["flow"] for v in single)
    q1 = min(v["flow"] for v in split)
    qmax = max(v["flow"] for v in records)
    limit = max(v["width"] for v in records)
    assert q0 < q1
    direct = {}
    main = {}
    side = {}
    for field in ("area", "width"):
        data = [(v["flow"], v[field]) for v in records]
        direct[field] = {
            tag: curve(data, mono, cubic)
            for tag, mono, cubic in (
                ("raw", False, False),
                ("pooled", True, False),
                ("cubic", True, True),
            )
        }
        low = [(v["flow"], v[field]) for v in single]
        main[field] = curve(low + [(v["flow"], v["parts"][0][field]) for v in split])
        side[field] = curve([(v["flow"], v["parts"][1][field]) for v in split])

    def apply(q):
        p = {label: current(m, q) for label, m in fits.items()}
        p["cap"] = [min(limit, p["restored"][0]), *p["restored"][1:]]
        factor = max(1.0, q / qmax) ** 0.6
        for k in direct["area"]:
            width = direct["width"][k](q)
            area = direct["area"][k](q) * factor
            p[k] = [width, area, q / area]
        for k, start in [("early", q0), ("middle", math.sqrt(q0 * q1)), ("late", q1)]:
            if q >= q1:
                weight = 1.0
            elif q <= start:
                weight = 0.0
            else:
                weight = math.log(q / start) / math.log(q1 / start)
            width = main["width"](q) + weight * side["width"](q)
            area = (main["area"](q) + weight * side["area"](q)) * factor
            p[k] = [width, area, q / area]
        return p

    return {
        "low_max": q0,
        "high_min": q1,
        "maximum": qmax,
        "width_limit": limit,
        "training": list(train),
        "breaks": {k: v.q_break for k, v in fits.items()},
    }, apply


def experiment(cache):
    record = combined(cache)
    source = rows(cache, "sections")
    stores = {"received": database(source), "reverse": database(source[::-1])}
    folds = {}
    preds = {}
    for year in sorted({season(v) for v in record.values()}):
        test = {
            i: v
            for i, v in record.items()
            if season(v) == year and v["status"] == "test"
        }
        if not test:
            continue
        train = {i: v for i, v in record.items() if season(v) != year}
        params, predict = build(train, stores)
        folds[str(year)] = params
        for i, v in test.items():
            preds[i] = {"predictions": predict(v["flow"]), "season": year}
    return record, preds, folds


def groups(records, preds):
    checks = {
        "all": lambda v: True,
        "paired": lambda v: v["components"] == 2,
        "main": lambda v: v["components"] == 1,
        "aligned": lambda v: v.get("aligned", False),
        "reliable": lambda v: v["rating"] in ("Good", "Fair"),
        "paired_reliable": lambda v: (
            v["components"] == 2 and v["rating"] in ("Good", "Fair")
        ),
        "poor": lambda v: v["rating"] == "Poor",
    }
    return {
        k: score(records, preds, [i for i in preds if check(records[i])])
        for k, check in checks.items()
    }


def replay(cache, out):
    records, preds, folds = experiment(cache)
    scores = groups(records, preds)
    save(out, "bounded.json", {"folds": folds, "predictions": preds, "scores": scores})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
