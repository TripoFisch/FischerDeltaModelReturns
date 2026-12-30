"""Temperature-range probabilities. These are not fish observations."""

import json
from pathlib import Path
import sys
import numpy as np
import bands
from support import load, output, TARGETS, SITES, west, old

SOURCES = {"previous": "estimate", "hold": "held", "base": "thermal"}


def daily(rows):
    days = []
    for r in rows:
        t = r["time"] - r["origin"]
        y = r["future"]["estimate"][t // 900 - 1] + r["residual"]["previous"]
        for d, hours, n, a in bands.daily(t, y[:, None]):
            q = slice(96 * (d - 1), 96 * d)
            full = {k: float(r["future"][v][q].mean()) for k, v in SOURCES.items()}
            days.append(
                dict(
                    key=r["key"],
                    origin=r["origin"],
                    end=r["end"],
                    site=r["site"],
                    band=r["band"],
                    day=d,
                    hours=hours,
                    n=n,
                    y=a[0],
                    model=full,
                )
            )
    return days


def mass(train, select):
    starts = {}
    z = np.zeros(len(train))
    for j, r in enumerate(train):
        if select(r):
            starts.setdefault(r["key"], {}).setdefault(r["site"], []).append(j)
    for sites in starts.values():
        for days in sites.values():
            z[days] = 1.0 / (len(starts) * len(sites) * len(days))
    return z, len(starts)


def inside(values, edges):
    a, b = edges
    return (values >= a) & (values <= b)


def probabilities(train, forecast, site, edges):
    assert len(set(r["key"] for r in train)) >= 3
    shared, _ = mass(train, lambda _: True)
    group, n_group = mass(train, lambda r: west(r["site"]) == west(site))
    same, n = mass(train, lambda r: r["site"] == site)
    if not n_group:
        group = shared
    w = n / (n + 3.0)
    truth = np.array([r["y"] for r in train])
    result = {"frequency": float(inside(truth, edges) @ shared)}
    for name, value in forecast.items():
        shifted = value + (truth - np.array([r["model"][name] for r in train]))
        in_band = inside(shifted, edges)
        result[name] = float(inside(value, edges))
        for label, dist in [
            ("shared", shared),
            ("partial", (1 - w) * shared + w * same),
            ("region", (1 - w) * group + w * same),
        ]:
            assert np.isclose(sum(dist), 1.0)
            result[name + "_" + label] = float(np.clip(in_band @ dist, 0.0, 1.0))
    return result


def summarize(rows, calibration=False):
    if not rows:
        return {"n": 0}
    yes = np.array([v["inside"] for v in rows])
    dates = np.array([v["key"] for v in rows])
    methods = {}
    for k in rows[0]["p"]:
        p = np.array([v["p"][k] for v in rows])
        hit = p >= 0.5 - 1e-14
        fp = int((hit & ~yes).sum())
        fn = int((~hit & yes).sum())
        score = dict(
            brier=np.mean((p - yes) ** 2),
            mean_p=p.mean(),
            false_in=fp,
            false_out=fn,
            balanced=0.5 * (fp / (~yes).sum() + fn / yes.sum())
            if yes.any() and (~yes).any()
            else None,
        )
        if calibration:
            b = np.minimum(np.floor(5 * p + 1e-14).astype(int), 4)
            score["reliability"] = [
                dict(
                    bin=int(j),
                    n=int((b == j).sum()),
                    mean=p[b == j].mean(),
                    frequency=yes[b == j].mean(),
                )
                for j in np.unique(b)
            ]
        methods[k] = score
    return dict(
        n=len(rows),
        inside=int(yes.sum()),
        outside=int((~yes).sum()),
        starts_in=len(set(dates[yes])),
        starts_out=len(set(dates[~yes])),
        enough=bool(
            min(yes.sum(), (~yes).sum()) >= 20
            and min(len(set(dates[yes])), len(set(dates[~yes]))) >= 3
        ),
        methods=methods,
    )


def compare(days, edges):
    calls = []
    for row in days:
        if row["key"] not in TARGETS:
            continue
        train = [
            p for p in days if p["end"] < row["origin"] and p["band"] == row["band"]
        ]
        pred = probabilities(train, row["model"], row["site"], edges)
        calls.append(
            dict(
                key=row["key"],
                site=row["site"],
                day=row["day"],
                p=pred,
                inside=inside(row["y"], edges),
                away=min(abs(row["y"] - e) for e in edges) > 0.3,
            )
        )
    complete = summarize(calls, True)
    weeks = {
        k: summarize([c for c in calls if lo <= c["day"] <= hi])
        for k, lo, hi in [("first", 1, 7), ("second", 8, 14), ("last", 14, 14)]
    }
    dates = {k: summarize([c for c in calls if c["key"] == k]) for k in TARGETS}
    sites = {s: summarize([c for c in calls if c["site"] == s]) for s in SITES}
    check = {}
    for m in ("previous_shared", "previous_partial", "previous_region"):
        score = complete["methods"][m]
        beats = [
            d
            for d, v in dates.items()
            if v["methods"][m]["brier"] < v["methods"]["previous"]["brier"]
        ]
        guards = all(
            v["methods"][m]["balanced"] is not None
            and v["methods"][m]["balanced"] <= v["methods"]["previous"]["balanced"]
            for v in (complete, weeks["second"])
        )
        better = all(
            score["brier"] < complete["methods"][k]["brier"]
            for k in (
                "previous",
                "hold",
                "base",
                "frequency",
                "hold_shared",
                "base_shared",
            )
        )
        check[m] = dict(
            start_wins=beats,
            balanced=bool(guards),
            better=bool(better),
            passes=bool(complete["enough"] and len(beats) >= 3 and guards and better),
        )
    return dict(
        overall=complete,
        away=summarize([v for v in calls if v["away"]]),
        weeks=weeks,
        sites=sites,
        dates=dates,
        checks=check,
    )


def run(rows):
    ref = json.loads((Path(bands.__file__).with_name("bands.json")).read_bytes())
    assert old.digest(bands.CONFIG) == ref["config"]
    data = daily(rows)
    assert (
        len(data)
        == len(set((d["key"], d["site"], d["day"]) for d in data))
        == ref["all"]["days"]
    )
    assert sum(d["n"] for d in data) == ref["all"]["quarters"]
    for name, edges in ref["bands"].items():
        assert (
            sum(inside(d["y"], edges) for d in data)
            == ref["all"][name]["all"]["inside"]
        )
    return dict(
        config=ref["config"],
        settings=ref["bands"],
        starts=list(TARGETS),
        historical_days=len(data),
        results={k: compare(data, v) for k, v in ref["bands"].items()},
    )


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
