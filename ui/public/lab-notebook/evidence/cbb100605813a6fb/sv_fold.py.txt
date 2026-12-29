"""Whole-visit split. Calibrations are computed on a bounded historical prefix."""

import sys
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime

import numpy as np

from sv_measure import STARTS, observations, year_of
from sv_models import Geometry, Targets
from sv_sources import read, save

STAGES = {"development": (2021, (2021, 2022)), "test": (2023, (2023, 2024))}


@dataclass
class Panel:
    key: str
    model: Geometry
    targets: Targets
    a: np.ndarray
    w: np.ndarray
    velocity: np.ndarray
    classes: dict

    def forecast(self, mult=1.0):
        return self.model.predict(Targets(self.targets.t, self.targets.q * mult))


def fit(site, cut, unique=False):
    index = 2 if unique else 1
    # No subsequent feature is passed to the production fit or challenger.
    older = observations(site, cut)[index]
    valid = [v for v in older if v.valid]
    note = {"input": len(older), "valid": len(valid)}
    if len(valid) < 8 or len({v.m.flow for v in valid}) < 2:
        return None, note | {"reason": "insufficient calibration"}
    if any(v.m.flow > 0 and v.m.area and v.m.width and not v.valid for v in older):
        return None, note | {"reason": "invalid nonpositive geometry"}
    try:
        shape = Geometry(older, cut)
    except (LookupError, ZeroDivisionError) as exc:
        return None, note | {"reason": type(exc).__name__}
    test_q = np.geomspace(min(shape.training.q) / 2, max(shape.training.q) * 2, 81)
    trials = Targets(np.full_like(test_q, STARTS[cut]), test_q)
    estimates = shape.predict(trials)
    failures = {}
    for method, y in estimates.items():
        slopes = np.diff(y, axis=0) / np.diff(np.log(test_q))[:, None]
        a, w = slopes.T
        failures[method] = {
            "area_down": int(np.sum(a <= 0)),
            "width_down": int(np.sum(w < -1.0e-7)),
            "depth_down": int(np.sum((a - w) < -1.0e-7)),
            "velocity_down": int(np.sum(a > 1.0000001)),
        }
    note["response"] = failures
    note["fitted"] = shape.details
    return shape, note


def metadata(v):
    offset = (
        "unknown" if v.offset is None else ("far" if abs(v.offset) > 100.0 else "near")
    )
    ratio = v.m.width**2 / v.m.area
    size = "narrow" if ratio < 10.0 else ("wide" if ratio >= 50.0 else "middle")
    season = "warm" if 4 <= datetime.fromtimestamp(v.m.t, UTC).month <= 9 else "cool"
    return {
        "method": v.method,
        "instrument": v.instrument,
        "width_depth": size,
        "distance": offset,
        "season": season,
    }


def target(site, shape, cut, year, unique=False):
    full, normal, clean = observations(site, year + 1)
    eligible = clean if unique else normal
    train_ids = {v.visit for v in full if v.m.t < STARTS[cut] and v.visit}
    # A field visit spanning the boundary must never act as a new target.
    pool = [
        v
        for v in eligible
        if year_of(v.m.t) == year and v.valid and v.visit not in train_ids
    ]
    if not pool:
        return None
    q, a, w, speed, t = [
        np.array([getattr(v.m, k) for v in pool], dtype=float)
        for k in ("flow", "area", "width", "velocity", "t")
    ]
    assert np.min(t) >= STARTS[cut] and t.min() > max(shape.training.t)
    tags = [metadata(v) for v in pool]
    classes = {k: np.array([d[k] for d in tags]) for k in tags[0]}
    x = shape.training.q
    low, high = np.quantile(x, [0.25, 0.75])
    classes["extreme"] = np.where(
        q < x.min(), "below", np.where(q > x.max(), "above", "inside")
    )
    classes["quartile"] = np.where(q < low, "low", np.where(q > high, "high", "middle"))
    classes["continuity"] = np.where(
        ~np.isfinite(speed) | (speed <= 0),
        "unavailable",
        np.where(abs(speed * a / q - 1) > 0.05, "over5", "within5"),
    )
    return Panel(site, shape, Targets(t, q), a, w, speed, classes)


def panels(stage, unique=False, check=False):
    cut, years = STAGES[stage]
    selected = {str(year): [] for year in years}
    notes = {}
    for site in read("sources")["available"]:
        shape, note = fit(site, cut, unique)
        notes[site] = note
        if shape is None:
            continue
        note["targets"] = {}
        for year in years:
            group = target(site, shape, cut, year, unique)
            note["targets"][str(year)] = 0 if group is None else len(group.a)
            if group is not None:
                selected[str(year)].append(group)
        if check:
            # Independently filter the keyed full archive to the same cutoff.
            # Only count single-visit instability across a cutoff as a failure
            # for the actual, time-keyed production control.
            _full, normal, clean = observations(site, max(years) + 1)
            prior = [v for v in (clean if unique else normal) if v.m.t < STARTS[cut]]
            primary = observations(site, cut)[2 if unique else 1]
            if primary != prior:
                if not unique:
                    raise ValueError("Keyed history depends on later rows")
                note["clock"] = "a later row shared a field visit"
                continue
            copy = Geometry(prior, cut)
            grid = Targets(
                np.full(60, STARTS[cut]),
                np.geomspace(min(shape.training.q), max(shape.training.q), 60),
            )
            a, b = shape.predict(grid), copy.predict(grid)
            assert a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a)
            note["clock"] = "all predictions identical"
    return selected, notes


def ready(stage):
    if stage not in STAGES:
        raise ValueError(stage)
    if stage == "test":
        from sv_lock import selected

        selected()


if __name__ == "__main__":
    stage = sys.argv[1]
    ready(stage)
    for clean in (False, True):
        data, records = panels(stage, clean, True)
        name = "unique" if clean else "stored"
        save("fits-" + name + "-" + stage, records)
        print(
            name,
            Counter(d.get("reason", "ok") for d in records.values()),
            {k: (len(v), sum(len(p.a) for p in v)) for k, v in data.items()},
        )
