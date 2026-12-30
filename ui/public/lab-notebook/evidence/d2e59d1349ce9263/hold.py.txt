"""Only use readings demonstrably fetched by the relevant issue."""

from pathlib import Path
from statistics import fmean
from collections import defaultdict
import json
import sys
import sqlite3
from truth import FIELDS, RANGE, points, values, score, CFG
from availability import HERE, ROOT, ISSUES, stamp
from fdmr_runner import delta
from fdmr_adapters import noaa_weather


def db(path):
    conn = sqlite3.connect(
        Path(path).resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    )
    conn.execute("pragma query_only=on")
    return conn


def held(conn, cfg, field, t0):
    snapshots = {}
    support = {}
    for site in cfg:
        alias = site.get("nws", site.get("ndbc"))
        rows = {}
        eligible = {}
        for source in ("ghcnh", "nws", "ndbc"):
            if source not in site:
                continue
            q = conn.execute(
                """SELECT s.unit,o.t,o.value,o.fetched_at FROM series s JOIN obs o ON o.series_id=s.id
                             WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<=?
                             AND o.value IS NOT NULL ORDER BY o.t""",
                (source, site[source], field, t0 - 5400, t0),
            )
            for unit, t, v, fetched in q:
                assert unit == noaa_weather.UNITS[field]
                if not RANGE[field][0] <= v <= RANGE[field][1]:
                    continue
                rows[t] = (t, v, fetched)
                if fetched and 0 < fetched <= t0:
                    eligible[t] = rows[t]
        support[alias] = dict(
            within_90_minutes=len(rows),
            as_of=len(eligible),
            unconfirmed_or_late=len(rows) - len(eligible),
            receipt=stamp(json.dumps(rows, sort_keys=True).encode()),
        )
        if eligible:
            snapshots[alias] = eligible[max(eligible)][1]
            support[alias]["age_seconds"] = t0 - max(eligible)
    return snapshots, support


def main():
    start = db(sys.argv[2])
    ref = db(sys.argv[3])
    sites = delta.load(CFG)["temperature"]["stations"]
    frozen = (ROOT / "driver.json").read_bytes()
    assert (
        stamp(frozen)
        == json.loads((HERE / "driver.json").read_bytes())["driver_sha256"]
    )
    driver = json.loads(frozen)
    output = {}
    together = defaultdict(list)
    for origin in ISSUES:
        tag = origin.strftime("%m-%d")
        t0 = int(origin.timestamp())
        cycle = driver[tag]["cycle"]
        results = {}
        for field in FIELDS:
            baseline, status = held(start, sites, field, t0)
            rows = []
            if len(baseline) >= 2:
                verification = {
                    s.get("nws", s.get("ndbc")): values(
                        ref, s, field, t0, t0 + 336 * 3600
                    )
                    for s in sites
                }
                for point in driver[tag]["points"]:
                    if (point["t"] - cycle) % 21600:
                        continue
                    seen = {
                        k: fmean(near)
                        for k in baseline
                        if (near := points(verification[k], point["t"]))
                    }
                    if len(seen) >= 2:
                        y = fmean(seen.values())
                        rows.append((point[field], fmean(baseline[k] for k in seen), y))
            together[field].extend(rows)
            results[field] = dict(
                stations=len(baseline),
                source=status,
                n=len(rows),
                held=score([(b, y) for _, b, y in rows]),
                gfs=score([(f, y) for f, _, y in rows]),
            )
        print(tag, [(k, v["stations"], v["n"]) for k, v in results.items()])
        output[tag] = results
    start.close()
    ref.close()
    pooled = {
        k: dict(
            held=score([(b, y) for _, b, y in rows]),
            gfs=score([(f, y) for f, _, y in rows]),
        )
        for k, rows in together.items()
    }
    print(pooled)
    (HERE / "hold.json").write_text(
        json.dumps(dict(issues=output, pooled=pooled), indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
