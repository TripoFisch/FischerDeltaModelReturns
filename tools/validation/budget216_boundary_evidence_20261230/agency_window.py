"""Read only agency clocks and named archive metadata for the freshwater test."""

from __future__ import annotations

import hashlib
import json
import sys
import tarfile
import tomllib
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from source_case import (
    HORIZON,
    HOUR,
    REGION,
    connect,
    epoch,
    issues,
    output,
    source_keys,
)

BYPASS = Path(__file__).resolve().parents[1] / "river_operations"
DATA = BYPASS / "results" / "20261204-bypass-observations.tar.gz"
CHECKSUM = "91df0aad39cdc009854e5d4f1229ace63003f4b7bd08ee72e3dca60499c6cd5f"
EXTRA = ("CDR", "RCS", "FWB", "FRE")


def points():
    cfg = tomllib.loads((REGION / "region.toml").read_text())
    sites = source_keys()
    return {
        r["site"]: r["forecast"]["point"]
        for r in cfg["gauges"]
        if r.get("forecast", {}).get("source") == "cnrfc" and r["site"] in sites
    }


def issue_stamp(q):
    if len(q) != 10 or not q.isdigit():
        raise ValueError("Unknown issue clock")
    return int(datetime.strptime(q, "%Y%m%d%H").replace(tzinfo=UTC).timestamp())


def forecast_support(rows, start):
    stamps = [(t, issue_stamp(qualifier), ingested) for t, qualifier, ingested in rows]
    if any(t % HOUR or not start < t <= start + HORIZON * HOUR for t, _, _ in stamps):
        raise ValueError("Forecast outside supported hours")
    if not stamps:
        return {"rows": 0, "available": 0}
    eligible = [v for v in stamps if v[1] <= start]
    best = max((v[1] for v in eligible), default=None)
    return {
        "rows": len(stamps),
        "earliest_issue": epoch(min(z[1] for z in stamps)),
        "issues": len({v[1] for v in stamps}),
        "uses_after_target": sum(v[1] >= v[0] for v in stamps),
        "at_or_before_issue": len(eligible),
        "matched_issue": None if best is None else epoch(best),
        "available": sum(v[1] == best for v in eligible),
        "received_by_issue": sum(v[1] == best and v[2] <= start for v in eligible),
    }


def query(db, source, site, issue):
    return list(
        db.execute(
            "SELECT o.t, o.qualifier, o.fetched_at FROM obs o JOIN series s ON o.series_id=s.id WHERE s.source=? AND s.site=? AND s.parameter=? AND s.unit=? AND o.t>? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",
            (source, site, "discharge", "m3/s", issue, issue + HORIZON * HOUR),
        )
    )


def timing(archive):
    rows = {}
    gauges = points()
    with closing(connect(archive)) as db:
        for day, start in issues().items():
            rows[day] = {
                "agency": {
                    p: forecast_support(query(db, "cnrfc", p, start), start)
                    for p in gauges.values()
                },
                "boundary": {s: len(query(db, "cdec", s, start)) for s in EXTRA},
            }
    return rows


def inspect():
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != CHECKSUM:
        raise ValueError("Unexpected source archive")
    with tarfile.open(DATA) as tar:
        meta = json.load(tar.extractfile("observations/manifest.json"))
        evidence = {}
        for site in EXTRA:
            found = [v for v in meta if v["logical_name"] == "november:" + site]
            if len(found) != 1 or "error" in found[0]:
                raise ValueError("Missing source")
            evidence[site] = found[0]["sha256"]
    windows = json.loads((BYPASS / "bypass_plan.json").read_bytes())["windows_utc"]
    a, b = [
        int(datetime.fromisoformat(t).timestamp())
        for t in windows["independent_november"]
    ]
    return {
        "archive_sha256": CHECKSUM,
        "response_sha256": evidence,
        "from": epoch(a),
        "until": epoch(b),
        "overlap_hours": {
            d: max(0, min(b, t + HORIZON * HOUR) - max(a, t)) / HOUR
            for d, t in issues().items()
        },
    }


if __name__ == "__main__":
    baseline = timing(Path(sys.argv[1]))
    alternative = timing(Path(sys.argv[2]))
    data = {
        "gauges": points(),
        "operating": baseline,
        "reference": alternative,
        "bypass": inspect(),
    }
    output(data, sys.argv[3])
    print("clock comparison", baseline == alternative, data["bypass"]["overlap_hours"])
    for day, z in baseline.items():
        print(
            day,
            z["boundary"],
            Counter(
                (r["rows"], r["available"], r.get("earliest_issue"))
                for r in z["agency"].values()
            ),
        )
