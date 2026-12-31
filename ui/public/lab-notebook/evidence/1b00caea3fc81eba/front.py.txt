"""Preregistered field test of advective spread versus supply. See front.md."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.special import erfcx, ndtr

from excursion import (
    DT,
    FT,
    ROOT,
    WINDOWS,
    design,
    events,
    load_window,
    route_length,
    travel,
)
from retrieve import FINAL_WINDOWS

CONTROLS = ("hold", "immediate", "fixed", "north", "south", "shorter")
CLOCKS = (
    *CONTROLS,
    "distributed",
    "up_to_121",
    "uniform",
    "fixed_spread",
    "south_spread",
    "report_length",
    "frozen_plug",
    "frozen_spread",
    "clock_only",
)


def response(travel, path, dispersion):
    """Dirichlet step at the source in a semi-infinite uniform reach.

    Use cumulative distance as time. The erfcx formulation combines the large
    exponential with the tail of the second Gaussian before exponentiation.
    """
    travel = np.asarray(travel, dtype=float)
    if (
        not np.isfinite(travel).all()
        or (travel < 0).any()
        or not np.isfinite([path, dispersion]).all()
        or min(path, dispersion) <= 0
    ):
        raise ValueError("Check distance and dispersion")
    out = np.zeros_like(travel)
    s = travel[travel > 0]
    scale = np.sqrt(2 * dispersion * s)
    a = (s - path) / scale
    b = (s + path) / (scale * np.sqrt(2))
    out[travel > 0] = ndtr(a) + 0.5 * np.exp(-0.5 * a * a) * erfcx(b)
    return out


def spread(u, contrasts, path, dispersion):
    """Advance the boundary steps. Velocities and contrasts are in SI and µS/cm."""
    if len(u) != len(contrasts) or (u < 0).any() or not np.isfinite(contrasts).all():
        raise ValueError("One source per reading and forward flow required")
    distance = np.r_[0.0, np.cumsum((u[1:] + u[:-1]) * (DT / 2))]
    lag = np.maximum(distance[1:, None] - distance[None, :-1], 0.0)
    kernel = response(lag, path, dispersion)
    steps = np.diff(np.r_[0.0, contrasts[:-1]])
    return kernel @ steps


def mapped(geom):
    d = route_length(geom)
    channels = {item["id"]: item for item in json.loads(geom.read_bytes())["elements"]}
    lambdas = {j: channels[j]["dispersion_m"] for j in (259, 258, 144)}
    if lambdas != {259: 18.3, 258: 18.3, 144: 344.1}:
        raise ValueError("Unexpected path")
    d["canal_dispersion_m"] = lambdas[259]
    d["effective_dispersion_m"] = (
        sum(lambdas[j] * d["path"][j]["traversed_m"] for j in lambdas) / d["to_gauge_m"]
    )
    return d


def clocks(e, d):
    observed, original, _ = design(e, d)
    x = {key: original[key] for key in CONTROLS}
    a = e.data
    u = a["un"]
    source = a["up"] - a["down"][0]
    full, cut = d["to_gauge_m"], d["to_121_m"]
    canal, eff = d["canal_dispersion_m"], d["effective_dispersion_m"]
    south = np.maximum(a["us"], 0.0)
    x["distributed"] = spread(u, source, full, eff)
    x["up_to_121"] = spread(u, source, cut, canal)
    x["uniform"] = spread(u, source, full, canal)
    x["fixed_spread"] = spread(np.full_like(u, 0.4 * FT), source, full, eff)
    x["south_spread"] = spread(south, source, full, eff)
    x["report_length"] = spread(u, source, 7300 * FT, eff)
    x["frozen_plug"] = travel(u, np.full_like(u, source[0]), 0.0, full)[0]
    step = spread(u, np.ones_like(u), full, eff)
    x["frozen_spread"] = source[0] * step
    x["clock_only"] = step
    return observed, x


def fractions(trials):
    fit = {}
    for k in CLOCKS:
        xx = sum(float(np.mean(x[k] * x[k])) for _, x in trials)
        xy = sum(float(np.mean(y * x[k])) for y, x in trials)
        coefficient = max(0.0, xy / xx) if xx > 0 else 0.0
        fit[k] = {
            "identified": bool(xx > 0),
            "fraction" if k != "clock_only" else "amplitude_uS_cm": coefficient
            if k == "clock_only"
            else min(1.0, coefficient),
        }
    return fit


def loss(e, fit, d):
    y, x = clocks(e, d)
    row = {
        "period": e.period,
        "day": e.day,
        "start": e.first,
        "pairs": len(y),
        "negative_south": int((e.data["us"] < 0).sum()),
    }
    for k in CLOCKS:
        value = fit[k]["amplitude_uS_cm" if k == "clock_only" else "fraction"]
        err = value * x[k] - y
        row[k + "_mse"] = float(np.mean(err * err))
        row[k + "_bias"] = float(err.mean())
    return row


def compare(rows, periods, label):
    """A positive paired difference favors the distributed north rule."""
    if not rows:
        return []
    mse = np.array([[row[k + "_mse"] for k in CLOCKS] for row in rows])
    rms = np.sqrt(mse.mean(axis=0))
    j = CLOCKS.index("distributed")
    rng = np.random.default_rng(232595)
    weights = np.zeros((2000, len(rows)))
    for period, days in periods.items():
        blocks = days // 2
        counts = rng.multinomial(blocks, np.full(blocks, 1 / blocks), size=2000)
        for i, row in enumerate(rows):
            if row["period"] == period:
                weights[:, i] = counts[:, row["day"] // 2]
    weights = weights[weights.sum(axis=1) > 0]
    samples = np.sqrt((weights @ mse) / weights.sum(axis=1)[:, None])
    bands = np.quantile(samples - samples[:, [j]], [0.025, 0.975], axis=0)
    return [
        {
            "window": label,
            "rule": k,
            "events": len(rows),
            "pairs": sum(r["pairs"] for r in rows),
            "rms": round(float(rms[i]), 5),
            "bias": round(float(np.mean([r[k + "_bias"] for r in rows])), 5),
            "wins_over_hold": int((mse[:, i] < mse[:, 0]).sum()),
            "wins_over_distributed": int((mse[:, i] < mse[:, j]).sum()),
            "delta": round(float(rms[i] - rms[j]), 5),
            "lower": round(float(bands[0, i]), 5),
            "upper": round(float(bands[1, i]), 5),
        }
        for i, k in enumerate(CLOCKS)
    ]


def outcome(data):
    rows = {(r["window"], r["rule"]): r for r in data}
    periods = list(FINAL_WINDOWS)
    enough = bool(
        all((w, "hold") in rows and rows[w, "hold"]["events"] >= 12 for w in periods)
        and rows["combined", "hold"]["events"] >= 24
    )

    def better(rules):
        return (
            enough
            and all(rows[w, k]["delta"] > 0 for w in periods for k in rules)
            and all(rows["combined", k]["lower"] > 0 for k in rules)
        )

    return {
        "enough_events": enough,
        "beats_registered_controls": better(
            ["hold", "immediate", "fixed", "north", "shorter", "fixed_spread"]
        ),
        "changing_source_indicated": better(["frozen_spread", "clock_only"]),
    }


def emit(path, data):
    if not data:
        return
    with path.open("x", encoding="utf8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        for item in data:
            w.writerow(
                {k: round(v, 6) if isinstance(v, float) else v for k, v in item.items()}
            )


def run(folder, geom, output):
    meta = json.loads((ROOT / "sources.json").read_bytes())
    d = mapped(geom)
    output.mkdir(exist_ok=False)
    result = {"path": d}
    for direction, label in [(-1, "negative"), (1, "positive")]:
        earlier = []
        tests = []
        coverage = {}
        for period, days in {**dict.fromkeys(WINDOWS[:2], 14), **FINAL_WINDOWS}.items():
            if period not in meta:
                coverage[period] = {"missing": True}
                continue
            a, stats = load_window(
                folder / (period + ".rdb"), period, meta[period], days
            )
            for key in ("un", "us"):
                a[key] *= direction
            used, counts = events(period, a)
            stats["selection"] = counts
            coverage[period] = stats
            (tests if period in FINAL_WINDOWS else earlier).extend(used)
        if not earlier:
            raise ValueError("No model can be estimated")
        fit = fractions([clocks(e, d) for e in earlier])
        rows = [loss(e, fit, d) for e in tests]
        scores = []
        for w, days in FINAL_WINDOWS.items():
            scores.extend(compare([r for r in rows if r["period"] == w], {w: days}, w))
        scores.extend(compare(rows, FINAL_WINDOWS, "combined"))
        result[label] = {
            "training_events": len(earlier),
            "coefficients": fit,
            "diagnosis": outcome(scores),
            "south_clipped_readings": sum(r["negative_south"] for r in rows),
            "coverage": coverage,
        }
        emit(output / f"front-{label}.csv", scores)
        emit(output / f"front-{label}-events.csv", rows)
    (output / "front.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("folder", "geom", "output"):
        p.add_argument(k, type=Path)
    run(**vars(p.parse_args()))
