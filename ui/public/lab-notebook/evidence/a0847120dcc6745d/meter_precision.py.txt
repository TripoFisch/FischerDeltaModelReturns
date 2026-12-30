"""Measure distinguishable changes and component switching in a separate farm record."""

from itertools import product, pairwise
import sys
import math
from outlet_sources import METERS, ARCHIVE, sha, read, emit, DAY
from water_balance import records

sys.path.insert(0, str(METERS))
from meters import read as meter_read, regular

TOL = 0.02
CASES = ("point", "fixed", "independent", "clock", "combined")


def data():
    old = read(METERS / "verified.json")
    for field, ext in [("scripts", ""), ("products", ".json")]:
        for name, h in old[field].items():
            assert sha(METERS / (name + ext)) == h
    groups, audit = meter_read(ARCHIVE.parent / "hopehistory")
    assert audit["span_days"] == 496 and audit["intervals"] == 66
    assert len(groups) == 1 and all(a.finish == b.start for a, b in pairwise(groups[0]))
    return groups, audit


def rate(row):
    return row.total / (DAY * row.days)


def sign(v):
    return 1 if v > 0 else -1 if v < 0 else 0


def boundaries(a, b):
    if not (a.finish == b.start and min(a.days, b.days) > 1):
        raise ValueError("Contiguous intervals longer than one day required")
    qa, qb = rate(a), rate(b)
    east = (b.east / b.days - a.east / a.days) / DAY
    west = (b.west / b.days - a.west / a.days) / DAY
    delta = qb - qa
    assert abs(east + west - delta) < 1.0e-12
    m = TOL * (abs(east) + abs(west))
    un = TOL * (qa + qb)

    def edge(direction, err):
        return (
            b.total * (1.0 + err * direction) / (b.days - direction)
            - a.total * (1.0 - err * direction) / (a.days + direction)
        ) / DAY

    lohi = {
        "point": (delta, delta),
        "fixed": (delta - m, delta + m),
        "independent": (delta - un, delta + un),
        "clock": (edge(-1, 0), edge(1, 0)),
        "combined": (edge(-1, TOL), edge(1, TOL)),
    }
    endpoints = []
    for dt0, dt1, dt2, sa, sb in product(
        (-0.5, 0.5), (-0.5, 0.5), (-0.5, 0.5), (-TOL, TOL), (-TOL, TOL)
    ):
        endpoints.append(
            (
                b.total * (1 + sb) / (b.days + dt2 - dt1)
                - a.total * (1 + sa) / (a.days + dt1 - dt0)
            )
            / DAY
        )
    assert (
        abs(min(endpoints) - lohi["combined"][0]) < 1.0e-12
        and abs(max(endpoints) - lohi["combined"][1]) < 1.0e-12
    )
    fixed = [east * (1 + e) + west * (1 + w) for e, w in product((-TOL, TOL), repeat=2)]
    assert (
        abs(min(fixed) - lohi["fixed"][0]) < 1e-12
        and abs(max(fixed) - lohi["fixed"][1]) < 1e-12
    )
    switch = int(b.east > 0) - int(a.east > 0)
    robust = {k: 1 if lo > 0 else -1 if hi < 0 else 0 for k, (lo, hi) in lohi.items()}
    assert all(v in (0, sign(delta)) for v in robust.values())
    return dict(
        season="winter" if b.finish.month in (11, 12, 1, 2, 3) else "warm",
        switch=switch,
        east=east,
        west=west,
        opposed=(east * west < 0.0),
        cancelled_m3s=min(abs(east), abs(west)) if east * west < 0 else 0.0,
        date=str(b.finish),
        point=delta,
        lohi=lohi,
        signs=robust,
    )


def summarise(groups):
    changes = [[boundaries(a, b) for a, b in pairwise(part)] for part in groups]
    result = {}
    for season in ["all", "warm", "winter"]:
        rows = [
            item
            for part in changes
            for item in part
            if season == "all" or item["season"] == season
        ]
        triples = [
            (x, y)
            for part in changes
            for x, y in pairwise(part)
            if season == "all" or y["season"] == season
        ]
        counts = {}
        for case in CASES:
            robust = [r for r in rows if r["signs"][case]]
            turns = [
                (x, y) for x, y in triples if x["signs"][case] * y["signs"][case] < 0
            ]
            counts[case] = dict(
                distinct=len(robust),
                turns=len(turns),
                unchanged_east_activity_turns=sum(
                    not a["switch"] and not b["switch"] for a, b in turns
                ),
                east_switch_agrees=sum(
                    r["signs"][case] * r["switch"] > 0 for r in rows
                ),
                east_switch_opposes=sum(
                    r["signs"][case] * r["switch"] < 0 for r in rows
                ),
                east_switch_hidden=sum(
                    bool(r["switch"]) and not r["signs"][case] for r in rows
                ),
            )
        result[season] = dict(
            transitions=len(rows),
            triples=len(triples),
            switches=sum(bool(r["switch"]) for r in rows),
            opposed=sum(r["opposed"] for r in rows),
            largest_component_cancellation_m3s=max(r["cancelled_m3s"] for r in rows),
            changes=counts,
        )
    return result


def run():
    groups, audit = data()
    typical = regular(groups)
    result = dict(
        source=sha(METERS / "verified.json"),
        volume_source=audit["source_sha256"],
        intervals=audit["intervals"],
        days=audit["span_days"],
        all=summarise(groups),
        regular=summarise(typical),
    )
    assert result["all"]["all"]["transitions"] == 65
    conditional = []
    for phase in (0, 1):
        for a, b in pairwise(records()[phase::2]):
            x, y = a["net_loss_m3s"], b["net_loss_m3s"]
            ratio = abs(x - y) / (x + y)
            assert math.isclose(max(x, y) * (1.0 - ratio), min(x, y) * (1.0 + ratio))
            conditional.append(
                dict(phase=phase, shared=a["b"], equal_relative_limit=ratio)
            )
    result.update(
        hypothetical_direct_rate_precision=conditional,
        meaning="To distinguish two positive interval means under independent symmetric relative errors, the relative bound must be strictly below this limit. This is not a measurement uncertainty for New Hope.",
    )
    emit(result, "precision")
    print(result["all"]["all"])
    print(result["regular"]["all"])
    print(conditional)


if __name__ == "__main__":
    run()
