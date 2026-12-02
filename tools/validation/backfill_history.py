"""Backfill the store with years of each ledger check point's record (#132),
so the ledger can score the forecasts against climatology
(fdmr_runner.ledger.climatology, by_lead_day's `skill_vs_climatology`): the
store keeps only what the cycles have fetched since November 2026.

For each check point in a region's ledger (its `points` table), the gauge's
daily values for the `--years` before the store's own first value there:
USGS's daily means (fdmr_adapters.usgs fetch_daily, as the cycles fetch a
daily gauge), CDEC's daily sensor, or its hourly where it has no daily
(fdmr_adapters.cdec). Written in the adapters' own small batches, so a cycle
writing to the store beside it is never held up for long. A point from any
other source (NOAA's) or scored through a relation (a turbidity gauge scored
as SSC) is left out, and said so.

Resumable: each gauge done is recorded in DONE (a JSON file); running again
asks only for the rest. A fetch that fails is logged and the rest go on; the
exit status is then 1.

usage (on the runner, as fdmr, from a checkout's python/ on the path):
  python tools/validation/backfill_history.py LEDGER.sqlite STORE.sqlite DONE.json [--years 15] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "python"))

DAY = 86_400
YEAR = 365 * DAY


def gauges(ledger_path: Path) -> list[tuple[str, str, str, str | None]]:
    """Each (source, site, parameter, why not) once, from the ledger's points."""
    db = sqlite3.connect(f"file:{ledger_path}?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT DISTINCT source, site, parameter, relation FROM points ORDER BY source, site, parameter").fetchall()
    finally:
        db.close()
    from fdmr_adapters.cdec import SENSORS
    from fdmr_adapters.usgs import PARAMETERS

    out = []
    for source, site, parameter, relation in rows:
        why = None
        if relation:
            why = "scored through a relation"
        elif source == "usgs" and parameter not in PARAMETERS:
            why = f"USGS has no {parameter}"
        elif source == "cdec" and parameter not in SENSORS:
            why = f"CDEC has no {parameter}"
        elif source not in ("usgs", "cdec"):
            why = f"no history adapter for {source}"
        out.append((source, site, parameter, why))
    return out


def first_held(store, source: str, site: str, parameter: str, now: int) -> int:
    rows = store.daily_means(source, site, parameter, 0, now + DAY)
    return rows[0][0] if rows else now


def backfill(store, source: str, site: str, parameter: str, a: int, b: int) -> int:
    from fdmr_adapters.cdec import CdecAdapter
    from fdmr_adapters.usgs import UsgsAdapter

    if source == "usgs":
        iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))  # noqa: E731
        return UsgsAdapter(store).fetch_daily(site, parameter, f"{iso(a)}/{iso(b)}")
    c = CdecAdapter(store)
    n = c.fetch_values(site, parameter, a, b, "D")
    return n or c.fetch_values(site, parameter, a, b, "H")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger", type=Path)
    ap.add_argument("store", type=Path)
    ap.add_argument("done", type=Path)
    ap.add_argument("--years", type=int, default=15)
    ap.add_argument("--dry-run", action="store_true", help="list what would be fetched")
    a = ap.parse_args(argv)
    from fdmr_store import Store

    store = Store(a.store)
    done = json.loads(a.done.read_text(encoding="utf-8")) if a.done.exists() else {}
    now, failed = int(time.time()), 0
    for source, site, parameter, why in gauges(a.ledger):
        key = f"{source}:{site}:{parameter}"
        if why:
            print(f"{key}: left out: {why}", flush=True)
            continue
        if key in done:
            continue
        b = first_held(store, source, site, parameter, now)
        t0 = now - a.years * YEAR
        if b <= t0:
            print(f"{key}: already holds {a.years} years", flush=True)
            continue
        if a.dry_run:
            print(f"{key}: would fetch {time.strftime('%Y-%m-%d', time.gmtime(t0))} to {time.strftime('%Y-%m-%d', time.gmtime(b))}")
            continue
        t = time.time()
        try:
            n = backfill(store, source, site, parameter, t0, b)
        except Exception as e:  # a gauge with no history, a refused request: logged, the rest go on
            print(f"{key}: FAILED: {e}", flush=True)
            failed += 1
            continue
        done[key] = {"values": n, "from": time.strftime("%Y-%m-%d", time.gmtime(t0)),
                     "to": time.strftime("%Y-%m-%d", time.gmtime(b)), "fetched": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())}
        a.done.write_text(json.dumps(done, indent=0, sort_keys=True), encoding="utf-8")
        print(f"{key}: {n} values, {time.time() - t:.0f} s", flush=True)
    store.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
