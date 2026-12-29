"""Station, visit and clock only. Never join two records by their measured values."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import lru_cache

from id_sources import by, groups

from vx_records import field_rows
from vx_sources import channel_rows, save

Q = "00060"
Z = "00065"
UNITS = {Q: {"ft^3/s", "ft3/s"}, Z: {"ft"}}


def numeric(x):
    if x is None or isinstance(x, bool):
        return None
    try:
        y = Decimal(str(x))
    except InvalidOperation:
        return None
    return y if y.is_finite() else None


@dataclass(frozen=True)
class Reading:
    site: str
    visit_id: str
    id: str
    code: str
    measurement: str
    t: float
    unit: str
    value: Decimal | None
    props: dict

    @property
    def visit(self):
        return self.site, self.visit_id

    @property
    def reason(self):
        if not self.id:
            return "missing feature id"
        if not self.visit_id:
            return "missing visit"
        if self.value is None:
            return "missing value"
        if self.unit not in UNITS.get(self.code, set()):
            return "other unit"
        return "ok"


def field(feature):
    p = feature["properties"]
    station = p["monitoring_location_id"]
    assert station.startswith("USGS-")
    ident = feature.get("id") or ""
    assert not p.get("id") or ident == p["id"]
    t = datetime.fromisoformat(p["time"])
    assert t.tzinfo
    return Reading(
        station[5:],
        p.get("field_visit_id") or "",
        ident,
        str(p.get("parameter_code") or ""),
        str(p.get("measurement_number") or ""),
        t.timestamp(),
        str(p.get("unit_of_measure") or "").strip(),
        numeric(p.get("value")),
        p,
    )


@lru_cache
def reports():
    return [field(f) for f in field_rows()]


@lru_cache
def measurements():
    rows = channel_rows()
    for r in rows:
        assert r.t == datetime.fromisoformat(r.props["time"]).timestamp()
    return groups(rows, "joint")


def status(g, candidates, others, maximum):
    if not g[1] or not g[2]:
        return "missing identity", None
    if not candidates:
        return "no field visit", None
    t = g[3]
    delta = min(abs(f.t - t) for f in candidates)
    if delta > maximum:
        return "outside time", None
    nearest = [f for f in candidates if abs(f.t - t) == delta]
    if len(nearest) != 1:
        return "field tie", None
    r = nearest[0]
    back = min(abs(u[3] - r.t) for u in others)
    if back < delta:
        return "closer measurement", None
    if sum(abs(u[3] - r.t) == back for u in others) != 1:
        return "channel tie", None
    if r.measurement and r.measurement != g[2]:
        return "number mismatch", None
    if r.reason != "ok":
        return r.reason, None
    return "linked", r


@lru_cache
def matched(code, maximum=0):
    assert code in UNITS and maximum in (0, 900, 3600)
    fields = groups([r for r in reports() if r.code == code], "visit")
    visits = by(measurements(), lambda v: v[:2])
    result = {}
    for visit, rows in visits.items():
        for g in rows:
            result[g] = status(g, fields.get(visit, []), rows, maximum)
    ids = [r.id for _, r in result.values() if r is not None]
    assert len(set(ids)) == len(ids)
    return result


def links(code):
    return {g: r for g, (_, r) in matched(code).items() if r is not None}


def describe(rows):
    report = {
        "n": len(rows),
        "sites": len({r.site for r in rows}),
        "features": len({r.id for r in rows if r.id}),
        "visits": len({r.visit for r in rows if r.visit_id}),
        "parameters": dict(Counter(r.code for r in rows)),
    }
    for code in {Q: 0, Z: 0}:
        section = [r for r in rows if r.code == code]
        report[code] = {
            "n": len(section),
            "units": dict(Counter(r.unit for r in section)),
            "eligibility": dict(Counter(r.reason for r in section)),
            "visits": dict(
                Counter(str(len(v)) for v in groups(section, "visit").values())
            ),
            "types": dict(
                Counter(type(r.props.get("value")).__name__ for r in section)
            ),
        }
        for k in (
            "approval_status",
            "measurement_rated",
            "qualifier",
            "qualifiers",
            "method_id",
            "measuring_agency",
            "time_zone_abbreviation",
            "sublocation_identifier",
        ):
            if any(k in r.props for r in section):
                report[code][k] = dict(Counter(str(r.props.get(k)) for r in section))
        versions = sorted(
            r.props["last_modified"] for r in section if r.props.get("last_modified")
        )
        report[code]["modifications"] = {
            "n": len(versions),
            "first": versions[:1],
            "last": versions[-1:],
        }
    return report


def matching():
    m = measurements()
    rows = reports()
    output = {
        "channel_groups": len(m),
        "archive": describe(rows),
        "stations": {k: describe(v) for k, v in sorted(groups(rows, "site").items())},
    }
    for code in (Q, Z):
        output[code] = {}
        for sec in (0, 900, 3600):
            points = matched(code, sec)
            linked = {g: r for g, (_, r) in points.items() if r is not None}
            result = {
                "groups": dict(Counter(v[0] for v in points.values())),
                "multiple": dict(Counter(points[g][0] for g in m if len(m[g]) > 1)),
                "lags": dict(Counter(str(r.t - g[3]) for g, r in linked.items())),
                "stations": dict(Counter(g[0] for g in linked)),
            }
            output[code][str(sec)] = result
            print(code, sec, result["groups"], result["multiple"])
    intersection = set(links(Q)) & set(links(Z))
    output["both"] = {
        "n": len(intersection),
        "multichannel": sum(len(m[g]) > 1 for g in intersection),
    }
    save("matching", output)


if __name__ == "__main__":
    matching()
