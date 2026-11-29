"""SMAP Level 4 root-zone wetness percentile over the held-out test's
catchments through their storms, for holdout.py --smap (needs an Earthdata
login token, ~/.config/fdmr/earthdata-token, as the runner's SMAP fetch does).

    python -I tools/validation/virtual_gauges/smap_at_storms.py OUT.csv [--every 2]

Writes catchment, date, percentile: SMAP's `sm_rootzone_pctl` (ref:smap_l4)
averaged over the catchment's cells as fdmr_adapters.smap averages any area,
for the period nearest 12:00 UTC on every `--every`th day from ten days
before each storm to its end (the storms as holdout.py finds them).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from calendar import timegm
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "python"))
import holdout  # noqa: E402
from fdmr_adapters.smap import SmapAdapter  # noqa: E402
from fdmr_store import Store  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--every", type=int, default=2)
    args = ap.parse_args()
    import tomllib

    cfg = {g["id"]: g for g in tomllib.loads((HERE / "catchments.toml").read_text(encoding="utf-8"))["gauge"]}
    built = json.loads((HERE / "catchments.json").read_text(encoding="utf-8"))["catchments"]
    done = set()
    if args.out.exists():
        done = {(r[0], r[1]) for r in csv.reader(args.out.open(encoding="utf-8")) if r and r[0] != "catchment"}
    new = not args.out.exists()
    with args.out.open("a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["catchment", "date", "percentile"])
        for key, c in built.items():
            area = {"site": key, "points": c["points"], "radius_m": 1500.0, "nearest": True}
            days = set()
            for e in holdout.storms(holdout.usgs_daily(cfg[key]["usgs_site"])):
                d = e[0] - dt.timedelta(days=holdout.SPIN_UP_DAYS)
                while d <= e[-1]:
                    if d >= dt.date(2015, 4, 1):  # SMAP Level 4 begins 31 March 2015
                        days.add(d)
                    d += dt.timedelta(days=args.every)
            for d in sorted(days):
                if (key, d.isoformat()) in done:
                    continue
                store = Store()
                t = timegm((d.year, d.month, d.day, 12, 0, 0))
                try:
                    SmapAdapter(store).fetch([area], t - 5400, t + 5400, per_run=1)
                except Exception as ex:  # noqa: BLE001
                    print(f"{key} {d}: {ex}", file=sys.stderr)
                    continue
                vs = store.values("smap", key, "soil_moisture_rootzone_percentile", t - 6 * 3600, t + 6 * 3600)
                if vs:
                    w.writerow([key, d.isoformat(), round(vs[-1].value, 1)])
                    fh.flush()
                    print(f"{key} {d} {vs[-1].value:.0f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
