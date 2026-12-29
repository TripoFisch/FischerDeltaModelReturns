"""Opt-in immutable evidence grouping. Never write to a production database."""

from collections import Counter, defaultdict
from copy import deepcopy
from datetime import UTC, datetime
from random import Random

from id_sources import checksum, stable

from vx_sources import channel_rows, raw, read, save


def field_rows():
    info = read("sources")
    return [
        f for site, r in info["available"].items() for f in raw(site, r)["features"]
    ]


def timestamp(value):
    if not value:
        return None
    d = datetime.fromisoformat(value)
    if not d.tzinfo:
        return None
    return d.astimezone(UTC).isoformat()


def identify(source, body):
    """Only the stable source identifier keys revisions. Keep every body."""
    assert source in ("channel", "field")
    p = body.get("properties") or {}
    key = body.get("id")
    if not key or (p.get("id") is not None and key != p["id"]):
        return None
    place = p.get("monitoring_location_id")
    t = timestamp(p.get("time"))
    visit = p.get("field_visit_id")
    version = timestamp(p.get("last_modified"))
    kind = p.get("parameter_code") if source == "field" else p.get("measurement_number")
    unit = p.get("unit_of_measure") if source == "field" else p.get("channel_flow_unit")
    if not (place and visit and t and kind and unit):
        return None
    # Measurement number alone cannot identify one component of a discharge.
    # Source collection + feature ID prevents a collision across collections.
    return (source, key), (place, visit, str(kind), t), version


def replay(rows):
    store = defaultdict(dict)
    missing = set()
    for kind, f in rows:
        body = stable(f)
        digest = checksum(body.encode())
        identity = identify(kind, f)
        if identity is None:
            missing.add((kind, digest))
            continue
        key, place, revision = identity
        store[key][digest] = (place, revision, body)
    selected = []
    blocked = []
    archive = []
    for key, versions in sorted(store.items()):
        archive.append((key, sorted(versions)))
        facts = {v[0] for v in versions.values()}
        dates = [v[1] for v in versions.values()]
        if len(facts) != 1:
            blocked.append((key, "identity changed"))
            continue
        if len(dates) > 1 and None in dates:
            blocked.append((key, "unknown revision"))
            continue
        # ISO times here share UTC. Normalize before comparing fractional seconds.
        ordered = [datetime.fromisoformat(d) if d else None for d in dates]
        if len(set(ordered)) != len(ordered):
            blocked.append((key, "conflicting versions"))
            continue
        chosen = max(
            versions,
            key=lambda k: (
                datetime.fromisoformat(versions[k][1]) if versions[k][1] else 0
            ),
        )
        selected.append((key, chosen))
    return {
        "records": len(store),
        "bodies": sum(map(len, store.values())),
        "active": len(selected),
        "incomplete": len(missing),
        "blocked": dict(Counter(x[1] for x in blocked)),
        "all": checksum(stable([archive, sorted(missing)]).encode()),
        "selected": checksum(stable(selected).encode()),
    }


def permutations(rows):
    assert rows
    initial = replay(rows)
    tmp = list(rows)
    Random(491).shuffle(tmp)
    overlap = [v for i in range(0, len(rows), 131) for v in rows[i : i + 167]]
    for alt in (rows[::-1], tmp, overlap, rows + rows):
        assert initial == replay(alt)
    return {"received": len(rows), "pages": len(overlap), **initial}


def synthetic():
    def make(site="first", date="2023-02-01T12:15:00Z", q="10", uid="id-a"):
        return (
            "channel",
            {
                "id": uid,
                "properties": {
                    "id": uid,
                    "monitoring_location_id": site,
                    "field_visit_id": "v",
                    "time": "2023-01-01T00:00:00Z",
                    "last_modified": date,
                    "measurement_number": "7",
                    "channel_flow_unit": "ft^3/s",
                    "channel_flow": q,
                },
            },
        )

    first = make()
    later = make(date="2023-02-01T04:15:00.001-08:00", q="11")
    second = make(uid="id-b")
    a = permutations([first, first, later, second])
    assert a["bodies"] == 3 and a["active"] == 2
    assert a["selected"] == replay([later, second])["selected"]
    equal = make(date="2023-02-01T04:15:00-08:00", q="12")
    b = permutations([first, equal])
    assert b["blocked"] == {"conflicting versions": 1}
    c = permutations([first, make(site="second")])
    assert c["blocked"] == {"identity changed": 1}
    d = permutations([first, make(date=None)])
    assert d["blocked"] == {"unknown revision": 1}
    gaps = []
    for k in list(first[1]["properties"]):
        if k in ("last_modified", "id", "channel_flow"):
            continue
        f = deepcopy(first)
        f[1]["properties"].pop(k)
        gaps.append(f)
    f = deepcopy(first)
    f[1]["id"] = "wrong"
    e = permutations(gaps + [f])
    assert e["incomplete"] == len(gaps) + 1
    return {
        "successive": a,
        "conflict": b,
        "relocated": c,
        "unversioned": d,
        "missing": e,
    }


def main():
    a = [("channel", f.original) for f in channel_rows()]
    b = [("field", f) for f in field_rows()]
    rows = {
        "channel": permutations(a),
        "field": permutations(b) if b else None,
        "joined": permutations(a + b),
        "synthetic": synthetic(),
    }
    save("records", rows)
    print(rows["channel"], rows["field"])


if __name__ == "__main__":
    main()
