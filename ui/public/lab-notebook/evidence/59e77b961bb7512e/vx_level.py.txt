"""Contemporaneous stage diagnostics. No supplied stage is called a forecast."""

import math
from collections import Counter

import numpy as np
from fdmr_adapters.units import FT
from fdmr_plugins.river_routing import channel
from id_sources import by
from sv_measure import year_of

from vx_match import Z, links, measurements
from vx_sources import save, sites

METHODS = ("native", "median", "linear", "trapezoid", "depth")
YEARS = (2023, 2024)


def survey():
    points = measurements()
    # Do not let separate components of one measurement enter a single-section fit.
    return [v[0] for v in points.values() if len(v) == 1]


def valid(r):
    return (
        r.m.area is not None
        and r.m.area > 0
        and r.m.width is not None
        and r.m.width > 0
        and r.m.flow != 0
    )


def height(r):
    return float(links(Z)[r.joint].value) * FT


def signature(r):
    if r.v.offset is None:
        return None
    if not r.v.offset:
        return (0, "at gauge")
    return r.v.offset, r.v.direction


def slope(x, y):
    d = x - x.mean()
    n = np.dot(d, d)
    return float(max(0.0, np.dot(d, y) / n)) if n > 1e-10 else 0.0


def fit(rows):
    assert all(
        year_of(r.t) <= 2022 and r.m.flow > 0 and r.joint in links(Z) for r in rows
    )
    if len({r.visit for r in rows}) < 8:
        return None
    prior = channel.fit([r.m for r in sorted(rows, key=lambda v: v.t)])
    if prior is None:
        return None
    t = np.asarray([height(r) for r in rows])
    a = np.asarray([r.m.area for r in rows])
    w = np.asarray([r.m.width for r in rows])
    if np.ptp(t) < 0.01:
        return None
    z = np.median(t)
    center = np.median(w)
    derivative = min(slope(t, w), center / max(0.01, z - t.min()))
    ref = np.median(a - center * (t - z) - 0.5 * derivative * (t - z) ** 2)
    da = slope(t, a)
    linear0 = a.mean() + da * (z - t.mean())
    median = np.median(a)
    depth0 = np.median(a / w - (t - z))
    signature_set = {signature(v) for v in rows if signature(v) is not None}

    def estimate(r):
        dz = height(r) - z
        q = abs(r.m.flow)
        area = {
            "native": prior.area(q),
            "median": median,
            "linear": linear0 + dz * da,
            "trapezoid": ref + center * dz + 0.5 * derivative * dz**2,
            "depth": center * (depth0 + dz),
        }
        if center + derivative * dz < 0:
            area["trapezoid"] = None
        return {
            k: float(v) if v is not None and np.isfinite(v) and v > 0 else None
            for k, v in area.items()
        }

    # A changing implied bed level can equally reflect a shifted survey location,
    # rapidly changing cross section or gauge datum change. It is only a screen.
    def bed_shift(r):
        return height(r) - r.m.area / r.m.width - (z - depth0)

    def point(r):
        stage = height(r)
        return {
            "site": r.site,
            "visit": r.v.visit,
            "feature": r.id,
            "year": year_of(r.t),
            "time": r.t,
            "q": r.m.flow,
            "area": r.m.area,
            "stage": stage,
            "high": stage > t.max(),
            "low": stage < t.min(),
            "offset": r.v.offset,
            "direction": r.v.direction,
            "known_offset": signature(r) in signature_set,
            "measured_velocity": r.m.velocity,
            "bed_change": bed_shift(r),
            "estimates": estimate(r),
        }

    info = {
        "observations": len(rows),
        "visits": len({r.visit for r in rows}),
        "z": z,
        "zrange": [t.min(), t.max()],
        "center_width": center,
        "slope_width": derivative,
        "linear_area": linear0,
        "slope_area": da,
        "center_depth": depth0,
        "trapezoid_area": ref,
        "median_area": median,
        "offsets": len(signature_set),
        "native_break": prior.q_break,
    }
    return info, point


def stats(rows):
    valid = [r for r in rows if all(v is not None for v in r["estimates"].values())]
    visits = by(valid, lambda x: x["visit"])
    report = {
        "rows": len(rows),
        "matched": len(valid),
        "visits": len(visits),
        "high": sum(r["high"] for r in rows),
        "low": sum(r["low"] for r in rows),
        "known_offset": sum(r["known_offset"] for r in rows),
        "shift_median": np.median([r["bed_change"] for r in rows]) if rows else None,
        "invalid": {k: sum(r["estimates"][k] is None for r in rows) for k in METHODS},
    }
    if not valid:
        return report
    for k in METHODS:

        def errors(group, method=k):
            return [math.log(r["estimates"][method] / r["area"]) for r in group]

        visit_mse = [np.mean(np.square(errors(v))) for v in visits.values()]
        velocity = [
            r["q"] / r["estimates"][k] - r["measured_velocity"]
            for r in valid
            if r["measured_velocity"] is not None
        ]
        report[k] = {
            "log_rmse": np.sqrt(np.mean(visit_mse)),
            "pooled_log_rmse": np.sqrt(np.mean(np.square(errors(valid)))),
            "velocity_n": len(velocity),
            "velocity_rmse": np.sqrt(np.mean(np.square(velocity)))
            if velocity
            else None,
            "median_relative": np.median(
                [abs(r["estimates"][k] / r["area"] - 1) for r in valid]
            ),
        }
    return report


def summarize(rows):
    per_station = {s: stats(v) for s, v in by(rows, lambda r: r["site"]).items()}
    supported = {s: v for s, v in per_station.items() if v["visits"] >= 2}
    report = {
        "sites": per_station,
        "eligible": len(supported),
        "n": sum(v["matched"] for v in supported.values()),
        "visits": sum(v["visits"] for v in supported.values()),
    }
    if not supported:
        return report
    for k in METHODS:
        x = {s: v[k]["log_rmse"] for s, v in supported.items()}
        report[k] = {
            "equal_log_rmse": np.sqrt(np.mean(np.square(list(x.values())))),
            "wins": [s for s, v in x.items() if v < supported[s]["native"]["log_rmse"]],
            "omit": {
                s: np.sqrt(np.mean([t * t for j, t in x.items() if j != s])) for s in x
            }
            if len(x) > 1
            else {},
        }
    return report


def run():
    stage = links(Z)
    rows = survey()
    station = by(rows, lambda r: r.site)
    counts = Counter(r.visit for r in rows)
    support = {}
    samples = []
    for s in sorted(sites()["supported"]):
        originals = station.get(s, [])
        ok = [v for v in originals if valid(v) and v.joint in stage]
        before = [v for v in ok if year_of(v.t) <= 2022 and v.m.flow > 0]
        later = [v for v in ok if year_of(v.t) >= 2023]
        assert not {r.visit for r in before} & {r.visit for r in later}
        negative = [r for r in originals if r.m.flow < 0]
        support[s] = {
            "single": len(originals),
            "with_height": len(ok),
            "fit": len(before),
            "distinct_early": len({v.visit for v in before}),
            "later": len(later),
            "negative": len(negative),
            "negative_later": sum(year_of(v.t) >= 2023 for v in negative),
            "linked_negative": sum(v.m.flow < 0 for v in ok),
        }
        model = fit(before)
        if model is None:
            continue
        params, point = model
        support[s]["params"] = params
        shifts = {}
        for yr in range(2017, 2025):
            active = [point(v)["bed_change"] for v in ok if year_of(v.t) == yr]
            shifts[str(yr)] = {
                "n": len(active),
                "median": np.median(active) if active else None,
            }
        support[s]["implied_bed_shift"] = shifts
        for r in ok:
            if year_of(r.t) < 2023 and r.m.flow > 0:
                continue
            samples.append({**point(r), "single_visit": counts[r.visit] == 1})
    save("level-support", support)
    for sign, label in ((1, "level"), (-1, "reverse")):
        all_rows = [r for r in samples if r["q"] * sign > 0]
        report = {"observations": all_rows}
        years = YEARS if sign > 0 else ("earlier", *YEARS)
        for y in years:
            matched = [
                r
                for r in all_rows
                if (r["year"] < 2023 if y == "earlier" else r["year"] == y)
            ]
            report[str(y)] = {
                "all": summarize(matched),
                "single": summarize([r for r in matched if r["single_visit"]]),
                "stable": summarize([r for r in matched if r["known_offset"]]),
                "high": summarize([r for r in matched if r["high"]]),
                "inside": summarize(
                    [r for r in matched if not (r["high"] or r["low"])]
                ),
            }
            result = report[str(y)]["all"]
            print(
                label,
                y,
                result["n"],
                result["eligible"],
                [round(result[k]["equal_log_rmse"], 4) for k in METHODS if k in result],
            )
        save(label, report)


if __name__ == "__main__":
    run()
