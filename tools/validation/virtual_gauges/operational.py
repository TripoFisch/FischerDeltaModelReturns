"""The operational National Water Model (ref:nwm), as the virtual gauges now
take it (#151), on the held-out storms its archive covers: water year 2026
(from 1 October 2025), when Dry Creek near Galt, the Mokelumne's own virtual
catchment, was gauged again.

    python -I tools/validation/virtual_gauges/operational.py [--cache DIR] [--every 6]

For each storm of holdout.py's catchments since `--since`: the model's
analysis (analysis_assim, tm00) at the catchment's outlet flowline every
`--every` hours from 72 hours before the storm to its end, read from NOAA's
archive on Google Cloud (gs://national-water-model, public) a range at a
time: the file's metadata and its one flow chunk (about 2.6 MB of each 13 MB
file). Its storm part (above its own least of the 72 hours before,
runoff.storm_part) over the storm's days against the gauge's storm water, as
holdout.py measures it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import sys
import tomllib
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import holdout  # noqa: E402
from holdout import NWM_BASE_H, row, storm_water, storms, summary, usgs_daily  # noqa: E402
from fdmr_plugins.river_routing import runoff  # noqa: E402

GCS = "https://storage.googleapis.com/national-water-model/nwm.{d:%Y%m%d}/analysis_assim/nwm.t{h:02d}z.analysis_assim.channel_rt.tm00.conus.nc"


class RangeFile(io.RawIOBase):
    """A remote file read by HTTP ranges, in blocks, for h5py."""

    def __init__(self, url: str, block: int = 1 << 18) -> None:
        self.url, self.pos, self.block, self.cache = url, 0, block, {}
        head = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=120)
        self.size = int(head.headers["Content-Length"])

    def seekable(self) -> bool:
        return True

    def readable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, off: int, whence: int = 0) -> int:
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def _block(self, i: int) -> bytes:
        if i not in self.cache:
            a = i * self.block
            b = min(self.size, a + self.block) - 1
            req = urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{b}"})
            self.cache[i] = urllib.request.urlopen(req, timeout=120).read()
        return self.cache[i]

    def readinto(self, buf) -> int:
        n = min(len(buf), self.size - self.pos)
        if n <= 0:
            return 0
        out = bytearray()
        while len(out) < n:
            p = self.pos + len(out)
            out += self._block(p // self.block)[p % self.block: p % self.block + n - len(out)]
        buf[:n] = out
        self.pos += n
        return n


def flows_at(t: dt.datetime, comids: list[int]) -> dict[int, list[float | None]] | None:
    """The analysis's flow (m3/s) at each flowline at hour t, and its nudge
    (what the analysis added to bring the flow toward an assimilated gauge),
    cached."""
    f = holdout.CACHE / "nwm_op2" / f"{t:%Y%m%d%H}.json"
    if f.exists():
        got = json.loads(f.read_text(encoding="utf-8"))
        if got.get("missing"):
            return None
        if all(str(c) in got for c in comids):
            return {int(k): v for k, v in got.items()}
    import h5py

    try:
        rf = RangeFile(GCS.format(d=t, h=t.hour))
    except Exception as e:  # noqa: BLE001
        print(f"  {t}: {e}", file=sys.stderr)
        if getattr(e, "code", None) == 404:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"missing": True}), encoding="utf-8")
        return None
    with h5py.File(rf, "r") as h:
        ids = h["feature_id"][:]
        sf, nd = h["streamflow"], h["nudge"]
        scale = float(sf.attrs.get("scale_factor", [0.01])[0])
        nscale = float(nd.attrs.get("scale_factor", [0.01])[0])
        flow, nudge = sf[:], nd[:]
    rf.close()
    where = {int(v): i for i, v in enumerate(ids) if int(v) in set(comids)}

    def at(c: int) -> list[float | None]:
        if c not in where or flow[where[c]] <= -999000:
            return [None, None]
        i = where[c]
        return [float(flow[i]) * scale, float(nudge[i]) * nscale if nudge[i] > -999000 else 0.0]

    got = {str(c): at(c) for c in comids}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(got), encoding="utf-8")
    return {int(k): v for k, v in got.items()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=holdout.CACHE)
    ap.add_argument("--every", type=int, default=6)
    ap.add_argument("--since", default="2025-10-01")
    args = ap.parse_args()
    holdout.CACHE = args.cache
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = {g["id"]: g for g in tomllib.loads((HERE / "catchments.toml").read_text(encoding="utf-8"))["gauge"]}
    built = json.loads((HERE / "catchments.json").read_text(encoding="utf-8"))["catchments"]
    comids = sorted(int(c["outlet_comid"]) for c in built.values())
    since = dt.date.fromisoformat(args.since)
    jobs = []
    for key, c in built.items():
        q = usgs_daily(cfg[key]["usgs_site"])
        for e in storms(q) if len(q) >= 60 else []:
            if e[0] >= since:
                jobs.append((key, c, q, e))
    hours = set()
    for _, _, _, e in jobs:
        t0 = dt.datetime(e[0].year, e[0].month, e[0].day, 8) - dt.timedelta(hours=NWM_BASE_H)
        t1 = dt.datetime(e[-1].year, e[-1].month, e[-1].day, 8) + dt.timedelta(hours=24)
        t = t0 - dt.timedelta(hours=t0.hour % args.every)
        while t <= t1:
            hours.add(t)
            t += dt.timedelta(hours=args.every)
    print(f"{len(jobs)} storms, {len(hours)} analysis hours", file=sys.stderr, flush=True)
    with ThreadPoolExecutor(8) as ex:
        got = dict(zip(sorted(hours), ex.map(lambda t: flows_at(t, comids), sorted(hours))))
    by: dict[str, list[tuple[float, float]]] = {}
    by_own: dict[str, list[tuple[float, float]]] = {}
    lines = []
    for key, c, q, e in jobs:
        meas = storm_water(q, e)
        if not meas or meas <= 0:
            continue
        t0 = dt.datetime(e[0].year, e[0].month, e[0].day, 8)
        t1 = dt.datetime(e[-1].year, e[-1].month, e[-1].day, 8) + dt.timedelta(hours=24)
        ts = sorted(t for t in hours if t0 - dt.timedelta(hours=NWM_BASE_H) <= t <= t1)
        pairs = [(got.get(t) or {}).get(int(c["outlet_comid"])) or [None, None] for t in ts]
        if sum(p[0] is not None for p in pairs) < 0.9 * len(pairs):
            continue

        def water_of(vals: list[float | None]) -> float:
            part = runoff.storm_part(vals, NWM_BASE_H // args.every)
            return sum(v for t, v in zip(ts, part) if v is not None and t >= t0) * args.every * 3600

        water = water_of([p[0] for p in pairs])
        own = water_of([None if p[0] is None else max(0.0, p[0] - (p[1] or 0.0)) for p in pairs])  # less the nudge
        by.setdefault(key, []).append((water, meas))
        by_own.setdefault(key, []).append((own, meas))
        lines.append(f"| {cfg[key]['name'].split(' (')[0]} | {e[1]:%d %b %Y} | {meas / 1e6:.2f} | {water / 1e6:.2f} | {own / 1e6:.2f} |")
    closer = lambda p: f"{sum(1 for a, b in p if abs(a - b) < b) / len(p):.0%}"  # noqa: E731
    for title, table in (("As the analysis gives it (nudged toward the gauges it assimilates)", by),
                         ("Less its nudge: the model's own flow, as at an ungauged creek", by_own)):
        print(f"\n{title}\n")
        print("| Catchment | Storms | Over measured, median | Within ×2 | Median error | Nearer than leaving it out |")
        print("| --- | --- | --- | --- | --- | --- |")
        for key, p in table.items():
            print(row([cfg[key]["name"], *summary(p), closer(p)]))
        allp = [x for p in table.values() for x in p]
        if allp:
            print(row(["All", *summary(allp), closer(allp)]))
    print("\n| Catchment | Storm | Measured (hm³) | NWM storm part (hm³) | Less its nudge (hm³) |\n| --- | --- | --- | --- | --- |")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
