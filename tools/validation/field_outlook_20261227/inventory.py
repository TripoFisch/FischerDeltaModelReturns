"""Read-only inventory of habitat outputs, actual flow assumptions and field data."""

from collections import Counter, defaultdict
from contextlib import closing
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sqlite3


REGIONS = ("sf-bay-delta", "columbia", "puget-sound", "ny-harbor", "rhine-meuse",
           "bosporus", "mississippi-atchafalaya", "humboldt-bay", "venice-lagoon")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def output(root, slug):
    # Resolve exactly once so that a rotation cannot mix forecasts.
    published = (root / "publish" / slug / "current").resolve(strict=True)
    base = published / "versions/ours" if slug == "sf-bay-delta" else published
    meta = base / "index.json"
    info = json.loads(meta.read_bytes())
    assert info["region"] == slug
    result = dict(issue=published.name, version=info.get("model_version"),
                  origin=info["now"], index_sha256=sha(meta), reaches={}, species={})
    for r in info["reaches"]:
        assumptions = []
        for a in r.get("assumptions", []):
            if isinstance(a, dict) and any(k in a.get("input", "").lower() for k in
                                           ("discharge", "flow", "release", "temperature", "rain", "weather")):
                assumptions.append({k: a.get(k) for k in ("input", "how", "last_reading")})
        days = r.get("time", info.get("time", {})).get("days", [])
        result["reaches"][r["id"]] = dict(
            kind=r.get("kind"), quality=r.get("quality_fields", []),
            last_day=days[-1] if days else None, assumptions=assumptions)
    path = base / "fishing.json"
    if not path.exists():
        result["calendar_days"] = 0
        return result
    raw = json.loads(path.read_bytes())
    result["fishing_sha256"] = sha(path)
    result["calendar_days"] = len(raw["days"])
    result["dates"] = raw["days"]
    assert raw["now"] == info["now"]
    for key, species in raw["species"].items():
        rule = raw["rules"][key]
        target = species["kind"] == "target"
        need = [name for name in ("salinity", "temperature") if name + "_bands" in rule]
        if not target:
            need = ["temperature"] + (["salinity"] if "salinity_psu" in rule else [])
        counts = {}
        for name in rule["reaches"]:
            values = [day["reaches"].get(name) for day in species["days"]]
            # An empty protected-species list is a computed zero. No list means no field.
            present = sum(row is not None for row in values)
            scored = sum(any(v is not None and math.isfinite(v) for v in row)
                         for row in values if row is not None) if target else None
            positive = sum(any(v is not None and v > 0 for v in row)
                           for row in values if row is not None) if target else None
            counts[name] = dict(reported_days=present, scored_days=scored, positive_days=positive)
        result["species"][key] = dict(kind=species["kind"], required=need, reaches=counts,
            scored_days=sum(day["best_score"] is not None for day in species["days"]) if target else None,
            positive_days=sum((day["best_score"] or 0) > 0 for day in species["days"]) if target else None)
    return result


def survey(path):
    by_year = defaultdict(Counter)
    positions = Counter()
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            stamp = row["time_utc"]
            if row["reach"] != "delta" or not "2015-01-01" <= stamp[:10] < "2024-12-01":
                continue
            tally = by_year[stamp[:4]]
            tally["rows"] += 1
            for key in ("temperature_c", "salinity_psu"):
                if row[key] and math.isfinite(float(row[key])):
                    tally[key] += 1
                    if key == "temperature_c":
                        positions[row["position"]] += 1
    return dict(source_sha256=sha(path), delta_window=by_year, temperature_by_position=positions)


def inventory(root, observations):
    report = dict(regions={slug: output(root, slug) for slug in REGIONS}, survey=survey(observations))
    with closing(sqlite3.connect((root / "store/fdmr.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
        report["parameters"] = dict(db.execute("SELECT parameter, count(*) FROM series GROUP BY parameter"))
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "observations", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    receipt = inventory(args.root, args.observations)
    with args.out.open("x", encoding="utf8") as f:
        json.dump(receipt, f, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
        f.write("\n")
    for slug, reg in receipt["regions"].items():
        targets = [s for s in reg["species"].values() if s["kind"] == "target"]
        print(slug, reg["issue"], reg["calendar_days"], "target species", len(targets),
              "scored", sum(bool(s["scored_days"]) for s in targets),
              "positive", sum(bool(s["positive_days"]) for s in targets))
    print(receipt["survey"]["temperature_by_position"])
