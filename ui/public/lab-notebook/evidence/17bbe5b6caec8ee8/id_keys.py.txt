"""Diagnose timestamp aliases without discarding or adding a channel."""

from collections import Counter
from datetime import UTC, datetime

import numpy as np

from id_sources import archive, by, checksum, groups, rows, save, stable


def multiplicity(units):
    many = [g for g in units if len(g) > 1]
    return {
        "groups": len(units),
        "multiple": len(many),
        "multi_rows": sum(len(g) for g in many),
        "largest": max(map(len, units), default=0),
        "sizes": Counter(map(len, units)),
        "same_time": sum(len({r.t for r in g}) == 1 for g in many),
        "mixed_times": sum(len({r.t for r in g}) > 1 for g in many),
        "same_number": sum(len({r.v.measurement for r in g}) == 1 for g in many),
        "mixed_numbers": sum(len({r.v.measurement for r in g}) > 1 for g in many),
        "mixed_visits": sum(len({r.visit for r in g}) > 1 for g in many),
        "same_channel": sum(len({r.channel for r in g}) == 1 for g in many),
        "distinct_channels": sum(len({r.channel for r in g}) == len(g) for g in many),
        "different_offsets": sum(
            len({(r.v.direction, r.v.offset) for r in g}) > 1 for g in many
        ),
        "same_properties": sum(len({r.m for r in g}) == 1 for g in many),
        "different_properties": sum(len({r.m for r in g}) > 1 for g in many),
        "sign_change": sum(
            any(r.m.flow > 0 for r in g) and any(r.m.flow < 0 for r in g) for g in many
        ),
    }


def identity(data):
    named = {
        k: multiplicity(list(groups(data, k).values()))
        for k in ("key", "visit", "measurement", "joint")
    }
    for label, fn in [
        ("feature", lambda r: (r.site, r.id)),
        ("number", lambda r: (r.site, r.v.measurement)),
        ("named", lambda r: (*r.measurement, r.channel)),
        ("full", lambda r: (*r.joint, r.channel)),
    ]:
        named[label] = multiplicity(list(by(data, fn).values()))
    named["missing"] = {
        k: sum(not getattr(r.v, k) for r in data) for k in ("visit", "measurement")
    }
    named["missing"]["channel"] = sum(not r.channel for r in data)
    return named


def fingerprint(data):
    a = sorted((r.site, r.id, checksum(stable(r.original).encode())) for r in data)
    b = sorted(
        stable(
            [
                r.site,
                r.t,
                r.v.visit,
                r.v.measurement,
                r.channel,
                [r.m.flow, r.m.area, r.m.width, r.m.velocity],
            ]
        )
        for r in data
    )
    return [checksum(stable(v).encode()) for v in (a, b)]


def clock(data):
    out = {"fingerprint": fingerprint(data)}
    assert out["fingerprint"] == fingerprint(data[::-1])
    for name in ("visit", "measurement"):
        units = list(groups(data, name).values())
        spans = np.array(
            [(max(r.t for r in g) - min(r.t for r in g)) / 60.0 for g in units]
        )
        growing = spans[spans > 0.0]
        cross = {}
        for pattern in ("%Y-%m-%d", "%Y-%m", "%Y"):
            cross[pattern] = sum(
                len({datetime.fromtimestamp(r.t, UTC).strftime(pattern) for r in g}) > 1
                for g in units
            )
        out[name] = {
            "groups": len(units),
            "positive_span": len(growing),
            "utc_boundary": cross,
            "median_positive_minutes": np.median(growing) if len(growing) else None,
            "max_minutes": np.max(spans) if len(spans) else None,
            "mixed_sign": sum(
                any(r.m.flow > 0 for r in g) and any(r.m.flow < 0 for r in g)
                for g in units
            ),
        }
    # Adjacent readings within t minutes of a station's first member.
    # This intentionally ignores the visit id only for alias detection.
    parts = {}
    for minutes in (1, 5, 15, 60, 120):
        units = []
        for records in by(data, lambda r: r.site).values():
            for i, r in enumerate(sorted(records, key=lambda r: (r.t, r.id))):
                if i == 0 or r.t - units[-1][0].t > minutes * 60:
                    units.append([])
                units[-1].append(r)
        parts[minutes] = {
            "groups": len(units),
            "merge_measurements": sum(
                len({r.measurement for r in g}) > 1 for g in units
            ),
            "merge_visits": sum(len({r.visit for r in g}) > 1 for g in units),
            "merge_opposite": sum(
                any(r.m.flow > 0 for r in g) and any(r.m.flow < 0 for r in g)
                for g in units
            ),
        }
    out["windows"] = parts
    return out


if __name__ == "__main__":
    for title, fn in (("identity", identity), ("clocks", clock)):
        data = fn(rows())
        subset = {s: fn(g) for s, g in archive().items() if g}
        save(title, {"network": data, "sites": subset})
        if title == "identity":
            print(
                [
                    (k, v["groups"], v["multiple"])
                    for k, v in data.items()
                    if k != "missing"
                ]
            )
        else:
            print(data["visit"], data["windows"])
