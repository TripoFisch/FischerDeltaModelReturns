"""Independent Railroad Cut campaign reconstruction. No Sturgeon forecasts are read."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from retrieve import WINDOWS, data_digest, url

ROOT = Path(__file__).resolve().parent
FIELDS = {
    "375622121332201": {
        "un": "312731_72255",
        "us": "312805_72255",
        "qn": "312733_00060",
        "qs": "312806_00060",
        "up": "308648_00095",
    },
    "11312676": {"down": "15246_00095"},
}
NEEDED = ["un", "us", "up", "down"]
# Agency units follow parameter headers. Both direction conventions are retained.
RULES = ["hold", "immediate", "fixed", "north", "south", "mean", "shorter", "longer"]
FT = 0.3048
DT = 900
META = {"259": (-121.556175, 37.93947778), "144": (-121.5337, 37.94226944)}
GEO = "c65808ddd88b848187f08294397b2fad94711f778a9eaede0eb8460f140e3eb4"


EXTRACT = "49f4e9f4c534b485d3c9203aa944eb61eaccf6bb92a0cbfe398366f0f8448737"


def route_length(p):
    from pyproj import Transformer
    from shapely.geometry import LineString, Point

    raw = p.read_bytes()
    if (
        hashlib.sha256(raw).hexdigest() != GEO
        and hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != EXTRACT
    ):
        raise ValueError("Unknown geometry")
    geo = json.loads(raw)
    t = Transformer.from_crs(4269, 26910, always_xy=True)
    audit = {}
    lengths = []
    for j, ends in [(259, (213, 86)), (258, (121, 213)), (144, (121, 122))]:
        i = next(k for k, r in enumerate(geo["elements"]) if r["id"] == j)
        element = geo["elements"][i]
        if (element["up"], element["down"]) != ends:
            raise ValueError("Unexpected channel direction")
        path = LineString([t.transform(*node) for node in geo["lines"][i]])
        length = element["end_m"] - element["start_m"]
        info = {"drawn_length_m": path.length, "hydraulic_length_m": length}
        if str(j) in META:
            point = Point(*t.transform(*META[str(j)]))
            fraction = path.project(point, normalized=True)
            info.update(fraction=fraction, distance_to_axis_m=path.distance(point))
        else:
            fraction = 1.0
        lengths.append(length * fraction)
        info["traversed_m"] = lengths[-1]
        audit[j] = info
    return {"path": audit, "to_121_m": sum(lengths[:2]), "to_gauge_m": sum(lengths)}


def timestamp(day, zone):
    # The California sites serve local PST or PDT. No offset inference.
    offset = {"PST": -8, "PDT": -7}[zone]
    t = datetime.fromisoformat(day).replace(tzinfo=timezone(timedelta(hours=offset)))
    if t.second or t.minute % 15:
        raise ValueError("Unexpected sample frequency")
    return int(t.timestamp())


def approved(value, flag):
    if flag.strip() != "A":
        return np.nan
    try:
        v = float(value)
    except ValueError:
        return np.nan
    return v if np.isfinite(v) else np.nan


def load_window(path, start, expected, days=14):
    body = path.read_bytes()
    if expected["url"] != url(start, days) or expected["data_sha256"] != data_digest(
        body
    ):
        raise ValueError("USGS series or query changed")
    variables = {key: {} for station in FIELDS.values() for key in station}
    flags = {key: Counter() for key in variables}
    header = None
    zones = set()
    for line in body.decode("utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t")
        if fields[0] == "agency_cd":
            header = fields
        elif fields[0] == "USGS":
            rec = dict(zip(header, fields, strict=True))
            zones.add(rec["tz_cd"])
            stamp = timestamp(rec["datetime"], rec["tz_cd"])
            for key, col in FIELDS[rec["site_no"]].items():
                if col not in rec:
                    continue
                flag = rec[col + "_cd"].strip()
                flags[key][flag] += 1
                value = approved(rec[col], flag)
                if stamp in variables[key]:
                    raise ValueError("Duplicate observation")
                if key in ("up", "down") and value <= 0:
                    raise ValueError("Review conductivity")
                variables[key][stamp] = value
    if len(zones) != 1:
        raise ValueError("Check station time zones")
    zone = next(iter(zones))
    a = timestamp(start + " 00:00", zone)
    clock = np.arange(a, a + days * 86400, DT)
    arrays = {
        k: np.array([s.get(t, np.nan) for t in clock]) for k, s in variables.items()
    }
    for k in ["un", "us"]:
        arrays[k] *= FT
    valid = np.isfinite(np.array([arrays[k] for k in ("un", "us", "qn", "qs")])).all(
        axis=0
    )
    un, us, qn, qs = [arrays[k] for k in ("un", "us", "qn", "qs")]
    moving = valid & (np.minimum(abs(un), abs(us)) >= 0.03)
    same = moving & (un * us > 0) & (qn * qs > 0)
    stats = {
        "zone": zone,
        "quarters": len(clock),
        "quality": flags,
        "approved": {key: int(np.isfinite(v).sum()) for key, v in arrays.items()},
        "moving": int(moving.sum()),
        "opposed": int((moving & (un * us < 0)).sum()),
        "velocity_discharge_sign_mismatch": int(
            (moving & ((un * qn < 0) | (us * qs < 0))).sum()
        ),
        "same_sign": int(same.sum()),
        "median_north_fraction": float(np.median(qn[same] / (qn[same] + qs[same])))
        if same.any()
        else None,
    }
    return arrays, stats


@dataclass
class Event:
    period: str
    day: int
    first: int
    data: dict


def events(period, arrays):
    un = arrays["un"]
    bounds = np.flatnonzero(np.diff(np.r_[False, un > 0, False]))
    counts = Counter()
    selected = []
    for a, b in zip(bounds[::2], bounds[1::2], strict=True):
        if a == 0 or b == len(un) or not (un[a - 1] <= 0 and un[b] <= 0):
            counts["unbounded"] += 1
        elif not 8 <= b - a - 1 <= 40:
            counts["duration"] += 1
        elif not all(np.isfinite(arrays[key][a:b]).all() for key in NEEDED):
            counts["gap"] += 1
        else:
            counts["used"] += 1
            selected.append(
                Event(
                    period, int(a // 96), int(a), {k: v[a:b] for k, v in arrays.items()}
                )
            )
    return selected, counts


def travel(u, source, baseline, meters):
    """Backtrace to the first crossing from each evaluation time (latest preceding departure)."""
    distance = np.r_[0.0, np.cumsum((u[1:] + u[:-1]) * (DT / 2))]
    pred = np.zeros(len(u) - 1)
    arrival = None
    for stop in range(1, len(u)):
        feasible = np.flatnonzero(distance[stop] - distance[:stop] >= meters)
        if feasible.size:
            pred[stop - 1] = source[feasible[-1]] - baseline
            if arrival is None:
                arrival = stop * DT / 3600.0
    return pred, arrival


def design(event, d):
    a = event.data
    base = a["down"][0]
    observed = a["down"][1:] - base
    source = a["up"]
    full = d["to_gauge_m"]
    u, v = a["un"], a["us"]
    estimates = {"hold": np.zeros_like(observed), "immediate": source[1:] - base}
    arrivals = {}
    for rule, speed, dist in [
        ("fixed", np.full_like(u, 0.4 * FT), full),
        ("north", u, full),
        ("south", v, full),
        ("mean", 0.5 * (u + v), full),
        ("shorter", u, d["to_121_m"]),
        ("longer", u, 1.25 * full),
    ]:
        estimates[rule], arrivals[rule] = travel(speed, source, base, dist)
    return observed, estimates, arrivals


def fit(sample):
    """One bounded common fraction for each rule. Each tidal event has equal weight."""
    factors = {}
    for rule in RULES:
        xy = sum(float(np.mean(observed * x[rule])) for observed, x, _ in sample)
        xx = sum(float(np.mean(x[rule] ** 2)) for _, x, _ in sample)
        factors[rule] = {
            "identified": bool(xx > 0 and rule != "hold"),
            "fraction": float(min(1.0, max(0.0, xy / xx))) if xx > 0 else 0.0,
            "sum_xx": xx,
        }
    return factors


def loss_table(comparisons, sample, factors):
    output = []
    for event, (obs, x, arrivals) in zip(comparisons, sample, strict=True):
        row = {
            "window": event.period,
            "day": event.day,
            "first_quarter": event.first,
            "pairs": len(obs),
            "final_measured_shift": float(obs[-1]),
        }
        for rule in RULES:
            error = factors[rule]["fraction"] * x[rule] - obs
            row[rule + "_mse"] = float(np.mean(error**2))
            row[rule + "_bias"] = float(np.mean(error))
            if rule in arrivals:
                row[rule + "_hours"] = arrivals[rule]
        output.append(row)
    return output


def score(rows, tag):
    if not rows:
        return []
    results = []
    for rule in RULES:
        value = np.array([r[rule + "_mse"] for r in rows])
        north = np.array([r["north_mse"] for r in rows])
        hold = np.array([r["hold_mse"] for r in rows])
        hours = [r[rule + "_hours"] for r in rows if r.get(rule + "_hours") is not None]
        results.append(
            {
                "window": tag,
                "clock": rule,
                "events": len(rows),
                "pairs": sum(r["pairs"] for r in rows),
                "rms": round(float(np.sqrt(value.mean())), 5),
                "bias": round(float(np.mean([r[rule + "_bias"] for r in rows])), 5),
                "wins_over_hold": int((value < hold).sum()),
                "ties_with_hold": int((value == hold).sum()),
                "wins_over_north": int((value < north).sum()),
                "ties_with_north": int((value == north).sum()),
                "arrival_events": len(hours)
                if rule not in ("hold", "immediate")
                else None,
                "median_h": float(np.median(hours)) if hours else None,
            }
        )
    return results


def bootstrap(test):
    """Stratify by later window. Resample nonoverlapping 2-day blocks within each."""
    if not test:
        return {}
    rng = np.random.default_rng(232121)
    loss = np.array([[r[key + "_mse"] for key in RULES] for r in test])
    weights = np.zeros((2000, len(test)))
    for period in WINDOWS[2:]:
        tally = rng.multinomial(7, np.full(7, 1 / 7), size=2000)
        for i, r in enumerate(test):
            if r["window"] == period:
                weights[:, i] = tally[:, r["day"] // 2]
    weights = weights[weights.sum(axis=1) > 0]
    rms = np.sqrt(weights @ loss / weights.sum(axis=1)[:, None])
    intervals = np.quantile(
        rms - rms[:, [RULES.index("north")]], (0.025, 0.5, 0.975), axis=0
    )
    return {
        key: [round(float(n), 5) for n in intervals[:, i]]
        for i, key in enumerate(RULES)
    }


def verdict(scores, fit_data, tests):
    scored = {(row["clock"], row["window"]): row for row in scores}
    enough = bool(
        tests
        and len(tests) >= 20
        and fit_data["north"]["identified"]
        and scored["north", "later"]["arrival_events"] >= 10
    )

    def wins(controls):
        return all(
            ("north", day) in scored
            and scored["north", day]["rms"] < scored[key, day]["rms"]
            for day in WINDOWS[2:]
            for key in controls
        )

    ci = bootstrap(tests)
    timing = bool(
        enough
        and wins(("hold", "immediate", "fixed"))
        and ci["hold"][0] > 0
        and ci["fixed"][0] > 0
    )
    return {
        "sufficient": enough,
        "timing_pass": timing,
        "lane_pass": timing and wins(("south", "mean")),
        "rmse_rule_minus_north_95": ci,
    }


def study(archive, geom, output, orientation=1):
    if orientation not in (-1, 1):
        raise ValueError("Unexpected orientation")
    lengths = route_length(geom)
    meta = json.loads((ROOT / "sources.json").read_bytes())
    audit = {}
    earlier, later = [], []
    for j, period in enumerate(WINDOWS):
        if period not in meta:
            audit[period] = {"missing": True}
            continue
        readings, stats = load_window(archive / (period + ".rdb"), period, meta[period])
        for key in ("un", "us"):
            readings[key] *= orientation
        chosen, support = events(period, readings)
        stats["selection"] = support
        audit[period] = stats
        (earlier if j < 2 else later).extend(chosen)
    first = [design(e, lengths) for e in earlier]
    coefficients = fit(first)
    last = [design(e, lengths) for e in later]
    rows = loss_table(earlier, first, coefficients)
    tests = loss_table(later, last, coefficients)
    scores = []
    for day in WINDOWS:
        scores.extend(score([r for r in rows + tests if r["window"] == day], day))
    scores.extend(score(rows, "earlier"))
    scores.extend(score(tests, "later"))
    state = {
        "native_sign_selected": orientation,
        "source_geometry": GEO,
        "lengths": lengths,
        "coverage": audit,
        "coefficients": coefficients,
        "selection": verdict(scores, coefficients, tests),
    }
    output.mkdir(exist_ok=False)
    (output / "summary.json").write_text(
        json.dumps(state, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf8",
    )
    for filename, table in [("comparison.csv", scores), ("events.csv", rows + tests)]:
        if not table:
            continue
        with (output / filename).open("x", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
            w.writeheader()
            for row in table:
                w.writerow(
                    {
                        k: round(v, 6) if isinstance(v, float) else v
                        for k, v in row.items()
                    }
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "geom", "output"):
        p.add_argument(arg, type=Path)
    study(**vars(p.parse_args()))
