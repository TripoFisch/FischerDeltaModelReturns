"""Estimate interval width with strictly earlier target windows only."""

import json
from pathlib import Path
import sqlite3
import sys
import numpy as np

from clock_scores import (
    KEYS,
    SITES,
    DT,
    HOUR,
    ARCHIVE,
    digest,
    readings,
    forecast,
    metric,
)
from agreement import apply
from combined import HERE, inputs
from sky import CONTROL

BANDS = {
    "first": (0, 24),
    "two_seven": (24, 168),
    "eight_thirteen": (168, 312),
    "last": (312, 336),
}
MODES = ("previous", "hold", "base", "local", "scale")


def gather(root, db):
    control = json.loads((HERE / "combined.json").read_bytes())["records"]
    calendar = json.loads(CONTROL.read_bytes())["issues"]
    result = []
    for key in KEYS:
        origin = calendar[key]["meta"]["issue"]
        end = origin + int(calendar[key]["meta"]["supported_h"] * HOUR)
        with (
            np.load(root / "switch" / (key + ".npz")) as a,
            np.load(root / "travelsky" / (key + ".npz")) as b,
        ):
            assert tuple(a["sites"]) == tuple(b["sites"]) == SITES
            t = np.arange(origin + DT, end + DT, DT)
            for arrays in (a, b):
                np.testing.assert_array_equal(arrays["times"][: len(t)], t)
            for site, ref in control[key]["all"].items():
                j = SITES.index(site)
                raw = readings(db, site, origin - 25 * HOUR + 1, origin)
                past = {s: r[0] for s, r in raw.items()}
                y = b["eligible"][: len(t), j].astype(float)
                base = a["base"][: len(t), j].astype(float)
                held, model, anchor, shifted, _ = forecast(
                    raw, origin, y, np.zeros(len(y))
                ).T
                v = apply(
                    origin,
                    t - origin,
                    past,
                    held[0],
                    model,
                    anchor[0],
                    shifted,
                    replay=(key, root, j, base),
                )[0]["discount"]
                history = np.array([past[s] for s in sorted(past)])
                step = abs(np.diff(history))
                positive = step[step > 0]
                scale = (
                    np.maximum(history.std() + abs(base - y), positive.min())
                    if len(positive)
                    else None
                )
                target = readings(db, site, origin + 1, end)
                stamps = np.array(sorted(target))
                actual = np.array([target[s][0] for s in stamps])
                ix = np.searchsorted(t, stamps)
                np.testing.assert_array_equal(t[ix], stamps)
                fetched = np.array([target[s][1] or np.inf for s in stamps])
                errors = {}
                for name, series in (("base", base), ("hold", held), ("previous", v)):
                    delta = series[ix] - actual
                    for label, value in metric(delta).items():
                        np.testing.assert_allclose(
                            value, ref[name][label], atol=1.0e-10, rtol=0
                        )
                    errors[name] = abs(delta)
                for band, (low, high) in BANDS.items():
                    take = (stamps > origin + low * HOUR) & (
                        stamps <= origin + high * HOUR
                    )
                    if take.any():
                        result.append(
                            dict(
                                key=key,
                                site=site,
                                origin=origin,
                                band=band,
                                end=end,
                                time=stamps[take],
                                fetched=fetched[take],
                                scale=scale[ix[take]] if scale is not None else None,
                                **{n: e[take] for n, e in errors.items()},
                            )
                        )
    assert sum(len(r["time"]) for r in result) == 50345
    return result


def measure(error, radius):
    assert np.all(np.isfinite(radius)) and np.min(radius) >= 0
    width = np.broadcast_to(2 * radius, error.shape)
    miss = np.maximum(error - radius, 0.0)
    return np.column_stack((error <= radius, width, width + 10 * miss))


def classify(r, prior):
    assert len({p["key"] for p in prior}) >= 3
    assert all(
        p["band"] == r["band"] and p["time"][-1] <= p["end"] < r["origin"]
        for p in prior
    )

    def radius(rows, name):
        x = np.concatenate([row[name] for row in rows])
        return float(np.quantile(x, 0.8, method="higher"))

    def training(rows):
        return len({p["key"] for p in rows}) >= 3

    radii = {name: radius(prior, name) for name in MODES[:3]}
    same = [p for p in prior if p["site"] == r["site"]]
    scaled = [p for p in prior if p["scale"] is not None]
    use_local = training(same)
    use_scale = training(scaled) and r["scale"] is not None
    radii["local"] = radius(same, "previous") if use_local else radii["previous"]
    if use_scale:
        normalized = np.concatenate([p["previous"] / p["scale"] for p in scaled])
        radii["scale"] = r["scale"] * np.quantile(normalized, 0.8, method="higher")
    else:
        radii["scale"] = radii["previous"]
    scores = {
        name: measure(r[name] if name in ("base", "hold") else r["previous"], dist)
        for name, dist in radii.items()
    }
    return dict(
        key=r["key"],
        site=r["site"],
        band=r["band"],
        scores=scores,
        local_fallback=not use_local,
        scale_fallback=not use_scale,
    )


def summarize(rows):
    result = {}
    for name in MODES:
        joined = np.vstack([r["scores"][name] for r in rows])
        result[name] = dict(
            n=len(joined),
            covered=int(joined[:, 0].sum()),
            coverage=float(joined[:, 0].mean()),
            width=float(joined[:, 1].mean()),
            score=float(joined[:, 2].mean()),
        )
    return result


def analyze(rows):
    keys = KEYS[3:]
    calls = []
    audit = {}
    for key in keys:
        origin = next(r["origin"] for r in rows if r["key"] == key)
        prior = [r for r in rows if r["end"] < origin]
        assert set(r["key"] for r in prior) == set(KEYS[: KEYS.index(key)])
        audit[key] = dict(
            training_starts=len(set(r["key"] for r in prior)),
            latest_prior_h=float((origin - max(r["time"][-1] for r in prior)) / HOUR),
            n=sum(len(r["time"]) for r in prior),
            late=sum(int(np.count_nonzero(r["fetched"] > origin)) for r in prior),
        )
        for r in rows:
            if r["key"] == key:
                calls.append(classify(r, [p for p in prior if p["band"] == r["band"]]))

    def split(field, items):
        return {n: summarize([c for c in calls if c[field] == n]) for n in items}

    overall = summarize(calls)
    sites = split("site", SITES)
    leads = split("band", BANDS)
    guards = {}
    for k in ("previous", "local", "scale"):
        target = overall[k]
        guards[k] = (
            all(0.7 <= x[k]["coverage"] <= 0.9 for x in leads.values())
            and all(x[k]["coverage"] >= 0.6 for x in sites.values())
            and all(
                target[stat] < overall[baseline][stat]
                for baseline in ("hold", "base")
                for stat in ("score", "width")
            )
        )
    return dict(
        audit=audit,
        overall=overall,
        sites=sites,
        leads=leads,
        dates=split("key", keys),
        passed=guards,
        targets=len(calls),
        fallbacks={
            m: sum(r[m] for r in calls) for m in ("local_fallback", "scale_fallback")
        },
    )


def run(root, archive):
    inputs(root)
    assert digest(archive) == ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    records = gather(root, db)
    db.close()
    return analyze(records)


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
