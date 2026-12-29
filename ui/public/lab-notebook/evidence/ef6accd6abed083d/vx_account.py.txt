"""Signed, component and alternative estimates in the original cubic feet per second."""

import math
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal

import numpy as np
from id_sources import by

from vx_match import UNITS, Q, links, measurements, numeric
from vx_sources import save

RULES = ("signed", "absolute", "largest", "mean", "first", "last")


def resolution(v):
    # Independent rounding intervals. Printed digits are not instrument accuracy.
    unit = Decimal(10) ** v.as_tuple().exponent
    coarser = Decimal(10) ** (v.adjusted() - 2) if v else unit
    return unit / 2, max(unit, coarser) / 2


def components(rows):
    assert all(r.props["channel_flow_unit"] in UNITS[Q] for r in rows)
    x = [numeric(r.props["channel_flow"]) for r in rows]
    assert all(z is not None for z in x)
    return x


def predicted(x, k):
    single = None
    if k == "first":
        single = x[0]
    elif k == "last":
        single = x[-1]
    elif k == "largest":
        single = max(x, key=abs)
    if single is not None:
        return (single, *resolution(single))
    total = sum(map(abs, x)) if k == "absolute" else sum(x)
    scale = len(x) if k == "mean" else 1
    a, b = zip(*(resolution(v) for v in x), strict=True)
    return total / scale, sum(a) / scale, sum(b) / scale


def score(x, reading, k):
    q = reading.value
    c, a, b = predicted(x, k)
    d, e = resolution(q)
    error = abs(q - c)
    relative = error / max(Decimal(1), abs(q))
    return {
        "flow": float(c),
        "difference": float(c - q),
        "absolute": float(error),
        "relative": float(relative),
        "exact": error == 0,
        "half_range": float(a + d),
        "overlap": error <= a + d,
        "three_digits": error <= b + e,
        "within1": relative <= Decimal(".01"),
        "within5": relative <= Decimal(".05"),
    }


def station_data(g, v, field, duplicate):
    x = components(v)
    item = {
        "site": g[0],
        "visit": g[1],
        "number": g[2],
        "time": datetime.fromtimestamp(g[3], UTC).isoformat(),
        "flows": [str(q) for q in x],
        "opposed": min(x) < 0 < max(x),
        "count": len(v),
        "repeat_visit": duplicate,
        "type": sorted({r.v.method for r in v}),
        "instrument": sorted({r.v.instrument for r in v}),
        "multiple_offsets": len({(r.v.offset, r.v.direction) for r in v}) > 1,
    }
    if field is not None:
        item.update(
            field=str(field.value),
            rating=str(field.props.get("measurement_rated", "unknown")),
            quality=str(field.props.get("approval_status", "unknown")),
            scores={k: score(x, field, k) for k in RULES},
        )
    return item


def groups():
    m = measurements()
    fields = links(Q)
    count = Counter(g[:2] for g in m)
    return {
        g: station_data(g, v, fields.get(g), count[g[:2]] > 1) for g, v in m.items()
    }


def totals(rows, k):
    values = [r["scores"][k] for r in rows if "scores" in r]
    if not values:
        return {"n": 0}
    out = {
        "n": len(values),
        "zero": sum(float(r["field"]) == 0 for r in rows if "scores" in r),
    }
    for name in ("exact", "overlap", "three_digits", "within1", "within5"):
        out[name] = sum(x[name] for x in values)
    for name in ("absolute", "relative"):
        a = np.asarray([x[name] for x in values])
        out[name] = {"mean": a.mean(), "median": np.median(a), "maximum": a.max()}
    return out


def summary(rows):
    points = [r for r in rows if "scores" in r]
    stations = by(points, lambda r: r["site"])
    out = {"attempts": len(rows), "matched": len(points)}
    for k in RULES:
        rates = {s: totals(v, k) for s, v in stations.items()}
        values = [r["relative"]["mean"] for r in rates.values()]
        out[k] = {
            "pooled": totals(rows, k),
            "stations": rates,
            "equal": np.mean(values) if values else None,
            "omit": {
                s: np.mean(
                    [x["relative"]["mean"] for site, x in rates.items() if site != s]
                )
                if len(values) > 1
                else None
                for s in rates
            },
        }
    return out


def signed_controls(rows):
    def group(f):
        return {k: totals(v, "signed") for k, v in by(rows, f).items()}

    return {
        "all": totals(rows, "signed"),
        **{
            k: group(lambda r, kind=k: key(r, kind))
            for k in (
                "site",
                "instrument",
                "type",
                "rating",
                "quality",
                "repeat_visit",
                "multiple_offsets",
            )
        },
    }


def key(row, item):
    v = row.get(item, "unknown")
    return ", ".join(v) if isinstance(v, list) else str(v)


def opposing(_g, rows, detail):
    x = components(rows)
    assert min(x) < 0 < max(x)
    data = {
        "components": detail,
        "positive_cfs": float(sum(v for v in x if v > 0)),
        "negative_cfs": float(sum(v for v in x if v < 0)),
        "directions": [
            {
                "name": r.channel,
                "feature": r.id,
                "offset_m": r.v.offset,
                "location_direction": r.v.direction,
                "raw_velocity": r.props.get("channel_velocity"),
                "q_m3s": r.m.flow,
                "area_m2": r.m.area,
                "velocity_ms": r.m.velocity,
            }
            for r in rows
        ],
    }

    def flux(v):
        total = math.fsum(r.m.flow for r in v)
        gross = math.fsum(abs(r.m.flow) for r in v)
        results = {"signed_m3s": total, "gross_m3s": gross}
        if all(r.m.area and r.m.area > 0 for r in v):
            a = math.fsum(r.m.area for r in v)
            results.update(area_m2=a, net_over_area=total / a)
            if all(r.m.velocity is not None for r in v):
                results.update(
                    velocity_area_sum=math.fsum(r.m.area * r.m.velocity for r in v),
                    weighted_speed=math.fsum(r.m.area * r.m.velocity for r in v) / a,
                    momentum_per_density=math.fsum(
                        r.m.area * r.m.velocity**2 for r in v
                    ),
                    signed_momentum_per_density=math.fsum(
                        r.m.area * r.m.velocity * abs(r.m.velocity) for r in v
                    ),
                    mean_only=total**2 / a,
                )
        return results

    a = flux(rows)
    assert a == flux(rows[::-1])
    data["flux_if_colocated"] = a
    return data


def main():
    facts = groups()
    all_rows = list(facts.values())
    multi = [r for r in all_rows if r["count"] > 1]
    singles = [r for r in all_rows if r["count"] == 1]
    assert len(multi) == 21 and len(singles) == 2015
    held = [r for r in multi if not r["opposed"]]
    controls = {
        "single": signed_controls(singles),
        "joint": signed_controls(multi),
        "single_summary": summary(singles)["signed"],
    }
    save("precision", controls)
    results = {
        "records": multi,
        "all": summary(multi),
        "without_opposed": summary(held),
    }
    save("components", results)
    counterflow = [
        opposing(g, measurements()[g], r) for g, r in facts.items() if r["opposed"]
    ]
    save("opposed", counterflow)
    print(len(counterflow), controls["joint"]["all"], controls["single"]["all"])


if __name__ == "__main__":
    main()
