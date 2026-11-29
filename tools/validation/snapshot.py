"""A snapshot of the live checks for the validation report (#103), taken on
the model runner, where the ledger, the store and the published cycles are.

Writes one JSON file per region, committed as tools/validation/snapshots/<region>.json
and read by tools/validation_doc.py:
- `lead_days`: forecast skill by lead day, 1 to 15, from the prediction ledger
  (fdmr_runner.ledger.by_lead_day): the standard measures of the model and of
  persistence on the same pairs, and the skill against persistence;
- `ledger_groups`: the ledger's own scores by lead band (fdmr_runner.ledger.score);
- `station_checks`: the newest cycle's own checks against stations, as it
  published them (index.json, each reach's *checks and a mesh's
  quality_correction with its stations left out; overlays.json, each
  station's `checks`, the isohaline checks and `level_checks`);
- `experiments`: the published experiments (experiments/*.json), each
  station's comparison with its standard measures (run
  `python -m fdmr_runner.experiment ... --rescore` first to fill them).

With --forecasts FILE it also writes, apart, how each day's forecast of each
later day did, per check point and quantity, against persistence
(fdmr_runner.ledger.forecast_days): per-region JSON for the validation review
page (#131), to be served beside the cycles rather than committed.

usage (on the runner, from python/):
  python ../tools/validation/snapshot.py ../regions/<region> /srv/fdmr-data/store/fdmr.sqlite \\
      /srv/fdmr-data/publish/<region> ../tools/validation/snapshots/<region>.json [--days 30] \\
      [--forecasts /srv/fdmr-data/publish/<region>/validation/forecasts.json]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from fdmr_runner import ledger
from fdmr_store import Store


def reach_checks(index: dict) -> list[dict]:
    out = []
    for r in index.get("reaches", []):
        for k, v in r.items():
            if k == "checks" or k.endswith("_checks") or k == "quality_correction":
                out.append({"reach": r.get("id") or r.get("name"), "kind": k, "checks": v})
    return out


def overlay_checks(overlays: dict) -> dict:
    stations = []
    for s in overlays.get("stations", []):
        if s.get("checks"):
            stations.append({k: s.get(k) for k in ("name", "source", "site", "model_reach", "model_km")} | {"checks": s["checks"]})
    out = {"stations": stations}
    for k in ("level_checks", "isohalines"):
        if k in overlays:
            out[k] = overlays[k] if k == "level_checks" else [
                {"name": i.get("name"), "check": i.get("check")} for i in overlays[k] if isinstance(i, dict) and i.get("check")]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("region", type=Path)
    ap.add_argument("store", type=Path)
    ap.add_argument("publish", type=Path, help="the region's published folder: cycles, current, experiments/")
    ap.add_argument("out", type=Path)
    ap.add_argument("--days", type=int, default=ledger.WINDOW_DAYS)
    ap.add_argument("--forecasts", type=Path, help="also write ledger.forecast_days here (#131)")
    a = ap.parse_args()
    now = int(time.time())
    region = a.region.resolve().name
    store = Store(a.store)
    snap: dict = {"region": region, "taken": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(now)), "window_days": a.days}
    lpath = a.store.parent / "ledger" / f"{region}.sqlite"
    if lpath.exists():
        db = ledger.connect(lpath)
        try:
            snap["lead_days"] = ledger.by_lead_day(db, store, now, a.days)
            sc = ledger.score(db, store, now, a.days)
            snap["ledger_cycles"] = sc["cycles_by_kind"]
            snap["ledger_groups"] = sc["groups"]
            if a.forecasts:
                fc = ledger.forecast_days(db, store, now, a.days) | {"region": region}
                a.forecasts.parent.mkdir(parents=True, exist_ok=True)
                a.forecasts.write_text(json.dumps(fc, separators=(",", ":"), allow_nan=False), encoding="utf-8")
                print(f"wrote {a.forecasts}: {len(fc['rows'])} rows")
        finally:
            db.close()
    cur = a.publish / "current"
    if (cur / "index.json").exists():
        index = json.loads((cur / "index.json").read_text(encoding="utf-8"))
        snap["cycle"] = index.get("now")
        snap["station_checks"] = {"reaches": reach_checks(index)}
        if (cur / "overlays.json").exists():
            snap["station_checks"] |= overlay_checks(json.loads((cur / "overlays.json").read_text(encoding="utf-8")))
    exps = sorted((a.publish / "experiments").glob("*.json"))
    if exps:
        snap["experiments"] = [json.loads(f.read_text(encoding="utf-8")) for f in exps if f.stem != "index"]
        for e in snap["experiments"]:
            for s in e.get("stations", []):
                s.pop("monthly", None)  # the report needs the scores, not the series
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(snap, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    print(f"wrote {a.out}: {len(snap.get('lead_days', []))} lead-day rows, "
          f"{len(snap.get('experiments', []))} experiments")


if __name__ == "__main__":
    main()
