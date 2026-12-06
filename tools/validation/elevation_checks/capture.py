"""Read-only compact snapshot of the frozen elevation panel on the runner."""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import sqlite3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--plan", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    plan_bytes = args.plan.read_bytes()
    plan = json.loads(plan_bytes)
    start, end = [int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()) for s in plan["window_utc"]]
    sites = {s for region in plan["regions"].values() for key in ("gauges", "satellite_reaches") for s in region.get(key, [])}
    db = sqlite3.connect((args.data / "store/fdmr.sqlite").as_uri() + "?mode=ro", uri=True)
    db.execute("BEGIN")
    series = []
    for sid, source, site, parameter, unit in db.execute("SELECT id,source,site,parameter,unit FROM series ORDER BY source,site,parameter"):
        if site not in sites or parameter not in {"water_level", "gage_height", "datum", "width", "wse", "slope"}:
            continue
        lo, hi = (0, 2**62) if parameter == "datum" else (start, end)
        rows = list(db.execute("SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t>=? AND t<? ORDER BY t", (sid, lo, hi)))
        series.append(dict(source=source, site=site, parameter=parameter, unit=unit, rows=rows))
    db.rollback()
    db.close()
    published = {}
    for region in plan["regions"]:
        current = args.data / "publish" / region / "current"
        index = current / "index.json"
        if not index.exists():
            published[region] = {"error": "no current index"}
            continue
        raw = index.read_bytes()
        doc = json.loads(raw)
        published[region] = {"resolved_cycle": str(current.resolve()), "index_sha256": hashlib.sha256(raw).hexdigest(),
            "reaches": [{k: r[k] for k in ("id", "kind", "station_checks", "swot", "swot_checks", "now", "run", "assumptions") if k in r}
                        for r in doc.get("reaches", [])]}
        geos = {}
        for name in ("river", "maas", "tidal"):
            path = current / "geometry" / f"{name}.json"
            if path.exists():
                b = path.read_bytes()
                geos[name] = {"sha256": hashlib.sha256(b).hexdigest(), "data": json.loads(b)}
        published[region]["geometry"] = geos
    result = {"captured_at_utc": datetime.now(UTC).isoformat(), "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
              "scope": "Current retained observation versions, not an as-issued archive. Read transaction; production unmodified.",
              "series": series, "published": published}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(args.out), "bytes": args.out.stat().st_size,
                      "sha256": hashlib.sha256(args.out.read_bytes()).hexdigest(),
                      "series": len(series), "rows": sum(len(s["rows"]) for s in series)}))


if __name__ == "__main__":
    main()
