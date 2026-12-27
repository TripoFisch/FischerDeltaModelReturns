"""Inspect the first qualifying current issues. No model runs or observations."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

REGIONS = ("sf-bay-delta", "columbia", "puget-sound", "ny-harbor", "rhine-meuse",
           "bosporus", "mississippi-atchafalaya", "humboldt-bay", "venice-lagoon")
LIMITS = {"bosporus": (1.0, 38.5), "humboldt-bay": (1.0, 33.4), "mississippi-atchafalaya": (0.1, 34.0)}
RELEASE = "cbefe667bea525a1cdcd551303cfdfd1941287a6"


def raw(path):
    value = path.read_bytes()
    return json.loads(value), hashlib.sha256(value).hexdigest()


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scores(table):
    tally = Counter()
    bad = []
    for key, sp in table["species"].items():
        assert [d["date"] for d in sp["days"]] == table["days"]
        for day in sp["days"]:
            advisory = day.get("bite_advisory") or {}
            zones = day.get("legal_zones") or {}
            state = advisory.get("bite_state")
            score = advisory.get("bite_score")
            if sp["kind"] == "protected":
                kind = "protected"
                ok = score is None
            elif day["closed"] or (zones and not any(z["targeting_allowed"] for z in zones.values())):
                kind = "closed"
                ok = state == "closed_season" and score == 0
            elif day["best_score"] is None:
                kind = "missing"
                ok = "bite_score" in advisory and score is None and state == "habitat_unavailable"
            else:
                kind = "positive" if day["best_score"] else "zero"
                ok = isinstance(score, (float, int)) and math.isfinite(score) and state not in (
                    "closed_season", "habitat_unavailable", None
                )
            tally[kind] += 1
            if not ok:
                bad.append([key, day["date"], kind, state, score])
    return {"days": table["days"], "counts": dict(tally), "mismatches": bad}


def stats(values):
    keep = [v for v in values if math.isfinite(v)]
    return dict(total=len(values), valid=len(keep), low=min(keep, default=None),
                median=statistics.median(keep) if keep else None, high=max(keep, default=None))


def salt_ok(name, sample):
    low, high = LIMITS[name]
    return (sample["valid"] == sample["total"] > 0 and sample["unit"] == "psu"
            and sample["low"] >= -0.0001 and low < sample["high"] <= high + 0.0001)


def salinity(folder, now, name):
    import fdmr_py

    day = datetime.fromtimestamp(now, timezone.utc).date().isoformat()
    file = folder / "tidal" / f"{day}.quality.fdf"
    kind, _, cells, _, steps, start, dt, fields = fdmr_py.read_field_file(str(file))
    assert kind == "tidal:quality" and 0 <= now - start < steps * dt
    index = (now - start) // dt
    (unit, values), = [(u, v) for k, u, v in fields if k == "salinity"]
    sample = stats(list(map(float, values[index * cells:(index + 1) * cells])))
    assert sample["total"] == cells
    sample.update(file=file.name, hash=fingerprint(file), time=start + dt * index, unit=unit)
    sample["ok"] = salt_ok(name, sample)
    return sample


def runoff(folder, now, reach):
    import fdmr_py

    geometry, geo_hash = raw(folder / "geometry/tidal.json")
    nodes = [n["name"] for n in geometry["nodes"]]
    assert nodes.count("halic-head") == 1
    node = nodes.index("halic-head")
    files, pairs = {}, {}
    end = now + 2 * 86400
    for ordinal in range(now // 86400, end // 86400 + 1):
        day = datetime.fromtimestamp(ordinal * 86400, timezone.utc).date().isoformat()
        file = folder / "tidal" / f"{day}.nodes.fdf"
        if not file.exists():
            continue
        kind, _, cells, _, steps, start, dt, fields = fdmr_py.read_field_file(str(file))
        assert kind == "tidal:nodes" and cells >= len(nodes)
        files[file.name] = fingerprint(file)
        values, = [v for k, u, v in fields if k == "inflow" and u == "m3/s"]
        for index in range(steps):
            t = start + dt * index
            if now < t <= end:
                assert t not in pairs
                pairs[t] = float(values[index * cells + node])
    notes = [item["how"] for item in reach.get("assumptions", []) if "eyupsultan_halic" in item.get("how", "")]
    grid = sorted(pairs) == list(range(now + 900, end + 1, 900))
    metrics = stats(list(pairs.values()))
    ok = grid and metrics["valid"] == 192 and metrics["low"] > 0 and any(
        "modelled rainfall and runoff" in note for note in notes
    )
    return dict(**metrics, ok=ok, grid=grid, notes=notes, unit="m3/s", files=files, geometry=geo_hash)


def capture(folder, name, desired):
    cycle = (folder / name / "current").resolve(strict=True)
    active = cycle / "versions/ours" if name == "sf-bay-delta" else cycle
    index, digest = raw(active / "index.json")
    assert index["region"] == name
    actual = index["model_version"]
    result = dict(cycle=cycle.name, issue=index["now"], index=digest, version=actual,
                  expected={key: desired[key] for key in ("code", "region")})
    result["new"] = all(actual.get(k) == v for k, v in result["expected"].items())
    if not result["new"]:
        return result
    if name in LIMITS:
        reach = next(x for x in index["reaches"] if x["id"] == "tidal")
        now = datetime.fromisoformat(reach.get("now", index["now"]))
        assert now.tzinfo is not None
        t = int(now.timestamp())
        result["tidal_now"] = t
        result["salt"] = salinity(active, t, name)
        if name == "bosporus":
            result["runoff"] = runoff(active, t, reach)
    if index.get("fishing"):
        assert index["fishing"] == "fishing.json"
        report, report_hash = raw(active / "fishing.json")
        assert report["now"] == index["now"] and report["generated_for_cycle"] in (index["cycle"], index["now"])
        result["habitat"] = dict(**scores(report), sha256=report_hash)
    return result


def inspect(model, publish_dir, selected):
    from fdmr_runner.publish import model_version

    assert (model / ".deployed").read_text().strip() == RELEASE
    assert set(selected) <= set(REGIONS)
    results = {}
    for region in selected:
        results[region] = capture(publish_dir, region, model_version(model / "regions" / region, None))
    return {"time": datetime.now(timezone.utc).isoformat(), "release": RELEASE, "regions": results}


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] or REGIONS), allow_nan=False))
