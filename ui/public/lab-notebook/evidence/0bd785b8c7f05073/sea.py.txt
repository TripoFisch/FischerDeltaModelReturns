"""A coastal sea's field from a z-level model on a regular grid (Copernicus
Marine, issue #148), published as a coastal-field reach.

    python -m fdmr_runner.sea REGION_DIR WORK_DIR --publish OUT_DIR [--cmems BINARY]
                              [--stop-by T] [--keep 3]

Reads REGION_DIR/sea.toml. Its model's datasets (`[datasets]`: the 3D
current, salinity and temperature, the sea level, and the static bed) are
cut to the region's `box` by Copernicus Marine's toolbox, run as a program of
its own (`--cmems`, or FDMR_CMEMS; fdmr_adapters.cmems), down to `max_depth_m`.

**Fetching.** WORK_DIR keeps every hour from `days_back` days before today to
the end of the model's forecast (its catalogue's last time). An hour is
fetched once; an hour from a day before now on is fetched again when what
holds it is older than `refresh_h` (the model's analysis replaces its
forecast, and its daily forecast its last). Hours wanted are fetched in runs
of at most `window_days` days a call, each kind in its own file
(fetched.json lists them); the newest file holding an hour is its source. No
call starts after `[budget] fetch_min` minutes or `--stop-by`; what is left
is fetched by the next run. Preserve the previous publication until all
four fields cover the common window. If a file contains all hourly timestamps
but lacks a published quantity at a wet node, mark it unusable. Retry its
uncovered hours on the next scheduled run, keeping other inputs and their
original clocks. Keep one rejected sample per component while retrying.
A new subset missing a required variable is rejected before registration.
Freshness describes a successful
check of the provider, not the issue time of a new ocean simulation.

**The grid** is the model's own, cut to the box: its explicit static
sea mask at the surface defines water, with a finite positive bed, less the `[[exclude]]` boxes (water another reach of
the region carries, so that the two do not hold it twice). It is made a
`fdmr_plugins.roms.grid.Grid` (regular, its axes east and north), and its
water a triangle mesh (`roms.mesh.build`), each node a grid point.

**Each hour's fields**, on the grid then at the mesh's nodes:
- `u`, `v`, the current east and north of the water carried: the top
  `upper_m`, or the whole depth where shallower (as the coast's ROMS reach,
  fdmr_runner.coast), the model's levels weighted by the depth each stands
  for (from halfway to the level above to halfway to the level below, cut at
  the bed), their mean;
- `level`, the sea level (`zos`, on the model's geoid);
- `temperature`, `salinity`, means over the same water;
- `temperature_top`, `u_top`, `v_top`, the top level's (the surface, for
  checks against buoys and radar).
The reach is published as the coast's (`coast.publish`): hourly day files,
the mesh's geometry with its open-sea edges, and its certainty.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import tomllib
from fdmr_adapters import cmems
from fdmr_plugins.roms import fields, grid, mesh

HOUR = 3600
DAY = 86_400
KINDS = ("currents", "salinity", "temperature", "level")
# Use the same physical support as the published layers. A missing level
# below the bed is normal. A missing member of the current vector is not.
FIELD_SOURCE = {
    "u": "currents", "v": "currents", "u_top": "currents", "v_top": "currents",
    "temperature": "temperature", "temperature_top": "temperature",
    "salinity": "salinity", "level": "level",
}


class MissingSeaFields(ValueError):
    """A complete clock can hide missing values in one or more input files."""

    def __init__(self, files: dict[str, int]):
        self.files = files
        super().__init__(f"sea hour {min(files.values())} has missing fields on supported mesh nodes"
                         f" in {len(files)} input file(s); refusing zero-filled flow")


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "sea.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def binary(arg: str | None) -> str:
    return arg or os.environ.get("FDMR_CMEMS") or "copernicusmarine"


def box(cfg: dict) -> tuple[float, float, float, float]:
    w, s, e, n = cfg["box"]
    return float(w), float(s), float(e), float(n)


def excluded(cfg: dict, lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Points in any `[[exclude]]` box (west, south, east, north)."""
    out = np.zeros(lon.shape, dtype=bool)
    for x in cfg.get("exclude", []):
        w, s, e, n = x["box"]
        out |= (lon >= w) & (lon <= e) & (lat >= s) & (lat <= n)
    return out


def make_grid(cfg: dict, raw: dict) -> grid.Grid:
    """Use the provider's binary wet mask: bathymetry alone can be filled on land."""
    lon, lat = np.meshgrid(raw["lon"], raw["lat"])
    bed = np.asarray(raw["deptho"], dtype=float)
    name = cfg["datasets"]["static"]["wet_mask"]
    wet = np.asarray(raw[name], dtype=float)
    if wet.ndim == 3:
        depths = np.asarray(raw.get("depth", []), dtype=float)
        if depths.shape != (wet.shape[0],) or not np.isfinite(depths).all() or not (np.diff(depths) > 0).all() or depths[0] != 0:
            raise ValueError("static wet mask requires ordered depths starting at the surface (0 m)")
        wet = wet[0]
    if bed.shape != lon.shape or wet.shape != lon.shape:
        raise ValueError("static bed/mask shape differs from longitude/latitude grid")
    if not np.isin(wet, [0, 1]).all():
        raise ValueError("static wet mask must be binary (1 sea, 0 land)")
    water = (wet == 1) & np.isfinite(bed) & (bed > 0) & ~excluded(cfg, lon, lat)
    if not water.any():
        raise ValueError("static wet mask has no supported water in this box")
    ny, nx = lon.shape
    return grid.Grid(eta=(0, ny), xi=(0, nx), lon=lon, lat=lat, h=np.where(np.isfinite(bed), bed, 0.0), mask=water,
                     angle=np.zeros_like(lon), mask_u=np.zeros((ny, nx + 1), bool), mask_v=np.zeros((ny + 1, nx), bool),
                     s_w=np.array([-1.0, 0.0]), cs_w=np.array([-1.0, 0.0]), hc=0.0, vtransform=2)


def prepare_grid(cfg: dict, work: Path, cmd: str, run=None) -> grid.Grid:
    """Cache only a grid tied to current settings and exact static source bytes.

    Legacy depth-only caches have no receipt and are rebuilt. A failed fetch
    or validation never promotes a partially rebuilt grid.
    """
    path = work / "grid.npz"
    st = cfg["datasets"]["static"]
    if st.get("wet_mask") not in st["variables"]:
        raise ValueError("static dataset must explicitly request its wet_mask variable")
    settings = {"schema": 2, "box": list(box(cfg)), "static": st, "exclude": cfg.get("exclude", [])}
    receipt = work / "grid.settings.json"
    static = work / "static-wet-v2.nc"
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if path.exists() and static.exists() and receipt.exists():
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        if saved.get("settings") == settings and saved.get("static_sha256") == digest(static) and saved.get("grid_sha256") == digest(path):
            return grid.Grid.load(path)
    f = cmems.subset(cmd, st["id"], st["variables"], box(cfg), work / "static-wet-download.nc", part=st.get("part"),
                     **({"run": run} if run else {}))
    g = make_grid(cfg, cmems.read(f, st["variables"]))
    candidate = work / "grid-candidate.npz"
    g.save(candidate)
    saved = {"settings": settings, "static_sha256": digest(f), "grid_sha256": digest(candidate)}
    os.replace(f, static)
    os.replace(candidate, path)
    pending = work / "grid.settings.pending.json"
    pending.write_text(json.dumps(saved, sort_keys=True, indent=2), encoding="utf-8")
    os.replace(pending, receipt)
    return g


def ledger(work: Path) -> list[dict]:
    p = work / "fetched.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def wanted(cfg: dict, now: int, end: int) -> np.ndarray:
    start = now // DAY * DAY - int(cfg["days_back"]) * DAY
    return np.arange(start, end + 1, HOUR, dtype=np.int64)


def fresh(entry: dict, t: int, now: int, refresh_s: float) -> bool:
    """Whether a fetched file still stands for hour t: always for an hour
    more than a day before now; later, if fetched within refresh_s."""
    return ("missing_on_mesh" not in entry and entry["t0"] <= t <= entry["t1"] and entry["fetched"] <= now
            and (t < now - DAY or entry["fetched"] > now - refresh_s))


def to_fetch(cfg: dict, done: list[dict], hours: np.ndarray, now: int) -> list[tuple[str, int, int]]:
    """Each kind's runs of wanted hours no fresh file holds, cut to at most
    `window_days` days: (kind, first hour, last hour)."""
    refresh_s = float(cfg.get("refresh_h", 20)) * HOUR
    win = int(cfg.get("window_days", 8)) * DAY
    out = []
    for kind in KINDS:
        mine = [e for e in done if e["kind"] == kind]
        miss = [int(t) for t in hours if not any(fresh(e, int(t), now, refresh_s) for e in mine)]
        run: list[int] = []
        for t in miss + [None]:
            if run and (t is None or t != run[-1] + HOUR or t - run[0] >= win):
                out.append((kind, run[0], run[-1]))
                run = []
            if t is not None:
                run.append(t)
    return out


def required_axes(dataset: dict) -> tuple[str, ...]:
    """Hourly products share horizontal coordinates and time. Only 3D fields need depth."""
    common = ("longitude", "latitude", "time")
    return common + ("depth",) if dataset.get("3d", True) else common


def fetch(cfg: dict, work: Path, cmd: str, todo: list[tuple[str, int, int]], deadline: float | None, run=None,
          now: int | None = None, *, created: set[str] | None = None) -> int:
    """Fetch each window (module docstring); returns how many were fetched."""
    done = ledger(work)
    n = 0
    for kind, t0, t1 in todo:
        if deadline is not None and time.time() > deadline:
            print(f"sea: out of time, {len(todo) - n} fetches left for the next run", flush=True)
            break
        ds = cfg["datasets"][kind]
        name = f"{kind}_{time.strftime('%Y%m%dT%H', time.gmtime(t0))}_{time.strftime('%Y%m%dT%H', time.gmtime(t1))}_{time.time_ns()}.nc"
        depth = (0.0, float(cfg["max_depth_m"])) if ds.get("3d", True) else None
        t = time.time()
        try:
            cmems.subset(cmd, ds["id"], ds["variables"], box(cfg), work / "files" / name, t0, t1, depth,
                         **({"run": run} if run else {}))
            # A catalogue can briefly lead the subset service. A short file
            # must not become a cache hit for times it does not contain.
            times = cmems.read(work / "files" / name, [], (*ds["variables"], *required_axes(ds))).get("time")
            if not np.array_equal(times, np.arange(t0, t1 + 1, HOUR)):
                raise ValueError("subset does not contain the requested hourly times")
        except (cmems.Failed, ValueError, OSError, KeyError) as e:
            (work / "files" / name).unlink(missing_ok=True)
            print(f"sea: {kind} {cmems.iso(t0)} to {cmems.iso(t1)} FAILED: {e}", flush=True)
            continue
        size = (work / "files" / name).stat().st_size
        print(f"sea: {kind} {cmems.iso(t0)} to {cmems.iso(t1)}: {size / 1e6:.1f} MB in {time.time() - t:.0f} s", flush=True)
        done.append({"kind": kind, "file": name, "t0": t0, "t1": t1, "fetched": int(now if now is not None else time.time()),
                     "bytes": size})
        if created is not None:
            created.add(name)
        n += 1
        save_ledger(work, done)
    return n


def save_ledger(work: Path, done: list[dict]) -> None:
    pending = work / "fetched.pending.json"
    pending.write_text(json.dumps(done, indent=0), encoding="utf-8")
    pending.replace(work / "fetched.json")


def prune(cfg: dict, work: Path, hours: np.ndarray, now: int) -> None:
    """Drop files none of whose wanted hours they are the source of."""
    done = ledger(work)
    used = set()
    refresh_s = float(cfg.get("refresh_h", 20)) * HOUR
    for t in hours:
        for kind in KINDS:
            src = source(done, kind, int(t), now, refresh_s, any_age=True)
            if src:
                used.add(src["file"])
    keep = [e for e in done if e["file"] in used]
    save_ledger(work, keep)
    for e in done:
        if e["file"] not in used:
            (work / "files" / e["file"]).unlink(missing_ok=True)


def source(done: list[dict], kind: str, t: int, now: int, refresh_s: float, any_age: bool = False) -> dict | None:
    """The newest file of a kind holding hour t (fresh, unless `any_age`)."""
    eligible = [e for e in done if e["kind"] == kind and "missing_on_mesh" not in e and e["t0"] <= t <= e["t1"]]
    have = eligible if any_age else [e for e in eligible if fresh(e, t, now, refresh_s)] or eligible
    return max(have, key=lambda e: e["fetched"]) if have else None


def level_weights(depths: np.ndarray, bed: np.ndarray, upper_m: float) -> np.ndarray:
    """(levels, ...) the depth each level stands for in each column: from
    halfway to the level above to halfway to the one below, cut at the bed
    or at `upper_m`, whichever is shallower (module docstring)."""
    d = np.asarray(depths, dtype=float)
    top = np.concatenate([[0.0], (d[1:] + d[:-1]) / 2])
    bot = np.concatenate([(d[1:] + d[:-1]) / 2, [np.inf]])
    floor = np.minimum(np.asarray(bed, dtype=float), upper_m)[None]
    return np.clip(np.minimum(bot[:, None, None], floor) - top[:, None, None], 0.0, None)


def column_mean(a: np.ndarray, w: np.ndarray) -> np.ndarray:
    ok = np.isfinite(a) & (w > 0)
    s = np.where(ok, a, 0.0) * w
    c = (ok * w).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(c > 0, s.sum(axis=0) / np.where(c > 0, c, 1.0), np.nan)


def hour_fields(g: grid.Grid, w: np.ndarray, cur: dict, sal: dict, tem: dict, lev: dict) -> dict[str, np.ndarray]:
    """One hour's fields on the grid (module docstring), NaN off the water."""
    land = lambda a: np.where(g.mask, a, np.nan).astype(np.float32)
    out = {"u": land(column_mean(cur["uo"], w)), "v": land(column_mean(cur["vo"], w)), "level": land(lev["zos"]),
           "temperature": land(column_mean(tem["thetao"], w)), "salinity": land(column_mean(sal["so"], w)),
           "temperature_top": land(tem["thetao"][0]), "u_top": land(cur["uo"][0]), "v_top": land(cur["vo"][0])}
    return out


def assemble(cfg: dict, work: Path, g: grid.Grid, m: mesh.Mesh, hours: np.ndarray, now: int) -> dict[int, dict]:
    """Every wanted hour every kind holds, at the mesh's nodes."""
    done = ledger(work)
    refresh_s = float(cfg.get("refresh_h", 20)) * HOUR
    cache: dict[str, dict] = {}

    def at(kind: str, t: int) -> dict | None:
        e = source(done, kind, t, now, refresh_s)
        if e is None:
            return None
        if e["file"] in missing_keys:
            return None
        if e["file"] not in cache:
            if len(cache) > 4:  # a few files read at once at most
                cache.clear()
            try:
                ds = cfg["datasets"][kind]
                cache[e["file"]] = cmems.read(work / "files" / e["file"], ds["variables"], required_axes(ds))
            except cmems.MissingVariable:
                # A complete-clock file may predate key checks at ingestion.
                missing_keys.add(e["file"])
                gaps.setdefault(e["file"], t)
                return None
        f = cache[e["file"]]
        if not np.array_equal(f["lon"], g.lon[0]) or not np.array_equal(f["lat"], g.lat[:, 0]):
            raise ValueError(f"{kind} coordinates differ from static grid; refusing field/node misalignment")
        k = np.flatnonzero(f["time"] == t)
        if not len(k):
            return None
        return {"depth": f.get("depth"), **{v: f[v][k[0]] for v in cfg["datasets"][kind]["variables"]}}

    out: dict[int, dict] = {}
    w = None
    reference_depth = None
    gaps: dict[str, int] = {}
    missing_keys: set[str] = set()
    for t in hours:
        parts = [at(kind, int(t)) for kind in KINDS]
        if any(p is None for p in parts):
            continue
        cur, sal, tem, lev = parts
        depths = np.asarray(cur["depth"], dtype=float)
        if depths.ndim != 1 or not len(depths) or not np.isfinite(depths).all() or depths[0] < 0 or not (np.diff(depths) > 0).all():
            raise ValueError("current depth coordinates must be finite, nonnegative and strictly increasing")
        if any(not np.array_equal(depths, p["depth"]) for p in (sal, tem)):
            raise ValueError("salinity/temperature depth coordinates differ from current grid")
        if reference_depth is not None and not np.array_equal(depths, reference_depth):
            raise ValueError("depth coordinates changed between sea hours; refusing cached weights")
        reference_depth = depths.copy()
        for p, names in ((cur, ("uo", "vo")), (sal, ("so",)), (tem, ("thetao",))):
            if any(p[v].shape != (len(depths), *g.shape) for v in names):
                raise ValueError("3D field shape differs from declared depth/latitude/longitude")
        if lev["zos"].shape != g.shape:
            raise ValueError("level field shape differs from static grid")
        if w is None:
            w = level_weights(depths, g.h, float(cfg.get("upper_m", 100.0)))
        h = fields.on_mesh(m, hour_fields(g, w, cur, sal, tem, lev))
        # Finish the scan so two simultaneous gaps take one retry cycle.
        for key, values in h.items():
            if not np.isfinite(values).all():
                entry = source(done, FIELD_SOURCE[key], int(t), now, refresh_s)
                gaps.setdefault(entry["file"], int(t))
        out[int(t)] = h
    if gaps:
        raise MissingSeaFields(gaps)
    return out


def run_once(region_dir: Path, work: Path, out: Path | None, cmd: str, deadline: float | None, keep: int = 3,
             now: int | None = None, run=None, end: int | None = None) -> Path | None:
    cfg = load(region_dir)
    if cfg is None:
        print("no sea.toml in this region")
        return None
    now = int(now if now is not None else time.time())
    work.mkdir(parents=True, exist_ok=True)
    g = prepare_grid(cfg, work, cmd, run)
    if end is None:
        end = min(cmems.time_range(cmd, cfg["datasets"][k]["id"], **({"run": run} if run else {}))[1]
                  for k in KINDS)
    end = end // HOUR * HOUR
    current = now // HOUR * HOUR
    previous = out / "latest" / "reach.json" if out else None
    old = json.loads(previous.read_bytes()) if previous and previous.is_file() else {}
    if end < current or end < old.get("sea_end", 0):
        print("sea: common coverage has retreated, retaining previous publication")
        return None
    hours = wanted(cfg, now, end)
    todo = to_fetch(cfg, ledger(work), hours, now)
    t0 = time.time()
    created: set[str] = set()
    n = fetch(cfg, work, cmd, todo, deadline, run, now, created=created)
    print(f"sea: {n} of {len(todo)} fetches in {time.time() - t0:.0f} s", flush=True)
    if out is None or n != len(todo):
        return None
    # Publication age follows the oldest selected forecast input. On retry
    # keep successful windows but do not stamp them with the retry time.
    done = ledger(work)
    refresh_s = float(cfg.get("refresh_h", 20)) * HOUR
    used = [source(done, k, int(t), now, refresh_s) for t in hours if t >= current for k in KINDS]
    if any(e is None or not 0 <= now - e["fetched"] < refresh_s for e in used):
        return None
    latest = min(e["fetched"] for e in used) // HOUR * HOUR
    from .coast import publish, stamp

    if latest <= old.get("sea_checked", -1) or (previous and previous.is_file() and previous.resolve().parent.name == stamp(latest)):
        return None  # never rebuild the folder currently pointed to by latest
    m = mesh.build(g)
    try:
        got = assemble(cfg, work, g, m, hours, now)
    except MissingSeaFields as error:
        # Preserve the last good publication. Never restamp valid inputs.
        # Keep the first rejected sample of each kind until normal pruning.
        # Only discard failed downloads from this invocation. Existing source
        # files and valid siblings stay in place, even during a long outage.
        retained = {e["kind"] for e in done if "missing_on_mesh" in e or
                    (e["file"] in error.files and e["file"] not in created)}
        discard = set()
        for entry in done:
            name, kind = entry["file"], entry["kind"]
            if name not in error.files:
                continue
            if name in created and kind in retained:
                discard.add(name)
            else:
                entry["missing_on_mesh"] = error.files[name]
                retained.add(kind)
        # Commit the ledger before retiring any unreferenced temporary input.
        save_ledger(work, [e for e in done if e["file"] not in discard])
        for name in discard:
            (work / "files" / name).unlink(missing_ok=True)
        raise
    if len(got) != len(hours):
        print("sea: incomplete common time axis, retaining previous publication")
        return None
    out.mkdir(parents=True, exist_ok=True)
    pub = publish(cfg, Path(region_dir), m, mesh.edges(m, None), got, latest, latest, out, keep,
                  extras={"sea_checked": latest, "sea_end": end})
    prune(cfg, work, hours, now)
    print(f"sea: published {pub} ({len(got)} hours, {len(m.x)} nodes)", flush=True)
    return pub


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("--publish", default=None)
    ap.add_argument("--cmems", default=None, help="the toolbox program (default: $FDMR_CMEMS, else copernicusmarine on PATH)")
    ap.add_argument("--stop-by", type=float, default=None, help="start no fetch after this time (s since 1970)")
    ap.add_argument("--keep", type=int, default=3)
    args = ap.parse_args(argv)
    cfg = load(Path(args.region))
    if cfg is None:
        print("no sea.toml in this region")
        return 0
    deadline = time.time() + float(cfg.get("budget", {}).get("fetch_min", 20)) * 60
    if args.stop_by:
        deadline = min(deadline, args.stop_by)
    run_once(Path(args.region), Path(args.work), Path(args.publish) if args.publish else None, binary(args.cmems), deadline,
             args.keep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
