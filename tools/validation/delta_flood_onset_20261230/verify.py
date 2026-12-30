"""No-network replay with composition, identity, precision and mass guards."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import bounded
import development
import numpy as np
import overflow
import paired
import precision
import rating
import simultaneous
import waterline
from development import D, epoch, event, save
from discharge import rows
from fetch import digest


def identity(cache):
    s = rows(cache, "sections")
    f = {event(v): v for v in rows(cache, "flow")}
    pairs = [parts for parts in simultaneous.channels(cache).values() if len(parts) > 1]
    assert len(pairs) == 7
    assert len({epoch(v["time"]) for v in s}) == 69
    assert len({v["field_visit_id"] for v in s}) == 66
    count = 0
    for parts in pairs:
        flow = f[event(parts[0])]
        check = simultaneous.safe_pair
        a = check(parts, flow)
        assert a is not None and a == check(parts[::-1], flow)
        assert abs(a["area"] * a["velocity"] - a["flow"]) < 1e-9
        for change in (
            {"channel_name": "unknown"},
            {"channel_width": ""},
            {"channel_area_unit": "ft"},
            {"channel_flow": "-1"},
            {"id": parts[0]["id"]},
            {"field_visit_id": ""},
            {"measurement_number": "different"},
            {"time": "1985-01-01"},
            {"monitoring_location_id": "other"},
        ):
            invalid = deepcopy(parts)
            invalid[1].update(change)
            assert check(invalid, flow) is None
            count += 1
        assert check(parts + parts[:1], flow) is None
        assert check(parts, None) is None
        assert check(parts, {**flow, "value": "1"}) is None
        assert check(parts, {**flow, "approval_status": "Provisional"}) is None
        count += 4
    return count


def replay(cache, out):
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert out.is_dir() and not out.resolve().is_relative_to(D.parents[2])
    rejected = identity(cache)
    for fn in (
        development.run,
        simultaneous.replay,
        paired.replay,
        precision.analyze,
        bounded.replay,
        overflow.run,
        waterline.assess,
        rating.run,
    ):
        fn(cache, out)
    products = (
        "inputs",
        "onset",
        "collision",
        "paired",
        "precision",
        "bounded",
        "division",
        "waterline",
        "rating",
    )
    for f in products:
        assert digest(out / (f + ".json")) == digest(D / (f + ".json")), f
    records = paired.combined(cache)
    data = json.loads((out / "bounded.json").read_bytes())
    checks = 0
    for n, row in data["predictions"].items():
        yr = row["season"]
        params = data["folds"][str(yr)]
        assert all(bounded.season(records[i]) != yr for i in params["training"])
        for method, (w, a, u) in row["predictions"].items():
            assert min(w, a, u) > 0 and abs(records[n]["flow"] - a * u) < 1.0e-7
            if method in ("pooled", "raw", "cubic", "cap"):
                assert w <= params["width_limit"] + 1e-7
            checks += 1
    contents = json.loads((out / "division.json").read_bytes())
    splits = 0
    for group, v in contents.items():
        for i, r in v["rows"].items():
            ids = v["folds"][r["fold"]]["training"]
            assert i not in ids
            if group == "annual":
                assert all(
                    bounded.season(records[n]) != bounded.season(records[i])
                    for n in ids
                )
            else:
                assert all(
                    records[n]["rating"] == "Poor" or records[n]["components"] == 1
                    for n in ids
                )
            for m, s, h in r["predicted"].values():
                assert m >= 0 and s >= 0 and abs(m + s - r["flow"]) < 1.0e-7
                splits += 1
    for cubic in [False, True]:
        fn = bounded.curve([(1, 4), (2, 9), (2, 4), (3, 2), (4, 8)], True, cubic)
        y = [fn(q) for q in np.geomspace(0.01, 1.0e4, 250)]
        assert np.all(np.diff(y) > -1e-10) and np.isclose(y[-1], 8.0)
    result = {
        "rejected": rejected,
        "geometry": checks,
        "balances": splits,
        "repeated": len(products),
        "sha256": {
            p.name: digest(p)
            for p in sorted(D.iterdir())
            if p.suffix in (".py", ".json") and p.name != "verified.json"
        },
    }
    if (D / "verified.json").exists():
        assert json.loads((D / "verified.json").read_bytes()) == result
    save(out, "verified.json", result)
    print(rejected, checks, splits, len(products))


if __name__ == "__main__":
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
