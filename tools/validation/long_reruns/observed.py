"""The gauges' record for the long reruns (#132): every station in plan.toml
over every chunk's days, from USGS (ref:usgs_waterdata) and CDEC (ref:cdec),
through the runner's own adapters (fdmr_adapters.usgs, fdmr_adapters.cdec:
SI units, UTC, CDEC's impossible readings screened), into a store of its own
(an SQLite file, fdmr_store.Store), never the runner's.

Resumable: each (station, chunk) fetched is recorded in fetched.json beside
the store, and is not asked again (unless --refetch). A fetch that fails is
logged and the rest go on; the exit status is then 1, and running again asks
only for what is missing. Network only, light: it can run anywhere with the
repository's python/ on the path (it needs no DSM2).

usage:
  python tools/validation/long_reruns/observed.py STORE.sqlite [--only wy2017,...] [--refetch] [--plan FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "python"))

from rerun import DAY, PLAN, load_plan, midnight  # noqa: E402


def gauges(plan: dict) -> list[dict]:
    """Each (source, site, parameter) once, with the duration to ask CDEC for."""
    seen, out = set(), []
    for st in plan["station"]:
        k = (st["source"], st["site"], st["parameter"])
        if k not in seen:
            seen.add(k)
            out.append({"source": st["source"], "site": st["site"], "parameter": st["parameter"], "duration": st.get("duration", "E")})
    return out


def key(g: dict, chunk: dict) -> str:
    return f"{g['source']}:{g['site']}:{g['parameter']}:{chunk['name']}"


def iso(t: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def fetch_one(adapters: dict, g: dict, a: int, b: int) -> int:
    if g["source"] == "usgs":
        return adapters["usgs"].fetch_values(g["site"], g["parameter"], f"{iso(a)}/{iso(b)}")
    if g["source"] == "cdec":
        return adapters["cdec"].fetch_values(g["site"], g["parameter"], a, b, g["duration"])
    raise ValueError(f"no adapter for {g['source']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("store")
    ap.add_argument("--plan", default=str(PLAN))
    ap.add_argument("--only", default="", help="chunk names, comma separated (default: every chunk)")
    ap.add_argument("--refetch", action="store_true")
    a = ap.parse_args(argv)
    from fdmr_adapters.cdec import CdecAdapter
    from fdmr_adapters.usgs import UsgsAdapter
    from fdmr_store import Store

    plan = load_plan(Path(a.plan))
    only = [x for x in a.only.split(",") if x]
    chunks = [c for c in plan["chunk"] if not only or c["name"] in only]
    path = Path(a.store)
    path.parent.mkdir(parents=True, exist_ok=True)
    store = Store(path)
    adapters = {"usgs": UsgsAdapter(store), "cdec": CdecAdapter(store)}
    log = path.with_name("fetched.json")
    fetched = json.loads(log.read_text(encoding="utf-8")) if log.exists() else {}
    failed = 0
    for chunk in chunks:
        a0, b0 = midnight(chunk["from"]) - DAY, midnight(chunk["to"]) + DAY
        for g in gauges(plan):
            k = key(g, chunk)
            if k in fetched and not a.refetch:
                continue
            t = time.time()
            try:
                n = fetch_one(adapters, g, a0, b0)
            except Exception as e:  # a gauge with no record then, a refused request: logged, the rest go on
                print(f"{k}: FAILED: {e}", flush=True)
                failed += 1
                continue
            fetched[k] = {"values": n, "fetched": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())}
            log.write_text(json.dumps(fetched, indent=0, sort_keys=True), encoding="utf-8")
            print(f"{k}: {n} values, {time.time() - t:.0f} s", flush=True)
    store.close()
    if failed:
        print(f"{failed} fetch(es) failed; run again to retry them", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
