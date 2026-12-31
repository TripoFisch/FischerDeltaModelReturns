"""Fetch a coastal ROMS model and publish it as the coastal reach, joined to the
bay's mesh inside the bay model's own open boundary (issue #113).

    python -m fdmr_runner.coast REGION_DIR WORK_DIR [--publish OUT_DIR] [--bay BAY_PUBLISHED]
                                [--store STORE] [--archive] [--days 14] [--end 14] [--stop-by T]
    python -m fdmr_runner.coast REGION_DIR WORK_DIR --levels [--stop-by T]
    python -m fdmr_runner.coast REGION_DIR WORK_DIR --grid-only [--stop-by T]

Reads REGION_DIR/coast.toml. The model's grid is cut to the region's box once
(fdmr_plugins.roms.grid, kept in WORK_DIR); every run then makes sure WORK_DIR
holds each output time (every `output_every_h` hours) from `--days` back to the
end of the latest cycle's forecast, each fetched once by OPeNDAP and kept as
its fields on the box (fdmr_plugins.roms.fields): the past from nowcasts, the
forecast from the latest cycle, replaced each cycle. With `--archive`, the
flow and the wind every output time over the year before (`[extension]`),
from NOAA's archive where CO-OPS's 30 days end, for the extension's fit.
Fetching has a budget (`[budget]`): no request waits longer than `request_s`
or is asked again more than `retries` times, and none starts after
`fetch_min` minutes (the archive's share at most `archive_min` of them) or
after `--stop-by`; what is left is fetched by the next run, and this one
publishes with what it holds.

With `--levels`, a run of its own (the nightly cycle's, after its publish):
the model's own 3D fields, as it wrote them, over `[model_levels] days`
(#149, for runs in full 3D, #112): WORK_DIR/levels, a file per output time
(the forecast's in its folder) and grid.npz, what places them in depth;
the newest first, for at most `[model_levels] budget_min` minutes a run,
until all are held.

With `--grid-only`, validate the cached grid's source and box or fetch it
within the deadline, then stop before building fields. The full cycle runs
this before the Bay ownership cut so both sides use the same receiving grid.

The mesh (fdmr_plugins.roms.mesh) is made each run from the box's water and,
with `--bay`, the bay reach as published: its join edges (the bay's mesh cut
`[join] inside_m` inside its own open boundary, fdmr_runner.bay) become this
reach's, node for node (fdmr_plugins.meshjoin). The output times are filled
to every hour (roms.fields.between), carried past the forecast's end by a fit
of tides and the wind (fdmr_plugins.fvcom.extend), then joined to the bay
(specification 7.4's promises): discharge across each configured section
of the exactly shared edges is made the bay's at actual shared hours,
using each side's own depth and level (match_bay_sections). Missing donor
hours or a failed required physical join stop publication; there is no donor
gap interpolation. The same
barotropic increment preserves the views' shear but does not impose
tangential continuity or reconcile level datums. Separately, the
water's temperature and salinity made to meet the bay's along it
(correct.seam). What the two models said there before is published as the
overlap, with optional checks against the offshore buoys, the radar and the
satellites' sea level.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import fdmr_geo
import numpy as np

from fdmr_adapters import noaa_ofs
from fdmr_plugins.roms import fields, grid, mesh

from . import writer
from .coastal_grid import cached_grid, grid_settings, load

HOUR = 3600
DAY = 86_400
ROMS_EPOCH = 1_451_606_400  # 2016-01-01T00:00Z: WCOFS's ocean_time is "seconds since 2016-01-01 00:00:00" (its files, read 29 Nov 2026)
ARCHIVE = "https://www.ncei.noaa.gov/thredds/dodsC/model-{ofs}-files"  # NCEI's OPeNDAP archive: YYYY/MM/<file> (ref:wcofs_ncei)
ARCHIVE_AFTER_DAYS = 25  # older than this, an output time is asked of NCEI's archive (CO-OPS keeps about 30 days, #105)
ANOMALY_H = 72  # hours before the forecast's end over which the extension's non-tidal offset is taken (as the bay's)
GRID_VARS = ("h", "mask_rho", "angle", "lon_rho", "lat_rho", "mask_u", "mask_v")
CHECKS_ONLY = ("temperature_top", "u_top", "v_top")  # read by the checks, not published
ARCHIVE_KEYS = ("u", "v", "level", "wind_u", "wind_v")  # what the archive keeps of an output time: the fit's and the sea level check's


def stamp(t: int) -> str:
    return writer.folder_name(t)


def utc(t: float) -> str:
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def archive_url(ofs: str, cycle: int, kind: str, n: int) -> str:
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"{ARCHIVE.format(ofs=ofs)}/{d:%Y/%m}/{noaa_ofs.file_name(ofs, cycle, kind, n)}"


def limits(cfg: dict, deadline: float | None = None) -> dict:
    """How long one request to NOAA may wait and how often it is asked
    again (`[budget]` request_s, retries), and the time (time.time()) after
    which none starts (noaa_ofs.fetch_dap)."""
    b = cfg.get("budget", {})
    return {"retries": int(b.get("retries", 4)), "timeout": float(b.get("request_s", 300)), "deadline": deadline}


def deadline_in(minutes: float | None, stop_by: float | None = None) -> float | None:
    """The time fetching stops: `minutes` from now, and never after `stop_by`
    (the cycle's own, `--stop-by`); None for neither."""
    ends = [t for t in (time.time() + 60 * minutes if minutes is not None else None, stop_by) if t is not None]
    return min(ends) if ends else None


def prepare_grid(cfg: dict, work: Path, cycle: int, lim: dict | None = None) -> grid.Grid:
    """The box's grid, read once from the model's files (again if the box changes)."""
    work.mkdir(parents=True, exist_ok=True)
    path, made_with = work / "grid.npz", work / "grid.settings.json"
    settings = grid_settings(cfg)
    held = cached_grid(cfg, work)
    if held is not None:
        return held
    url = noaa_ofs.dap_url(cfg["ofs"], cycle, "f", cfg["output_every_h"])
    lim = lim or {}
    dds = noaa_ofs.dap_shapes(url, **lim)
    ne, nx = dds["lon_rho"]
    ll, n = noaa_ofs.fetch_dap(url, {"lon_rho": [(0, ne - 1), (0, nx - 1)], "lat_rho": [(0, ne - 1), (0, nx - 1)]}, **lim)
    (e0, e1), (x0, x1) = grid.window(ll["lon_rho"], ll["lat_rho"], tuple(cfg["box"]))
    r = lambda a, b: (a, b - 1)  # noqa: E731
    want = {"h": [r(e0, e1), r(x0, x1)], "mask_rho": [r(e0, e1), r(x0, x1)], "angle": [r(e0, e1), r(x0, x1)],
            "lon_rho": [r(e0, e1), r(x0, x1)], "lat_rho": [r(e0, e1), r(x0, x1)],
            "mask_u": [r(e0, e1), r(x0 - 1, x1)], "mask_v": [r(e0 - 1, e1), r(x0, x1)],
            "s_w": [(0, dds["s_w"][0] - 1)], "Cs_w": [(0, dds["Cs_w"][0] - 1)], "hc": [], "Vtransform": []}
    d, m = noaa_ofs.fetch_dap(url, want, **lim)
    lon = np.where(d["lon_rho"] > 180, d["lon_rho"] - 360, d["lon_rho"])
    g = grid.Grid(eta=(e0, e1), xi=(x0, x1), lon=lon, lat=d["lat_rho"], h=d["h"], mask=d["mask_rho"] > 0.5, angle=d["angle"],
                  mask_u=d["mask_u"] > 0.5, mask_v=d["mask_v"] > 0.5, s_w=d["s_w"], cs_w=d["Cs_w"], hc=float(d["hc"]),
                  vtransform=int(d["Vtransform"]))
    g.save(path)
    made_with.write_text(settings, encoding="utf-8")
    for held in ("boxes", "archive", "levels", "forecast"):  # held on the old window
        shutil.rmtree(work / held, ignore_errors=True)
    print(f"grid: rho window eta {e0}-{e1}, xi {x0}-{x1}, {int(g.mask.sum())} water points of {g.mask.size}; "
          f"{(n + m) / 1e6:.1f} MB read", flush=True)
    return g


def output_times(cfg: dict, start: int, end: int) -> list[int]:
    step = cfg["output_every_h"] * HOUR
    first = cfg["cycles"][0] * HOUR
    t0 = start + (first - start) % step
    return list(range(t0, end + 1, step))


def model_levels(cfg: dict) -> dict | None:
    """The `[model_levels]` settings when the model's own 3D fields are kept (#149), else None."""
    ml = cfg.get("model_levels")
    return ml if ml and ml.get("keep") else None


def prepare_levels(cfg: dict, work: Path, g: grid.Grid, cycle: int, lim: dict | None = None) -> dict[str, int] | None:
    """With `[model_levels]`, which of its 3D fields the model's files hold,
    each with its number of levels (read once from an output file's
    description, then kept in WORK_DIR/levels/grid.npz with what places the
    levels in depth, fields.levels_grid); None without it, and what was kept
    before is removed (as it is when the names asked for change)."""
    ml = model_levels(cfg)
    folder = work / "levels"
    if ml is None:
        shutil.rmtree(folder, ignore_errors=True)
        return None
    path = folder / "grid.npz"
    if path.exists():
        with np.load(path) as d:
            if d["asked"].tolist() == list(ml["names"]):
                return dict(zip(d["names"].tolist(), (int(n) for n in d["levels"])))
        shutil.rmtree(folder, ignore_errors=True)
    url = noaa_ofs.dap_url(cfg["ofs"], cycle, "f", cfg["output_every_h"])
    lim = lim or {}
    dds = noaa_ofs.dap_shapes(url, **lim)
    names = {}
    for n in ml["names"]:
        shape = dds.get(n, ())
        # 3D in time: (time, levels, eta, xi), on the rho points, or the current's faces.
        if len(shape) == 4 and (n in ("u", "v") or shape[2:] == dds["lon_rho"]):
            names[n] = int(shape[1])
        else:
            print(f"model levels: {n} is not a 3D field of {cfg['ofs']}'s files; not kept", flush=True)
    s, _ = noaa_ofs.fetch_dap(url, {k: [(0, dds[k][0] - 1)] if dds[k] else [] for k in fields.S_COORDINATES if k in dds}, **lim)
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **fields.levels_grid(g, s, names), asked=np.asarray(list(ml["names"])))
    print(f"model levels: {', '.join(f'{k} ({v} levels)' for k, v in names.items())} kept every output time", flush=True)
    return names


def fetch_cut(cfg: dict, source: tuple[int, str, int], now: int, want: dict, lim: dict | None = None) -> tuple[dict, int, str]:
    """One output file cut by OPeNDAP (`want`, fields.request): CO-OPS's
    server for the last weeks, NCEI's archive before; the answer, its bytes
    and where it came from. Out of time (`lim`'s deadline), the other server
    is not asked."""
    cycle, kind, n = source
    urls = [noaa_ofs.dap_url(cfg["ofs"], cycle, kind, n)]
    if kind == "n":
        old = archive_url(cfg["ofs"], cycle, kind, n)
        urls = [old] + urls if now - cycle > ARCHIVE_AFTER_DAYS * DAY else urls + [old]
    last: Exception | None = None
    for url in urls:
        try:
            raw, nbytes = noaa_ofs.fetch_dap(url, want, **(lim or {}))
            return raw, nbytes, url
        except noaa_ofs.OutOfTime:
            raise
        except Exception as e:  # noqa: BLE001 - the other server may have it
            last = e
    raise RuntimeError(f"{noaa_ofs.file_name(cfg['ofs'], cycle, kind, n)}: {last}")


def fetch_box(cfg: dict, g: grid.Grid, t: int, source: tuple[int, str, int], path: Path, quality: bool,
              bounds: np.ndarray | None, now: int, lim: dict | None = None) -> int:
    """One output time cut from the model by OPeNDAP (`fetch_cut`) and kept
    as its box's fields (`fields.box`). Returns the bytes fetched."""
    raw, nbytes, url = fetch_cut(cfg, source, now, fields.request(g, quality), lim)
    when = ROMS_EPOCH + int(round(float(raw["ocean_time"][0])))
    if when != t:
        raise ValueError(f"{url} holds {stamp(when)}, not {stamp(t)}")
    b = fields.box(g, raw, bounds if quality else None, cfg.get("upper_m"), cfg.get("views", {}).get("surface_m"))
    if not quality:
        b = {k: v for k, v in b.items() if k in ARCHIVE_KEYS}
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **b)
    tmp.replace(path)
    return nbytes


def fetch_levels(cfg: dict, g: grid.Grid, t: int, source: tuple[int, str, int], path: Path, keep: dict[str, int], now: int,
                 lim: dict | None = None) -> int:
    """One output time's 3D fields (`keep`, with their levels) as the model
    wrote them (`fields.levels`), with its level; nothing else. Returns the
    bytes fetched."""
    want = {k: v for k, v in fields.request(g, True, keep).items() if k in ("ocean_time", "zeta", *keep)}
    raw, nbytes, url = fetch_cut(cfg, source, now, want, lim)
    when = ROMS_EPOCH + int(round(float(raw["ocean_time"][0])))
    if when != t:
        raise ValueError(f"{url} holds {stamp(when)}, not {stamp(t)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **fields.levels(raw, tuple(keep), when))
    tmp.replace(path)
    return nbytes


def fetch_all(todo: list, fetch, deadline: float | None, what: str, workers: int = 4) -> tuple[int, list[int], list[int]]:
    """Each of `todo` ((time, ...), most wanted first) fetched `workers` at a time
    by `fetch(*item)`, none started after `deadline`: the bytes fetched, the
    times that failed and the times left for the next run."""
    def one(item):
        if deadline is not None and time.time() >= deadline:
            raise noaa_ofs.OutOfTime("not started")
        return fetch(*item)

    got, failed, left = 0, [], []
    with ThreadPoolExecutor(workers) as pool:
        futures = [(pool.submit(one, item), item[0]) for item in todo]
        for k, (fut, t) in enumerate(futures):
            try:
                got += fut.result()
            except noaa_ofs.OutOfTime:
                left.append(t)
            except Exception as e:  # one missing time must not stop the rest
                failed.append(t)
                print(f"{what}{' ' if what else ''}{stamp(t)} FAILED {e}", flush=True)
            if what and k % 200 == 199:
                print(f"{what}: {k + 1} of {len(todo)}", flush=True)
    return got, failed, left


def holds(path: Path, keys: list[str]) -> bool:
    """Whether a kept output time holds every one of `keys` (the currents'
    views, #111, #114; their top level, #150)."""
    try:
        with np.load(path) as d:
            return all(k in d.files for k in keys)
    except Exception:  # noqa: BLE001 - unreadable: fetched again
        return False


def gather(cfg: dict, work: Path, g: grid.Grid, now: int, latest: int, days: int, bounds: np.ndarray | None,
           deadline: float | None = None) -> tuple[dict[int, Path], int, int]:
    """Every output time from `days` back to the end of the latest forecast,
    fetched if missing: {time: file}, the bytes fetched and how many were
    left for the next run. None is started after `deadline` (time.time(),
    `[budget] fetch_min`): the run goes on with what is held. The missing
    are fetched first, newest first (the forecast, then the past), then those
    kept from before the fields asked for since (the currents' views, #111,
    their top level, #150), which are used as they are until then
    (fields.between fills those fields over the newest times that hold them)."""
    boxes, fc = work / "boxes", work / "forecast" / stamp(latest)
    boxes.mkdir(parents=True, exist_ok=True)
    fc.mkdir(parents=True, exist_ok=True)
    start = (now - days * DAY) // HOUR * HOUR
    newer = ["u_top"] + (["u_views"] if cfg.get("views") else [])
    want, missing, older = {}, [], []
    for t in output_times(cfg, start, latest + cfg["forecast_hours"] * HOUR):
        path = (boxes if t <= latest else fc) / f"{stamp(t)}.npz"
        want[t] = path
        if path.exists() and not holds(path, []):
            path.unlink()  # unreadable: fetched again
        if not path.exists():
            missing.append(t)
        elif not holds(path, newer):
            older.append(t)
    todo = [(t, noaa_ofs.source_of(t, cfg["cycles"], latest, cfg["nowcast_h"]), want[t])
            for t in sorted(missing, reverse=True) + sorted(older, reverse=True)]
    lim = limits(cfg, deadline)
    got, failed, left = fetch_all(todo, lambda t, src, p: fetch_box(cfg, g, t, src, p, True, bounds, now, lim), deadline, "")
    print(f"output times: {len(want)} wanted, {len(todo) - len(failed) - len(left)} fetched ({got / 1e6:.1f} MB), "
          f"{len(failed)} failed" + (f", {len(left)} left for the next run (the time for fetching spent; "
                                      f"{sum(t in older for t in left)} of them held already, from before the newer fields)" if left else ""),
          flush=True)
    for old in (work / "forecast").iterdir():
        if old != fc:
            shutil.rmtree(old, ignore_errors=True)
    for p in boxes.glob("*.npz"):
        if p.stem < stamp(start - 2 * DAY):
            p.unlink()
    return {t: p for t, p in want.items() if p.exists()}, got, len(left)


def gather_levels(cfg: dict, work: Path, g: grid.Grid, now: int, latest: int, keep: dict[str, int],
                  deadline: float | None = None) -> tuple[int, int]:
    """The model's own 3D fields (`keep`, prepare_levels) at every output time
    from `[model_levels] days` back to the end of the latest forecast
    (WORK_DIR/levels, the forecast's in its own folder), each fetched once;
    the newest first, none started after `deadline` (`[model_levels]
    budget_min`), so each run adds what it can until all are held. Those
    older than `days` are removed. Returns how many are held and how many
    were left for the next run."""
    ml = model_levels(cfg) or {}
    lstart = (now - ml.get("days", 14) * DAY) // HOUR * HOUR
    folder, fc = work / "levels", work / "forecast" / stamp(latest) / "levels"
    todo = []
    for t in output_times(cfg, lstart, latest + cfg["forecast_hours"] * HOUR):
        p = (folder if t <= latest else fc) / f"{stamp(t)}.npz"
        if not p.exists():
            todo.append((t, noaa_ofs.source_of(t, cfg["cycles"], latest, cfg["nowcast_h"]), p))
    todo.sort(key=lambda item: item[0], reverse=True)
    lim = limits(cfg, deadline)
    got, failed, left = fetch_all(todo, lambda t, src, p: fetch_levels(cfg, g, t, src, p, keep, now, lim), deadline,
                                  "model levels")
    for p in folder.glob("*Z.npz"):
        if p.stem < stamp(lstart):
            p.unlink()
    kept = [*folder.glob("*Z.npz"), *fc.glob("*Z.npz")]
    print(f"model levels: {len(todo) - len(failed) - len(left)} fetched ({got / 1e6:.1f} MB), {len(failed)} failed, "
          f"{len(left)} left for the next run; {len(kept)} output times kept ({sum(p.stat().st_size for p in kept) / 1e6:.1f} MB)",
          flush=True)
    return len(kept), len(left)


def archive(cfg: dict, work: Path, g: grid.Grid, now: int, latest: int, limit: int | None = None,
            deadline: float | None = None) -> int:
    """The flow and the wind at every output time over `[extension] fit_days`
    before the latest cycle, for the extension's fit; kept in WORK_DIR/archive,
    each fetched once, the newest first (the fit can be made from 28 days on),
    at most `limit` in one run (a cycle's run stays short; the first, by hand,
    fetches the year: about 4.5 a minute from NCEI's archive, 29 Nov 2026).
    Returns how many are held."""
    adir = work / "archive"
    adir.mkdir(parents=True, exist_ok=True)
    x = cfg["extension"]
    # Times neither server holds (NCEI's archive has gaps): asked once, then
    # left as gaps, since each one costs minutes of waiting on two servers and
    # asking them again every cycle ran the 00:20 cycle of 30 Nov 2026 past
    # its 50 minutes.
    gone_file = adir / "missing.txt"
    gone = set(gone_file.read_text().split()) if gone_file.exists() else set()
    todo = []
    for t in output_times(cfg, latest - x["fit_days"] * DAY, latest):
        path, held = adir / f"{stamp(t)}.npz", work / "boxes" / f"{stamp(t)}.npz"
        if path.exists() or stamp(t) in gone:
            continue
        if held.exists():  # a past output time already held whole: its flow and wind, kept
            with np.load(held) as d:
                np.savez_compressed(path, **{k: d[k] for k in ARCHIVE_KEYS if k in d.files})
            continue
        todo.append((t, path))
    todo = [(t, noaa_ofs.source_of(t, cfg["cycles"], latest, cfg["nowcast_h"]), p) for t, p in sorted(todo, reverse=True)[:limit]]
    lim = limits(cfg, deadline)
    got, failed, left = fetch_all(todo, lambda t, src, p: fetch_box(cfg, g, t, src, p, False, None, now, lim), deadline, "archive")
    gone.update(stamp(t) for t in failed)  # a missing time leaves a gap, not a stop; one left for want of time is asked again
    first = stamp(latest - x["fit_days"] * DAY)
    for p in adir.glob("*.npz"):
        if p.stem < first:
            p.unlink()
    gone_file.write_text("".join(f"{s}\n" for s in sorted(gone) if s >= first))
    held = len(list(adir.glob("*.npz")))
    print(f"archive: {len(todo) - len(failed) - len(left)} fetched ({got / 1e6:.1f} MB), {len(failed)} failed, "
          f"{len(left)} left for the next run, {held} held", flush=True)
    return held


# The bay as published: its mesh, its join edges toward this reach, its fields.


def partner(bay_dir: Path | None, reach: str) -> dict | None:
    """The bay reach published in `bay_dir` (its latest), with `join`, its
    edges toward this reach, and `id`; None if it has none (not yet cut)."""
    if bay_dir is None or not (bay_dir / "reach.json").exists():
        return None
    bid = json.loads((bay_dir / "reach.json").read_text(encoding="utf-8"))["id"]
    geo = json.loads((bay_dir / "geometry" / f"{bid}.json").read_text(encoding="utf-8"))
    join = geo.get("edges", {}).get(reach)
    if not join:
        return None
    return {**geo, "join": join, "id": bid, "dir": bay_dir}


def partner_fields(p: dict) -> dict[int, dict[str, np.ndarray]]:
    """The bay's published fields, hour by hour: u, v, level (and temperature,
    salinity where published) at its nodes."""
    import fdmr_py

    out: dict[int, dict[str, np.ndarray]] = {}
    for f in sorted((p["dir"] / p["id"]).glob("*.fdf")):
        _, _, n, _, steps, t0, step, flds = fdmr_py.read_field_file(str(f))
        for name, _, vals in flds:
            # Per layer, or per view (surface and bed, #111): more than one value
            # a node, and the depth means are enough here.
            if name not in ("u", "v", "level", "temperature", "salinity") or len(vals) != steps * n:
                continue
            a = np.asarray(vals, dtype=np.float32).reshape(steps, n)
            for i in range(steps):
                out.setdefault(int(t0 + i * step), {})[name] = a[i]
    return out


class Plane:
    """A mesh as the fvcom plug-in's flux and correction maths read it: x, y,
    triangles and depth."""

    def __init__(self, x, y, tri, depth) -> None:
        self.x, self.y, self.tri, self.depth = (np.asarray(x, float), np.asarray(y, float), np.asarray(tri, int), np.asarray(depth, float))


def join_parts(m: mesh.Mesh, segment_m: float) -> tuple[np.ndarray, np.ndarray]:
    """The join line in parts whose flow is matched (fdmr_plugins.fvcom.correct
    .match_crossings): one part per `segment_m` of its length, each of an equal
    share of its cross-section (length times still-water depth), so that the
    shallow water at the line's ends, by the shore, joins deeper water and is
    not made to carry a part's flow alone. Returns each join edge's part and
    each part's centre (x, y)."""
    e = m.join
    mid = np.c_[(m.x[e[:, 0]] + m.x[e[:, 1]]) / 2, (m.y[e[:, 0]] + m.y[e[:, 1]]) / 2]
    length = np.hypot(m.x[e[:, 0]] - m.x[e[:, 1]], m.y[e[:, 0]] - m.y[e[:, 1]])
    section = length * np.maximum((m.depth[e[:, 0]] + m.depth[e[:, 1]]) / 2, 0.5)
    # Walk the line: from the end farthest from the edges' mean, nearest midpoint next.
    order = [int(np.argmax(np.hypot(*(mid - mid.mean(axis=0)).T)))]
    left = set(range(len(e))) - set(order)
    while left:
        last = mid[order[-1]]
        nxt = min(left, key=lambda k: float(np.hypot(*(mid[k] - last))))
        order.append(nxt)
        left.remove(nxt)
    order = np.array(order)
    parts = max(1, int(round(float(length.sum()) / segment_m)))
    s = np.cumsum(section[order]) - section[order] / 2
    seg = np.empty(len(e), dtype=int)
    seg[order] = np.minimum((s / section.sum() * parts).astype(int), parts - 1)
    _, seg = np.unique(seg, return_inverse=True)
    return seg, np.array([mid[seg == k].mean(axis=0) for k in range(int(seg.max()) + 1)])


def bay_flows(p: dict, m: mesh.Mesh, seg: np.ndarray, bay_hours: dict[int, dict]) -> tuple[np.ndarray, np.ndarray]:
    """The bay's flow out across the join into this reach, by part of the
    line (`seg`, this reach's join edges' parts: each of the bay's join edges
    takes the part of the edge here at the same place, or of the nearest), at
    the bay's published hours: (times, flows[hour, part])."""
    from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

    bay = Plane(p["x"], p["y"], p["triangles"], p["depth_m"])
    je = np.asarray(p["join"], dtype=int)
    en = edge_normals(bay, je.tolist())
    bmid = np.c_[(bay.x[je[:, 0]] + bay.x[je[:, 1]]) / 2, (bay.y[je[:, 0]] + bay.y[je[:, 1]]) / 2]
    mmid = np.c_[(m.x[m.join[:, 0]] + m.x[m.join[:, 1]]) / 2, (m.y[m.join[:, 0]] + m.y[m.join[:, 1]]) / 2]
    bseg = np.array([seg[int(np.argmin(np.hypot(*(mmid - b).T)))] for b in bmid])
    parts = int(seg.max()) + 1
    ts = np.array(sorted(t for t, h in bay_hours.items() if all(k in h for k in ("u", "v", "level"))))
    q = np.zeros((len(ts), parts))
    for i, t in enumerate(ts):
        h = bay_hours[int(t)]
        q[i] = np.bincount(bseg, weights=edge_flux(bay, en, h["u"], h["v"], h["level"]), minlength=parts)
    return ts, q


def bay_edge_flows(p: dict, m: mesh.Mesh, bay_hours: dict[int, dict]) -> tuple[np.ndarray, np.ndarray]:
    """Bay discharge out of each exactly shared edge, in receiver-edge order.

    No nearest-edge assignment or aggregation is allowed: opposing local
    transfers must not cancel merely because a larger segment balances.
    Boundary orientation is the Bay's outward normal, independent of either
    edge list's winding. Both sides retain their own levels and wet sections;
    it is discharge, not necessarily equal speed, that must be continuous.
    """
    from fdmr_plugins import meshjoin
    from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

    bay = Plane(p["x"], p["y"], p["triangles"], p["depth_m"])
    donor = np.asarray(p["join"], dtype=int).reshape(-1, 2)
    receiver = np.asarray(m.join, dtype=int).reshape(-1, 2)

    def places(x, y, edges):
        keys = [tuple(sorted(((float(x[a]), float(y[a])), (float(x[b]), float(y[b]))))) for a, b in edges]
        if len(set(keys)) != len(keys):
            raise ValueError("Bay/coast discharge join has duplicate edges")
        return keys

    source_keys = places(bay.x, bay.y, donor)
    target_keys = places(m.x, m.y, receiver)
    if not source_keys or set(source_keys) != set(target_keys):
        raise ValueError("Bay/coast discharge requires exactly reciprocal shared edges")
    meshjoin.validate_join(bay.x, bay.y, bay.tri, donor, m.x, m.y, m.tri)
    meshjoin.validate_join(m.x, m.y, m.tri, receiver, bay.x, bay.y, bay.tri)
    at = {key: i for i, key in enumerate(source_keys)}
    source_order = [at[key] for key in target_keys]
    en = edge_normals(bay, donor.tolist())
    ts = np.array(sorted(bay_hours))
    if not len(ts) or not np.isfinite(ts).all() or np.any(ts != np.floor(ts)):
        raise ValueError("Bay/coast discharge requires finite integer donor times and water fields")
    q = []
    for t in ts:
        h = bay_hours[int(t)]
        if any(k not in h or np.asarray(h[k]).shape != bay.x.shape or not np.isfinite(h[k]).all()
               for k in ("u", "v", "level")):
            raise ValueError(f"Bay/coast donor water fields are incomplete at {t}")
        q.append(edge_flux(bay, en, h["u"], h["v"], h["level"])[source_order])
    return ts, np.asarray(q)


def _shared_donor_support(p: dict, m: mesh.Mesh, data: dict, bay_hours: dict,
                          ts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
    """Validate exact reciprocal geometry and actual fields at every output time."""
    td, q = bay_edge_flows(p, m, bay_hours)
    ts = np.asarray(ts)
    if ts.ndim != 1 or not len(ts) or not np.isfinite(ts).all() or np.any(ts != np.floor(ts)) or np.any(np.diff(ts) <= 0):
        raise ValueError("Bay/coast correction times must be finite increasing unique integer times")
    if np.any(ts < td[0]) or np.any(ts > td[-1]):
        raise ValueError("Bay/coast correction times exceed shared donor support")
    if not np.isin(ts, td).all():
        raise ValueError("Bay/coast correction requires an actual donor field at every requested time; no gap interpolation")
    if set(data) != set(ts.tolist()):
        raise ValueError("Bay/coast correction times must cover exactly the requested coastal fields")
    support = {"hours": len(ts), "from": utc(int(ts[0])), "to": utc(int(ts[-1])),
               "donor_hours": len(td), "interpolated_donor_hours": 0}
    return ts, td, q, support


def match_bay_sections(p: dict, m: mesh.Mesh, data: dict, bay_hours: dict,
                       ts: np.ndarray, segment_m: float = 5000.0) -> dict:
    """Production section-discharge correction with complete donor support.

    Preserve the original grouping and aggregation arithmetic after verifying
    exact reciprocal edges. Section totals balance; opposing edge transfers
    may cancel within a section. Neither local volume continuity, tangential
    velocity nor level/datum consistency is enforced by this correction.
    """
    from fdmr_plugins.fvcom.correct import match_crossings

    if not np.isfinite(segment_m) or segment_m <= 0:
        raise ValueError("Bay/coast section length must be finite and positive")
    ts, _, _, support = _shared_donor_support(p, m, data, bay_hours, ts)
    seg, centres = join_parts(m, segment_m)
    td, q = bay_flows(p, m, seg, bay_hours)
    result = match_crossings(Plane(m.x, m.y, m.tri, m.depth), m.join.tolist(), m.open.tolist(), centres,
                             data, ts, td, q, seg=seg)
    result.update(method="section-discharge-v1", support=support, segment_m=float(segment_m),
                  donor_times=td, donor_section_discharge=q)
    return result


def match_bay_crossings(p: dict, m: mesh.Mesh, data: dict, bay_hours: dict, ts: np.ndarray) -> dict:
    """Experimental edge-discharge correction; not selected by production main.

    Uses the existing wet-depth potential solve and boundary-normal recovery,
    including zero added shore flux under the production edge quadrature
    and its balanced open-sea reaction. Its
    barotropic correction is also added unchanged to every current view.
    Exact edge matching alone does not enforce local volume continuity; the
    December comparison worsened that residual and did not justify promotion.
    """
    from fdmr_plugins.fvcom.correct import match_crossings

    ts, td, q, support = _shared_donor_support(p, m, data, bay_hours, ts)
    e = np.asarray(m.join, dtype=int)
    centres = np.c_[np.asarray(m.x)[e].mean(axis=1), np.asarray(m.y)[e].mean(axis=1)]
    result = match_crossings(Plane(m.x, m.y, m.tri, m.depth), e.tolist(), m.open.tolist(), centres,
                             data, ts, td, q, seg=np.arange(len(e)))
    result["method"] = "shared-edge-discharge-v1"
    result["donor_times"] = td
    result["donor_edge_discharge"] = q
    result["support"] = support
    return result


def join_nodes(p: dict, m: mesh.Mesh) -> tuple[np.ndarray, np.ndarray]:
    """This reach's join nodes and the bay's same nodes (matched by place)."""
    mine = np.unique(m.join)
    bx, by = np.asarray(p["x"], float), np.asarray(p["y"], float)
    theirs = np.array([int(np.argmin(np.hypot(bx - m.x[k], by - m.y[k]))) for k in mine])
    return mine, theirs


def overlap(m: mesh.Mesh, p: dict, data: dict[int, dict], bay_hours: dict[int, dict], now: int) -> dict:
    """Where the two models meet (specification 7.4): along the join line, over
    the past hours both hold, each model's level (about its own mean: its
    datum), temperature and salinity, averaged along the line, and how they
    differ; the flows are in the join's correction summary."""
    from .bay import compare_levels

    mine, theirs = join_nodes(p, m)
    ts = [t for t in sorted(data) if t <= now and t in bay_hours]
    out: dict = {"where": f"the join from {p['id']}, {len(mine)} nodes along it", "hours": len(ts)}
    if len(ts) < 24:
        return out
    out["from"], out["to"] = utc(ts[0]), utc(ts[-1])
    for f in ("level", "temperature", "salinity"):
        if not all(f in data[t] and f in bay_hours[t] for t in ts):
            continue
        a = np.array([np.nanmean(data[t][f][mine]) for t in ts])
        b = np.array([np.nanmean(bay_hours[t][f][theirs]) for t in ts])
        if f == "level":
            out[f] = compare_levels(a, b)  # this reach as "model", the bay as "measured"
        else:
            out[f] = {"coast_mean": round(float(np.nanmean(a)), 2), "bay_mean": round(float(np.nanmean(b)), 2),
                      "mean_difference": round(float(np.nanmean(a - b)), 2), "rms_difference": round(float(np.sqrt(np.nanmean((a - b) ** 2))), 2)}
    return out


# The fit past the forecast's end: tides and the wind.


def mesh_box(cfg: dict, g: grid.Grid, m: mesh.Mesh, path: Path) -> dict[str, np.ndarray]:
    """Read a source box once. Convert WCOFS winds before spatial averaging."""
    with np.load(path) as raw:
        data = dict(raw)
    if cfg.get("ofs") == "wcofs" and ("wind_u" in data or "wind_v" in data):
        if "wind_u" not in data or "wind_v" not in data:
            raise ValueError("incomplete WCOFS wind vector")
        data["wind_u"], data["wind_v"] = fields.earth_wind(data["wind_u"], data["wind_v"], g.angle)
    return fields.on_mesh(m, data)


def _earth_series(cfg: dict, g: grid.Grid, wi: int | None, wind: np.ndarray) -> np.ndarray:
    """Use the same axes for raw archive samples, held hours and NWS forecasts."""
    if wi is None or cfg.get("ofs") != "wcofs":
        return wind
    # Only the two raw series enter this conversion. The NWS wind is already
    # geographic. No stored file changes, so mixed-age archives stay usable.
    return np.column_stack(fields.earth_wind(wind[:, 0], wind[:, 1], g.angle.ravel()[wi]))


def wind_index(cfg: dict, g: grid.Grid) -> int | None:
    """The box's water point nearest the place whose wind drives the extension's wind term."""
    w = cfg.get("extension", {}).get("wind")
    if not w:
        return None
    d = np.hypot((g.lon - w["lon"]) * np.cos(np.radians(w["lat"])), g.lat - w["lat"])
    return int(np.argmin(np.where(g.mask, d, np.inf)))


def fit(cfg: dict, work: Path, g: grid.Grid, m: mesh.Mesh, boxes: dict[int, Path], latest: int):
    """The extension's fit (fdmr_plugins.fvcom.extend) on this mesh, made every
    run (the mesh follows the bay's): the archive and the past output times
    held, tides (those the record can tell apart, extend.resolvable) and the
    wind at the region's place. Returns (fit, times, the wind there (n, 2),
    the held-out check) or None if the record is too short."""
    from fdmr_plugins.fvcom import extend

    x = cfg["extension"]
    files = {int(datetime.strptime(f.stem, "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()): f
             for f in (work / "archive").glob("*.npz")}
    files.update({t: p for t, p in boxes.items() if t <= latest})  # nowcasts only, as the archive
    ts = np.array(sorted(files))
    if not len(ts) or (ts[-1] - ts[0]) < x["min_days"] * DAY:
        print(f"extension: {len(ts)} output times held; under {x['min_days']} days, not fitted", flush=True)
        return None
    wi = wind_index(cfg, g)
    stack = {k: [] for k in ("u", "v", "level")}
    wind = []
    for t in ts:
        with np.load(files[int(t)]) as d:
            for k in stack:
                stack[k].append(m.at_nodes(d[k]))
            wind.append((float(d["wind_u"].ravel()[wi]), float(d["wind_v"].ravel()[wi])) if wi is not None else (np.nan, np.nan))
    stack = {k: np.stack(v) for k, v in stack.items()}
    wind = _earth_series(cfg, g, wi, np.array(wind))
    names = extend.resolvable((ts[-1] - ts[0]) / HOUR, cfg["output_every_h"])
    q = np.zeros(len(ts))
    w = x.get("wind")
    stress = extend.pseudo_stress(wind[:, 0], wind[:, 1]) if w and np.isfinite(wind).all() else None
    t0 = time.time()
    f = extend.fit(ts, q, stack, names, wind=stress, memory_h=w["memory_h"] if stress is not None else None)
    check = None
    if stress is not None:
        check = {"memory_h": w["memory_h"], "test_days": w.get("test_days", 28), "record_days": round(float((ts[-1] - ts[0]) / DAY), 1),
                 "constituents": list(names),
                 "scores": extend.held_out(ts, q, stack, stress, w["memory_h"], w.get("test_days", 28), names)}
    print(f"extension: fitted {len(ts)} output times over {(ts[-1] - ts[0]) / DAY:.0f} days ({', '.join(names)}) in {time.time() - t0:.0f} s"
          f"{' with the wind' if f.has_wind else ''}; median share of variance explained: "
          + ", ".join(f"{k} {np.median(v):.3f}" for k, v in f.skill.items()), flush=True)
    return f, ts, wind, check


def held_wind(cfg: dict, g: grid.Grid, boxes: dict[int, Path]) -> tuple[np.ndarray, np.ndarray]:
    """The model's own wind at the region's place at each output time held
    (the past and the forecast): (times, (n, 2) m/s)."""
    wi = wind_index(cfg, g)
    ts = np.array(sorted(boxes))
    w = np.full((len(ts), 2), np.nan)
    for i, t in enumerate(ts):
        with np.load(boxes[int(t)]) as d:
            if wi is not None and "wind_u" in d.files:
                w[i] = (float(d["wind_u"].ravel()[wi]), float(d["wind_v"].ravel()[wi]))
    return ts, _earth_series(cfg, g, wi, w)


def extension_hours(cfg: dict, f, held: dict[int, dict], wind_held: tuple[np.ndarray, np.ndarray], end: int,
                    store_path: str | None) -> dict[int, dict[str, np.ndarray]]:
    """Hours after the model's forecast to `end`, from the fit: the wind term
    driven by the model's own wind over the hours held, then the Weather
    Service's forecast at the same place, then the record's mean
    (fdmr_runner.bay.wind_series); the recent non-tidal offset carried on
    (extend.anomaly); joined to the forecast's last hour (extend.join).
    Temperature and salinity held at the last hour."""
    from fdmr_plugins.fvcom import extend

    from .bay import forecast_wind, wind_series

    last = max(held)
    t = np.arange(last + HOUR, end, HOUR)
    if not len(t):
        return {}
    q = np.zeros(len(t) + 1)
    wl = lambda ts: None  # noqa: E731
    if f.has_wind:
        tw, ww = wind_held
        ahead = forecast_wind(store_path, cfg["extension"]["wind"], t) if store_path else np.full((len(t), 2), np.nan)
        rem = wind_series(f, ww, ahead, tw, t)
        tt = np.concatenate([tw, t]).astype(float)
        wl = lambda ts: np.column_stack([np.interp(ts, tt, rem[:, 0]), np.interp(ts, tt, rem[:, 1])])  # noqa: E731
    t_all = np.concatenate([[last], t])
    pred = f.predict(t_all, q, wl(t_all))
    recent = [x for x in sorted(held) if x > last - ANOMALY_H * HOUR and all(k in held[x] for k in ("u", "v", "level"))]
    tr = np.array(recent)
    rec = {k: np.stack([held[x][k] for x in recent]) for k in ("u", "v", "level")}
    off = extend.anomaly(f, tr, np.zeros(len(tr)), rec, wl(tr))
    decay_h = cfg.get("extension", {}).get("velocity_decay_h", f.memory_h)
    pred = extend.carry_anomaly(pred, off, (t_all - last) / HOUR, velocity_decay_h=decay_h)
    joined = extend.join(held[last], {k: v[0] for k, v in pred.items()}, {k: v[1:] for k, v in pred.items()}, (t - last) / HOUR)
    keep = {k: held[last][k] for k in held[last] if k not in ("u", "v", "level")}
    print(f"extension: {len(t)} hours to {stamp(int(t[-1]))}", flush=True)
    return {int(x): {**{k: joined[k][i] for k in joined}, **keep} for i, x in enumerate(t)}


# Checks.


def buoy_checks(cfg: dict, m: mesh.Mesh, hours: dict[int, dict], now: int, store_path: str) -> list[dict]:
    """The sea's surface temperature at each buoy in `[[checks.buoys]]` against
    the model's top level at the nearest node, every past hour both have."""
    from fdmr_store import Store

    from .bay import compare_levels

    past = sorted(t for t in hours if t <= now and "temperature_top" in hours[t])
    out = []
    if not past:
        return out
    store = Store(store_path)
    for b in cfg.get("checks", {}).get("buoys", []):
        d = fdmr_geo.distances_m(m.lon, m.lat, (b["lon"], b["lat"]))
        k = int(np.argmin(d))
        r = {"name": b["name"], "site": b["site"], "node_m": round(float(d[k]))}
        if d[k] > b.get("near_m", 5000.0):
            out.append({**r, "note": "no node near the buoy"})
            continue
        meas = {v.t // HOUR * HOUR: v.value for v in store.values(b["source"], b["site"], b.get("parameter", "water_temperature"),
                                                                  past[0], past[-1] + HOUR, present=True)}
        ts = [t for t in past if t in meas]
        a = np.array([float(hours[t]["temperature_top"][k]) for t in ts])
        g = np.array([meas[t] for t in ts])
        if len(ts) < 24:
            out.append({**r, "hours": len(ts)})
            continue
        lv = compare_levels(a, g)
        r.update({"hours": len(ts), "model_mean": round(float(a.mean()), 2), "measured_mean": round(float(g.mean()), 2),
                  "mean_difference": round(float((a - g).mean()), 2), "rms_difference": round(float(np.sqrt(((a - g) ** 2).mean())), 2),
                  "correlation": lv.get("correlation")})
        out.append(r)
        print(f"buoy check, {b['name']}: {len(ts)} hours, model {r['model_mean']} against {r['measured_mean']} degC, "
              f"RMS {r['rms_difference']}, correlation {r['correlation']}", flush=True)
    store.close()
    return out


def sea_level_check(cfg: dict, region_dir: Path, g: grid.Grid, boxes: dict[int, Path], store_path: str) -> dict | None:
    """The model's level averaged over the satellites' box (overlays.toml
    [ocean_state.sea_level], fdmr_runner.ocean), day by day over the record
    held (the archive's nowcasts too), against the blended altimetry's daily
    sea level anomaly there: each about its own mean over the days both have
    (the datums differ), their correlation and the RMS of the difference. The
    daily mean of the model's 3-hourly levels takes out most of the tide; the
    satellites see none of it. WCOFS assimilates satellite sea level
    (ref:kurapov2022), so this is a check of how closely it holds to it, not
    an independent one."""
    ov = region_dir / "overlays.toml"
    sl = tomllib.loads(ov.read_text(encoding="utf-8")).get("ocean_state", {}).get("sea_level") if ov.exists() else None
    if not sl:
        return None
    from fdmr_adapters.erddap import source
    from fdmr_store import Store

    w, s, e, n = sl["box"]
    inbox = g.mask & (g.lon >= w) & (g.lon <= e) & (g.lat >= s) & (g.lat <= n)
    if not inbox.any():
        return {"note": "the satellites' box is outside the model's"}
    daily: dict[int, list[float]] = {}
    for t, p in boxes.items():
        with np.load(p) as d:
            daily.setdefault(t // DAY * DAY, []).append(float(np.nanmean(d["level"][inbox])))
    model = {d: float(np.mean(v)) for d, v in daily.items() if len(v) >= 6}  # most of the day's output times
    if not model:
        return None
    store = Store(store_path)
    meas = {v.t // DAY * DAY: v.value for v in store.values(source(sl["server"]), sl["site"], "sea_level_anomaly", min(model), max(model) + DAY,
                                                           present=True)}
    store.close()
    days = sorted(d for d in model if d in meas)
    out = {"source": f"{sl['server']} {sl['dataset']} {sl['variable']}", "box": sl["box"], "days": len(days)}
    if len(days) < 7:
        return out
    a, b = np.array([model[d] for d in days]), np.array([meas[d] for d in days])
    da, db = a - a.mean(), b - b.mean()
    out.update({"model_sd": round(float(da.std()), 3), "satellite_sd": round(float(db.std()), 3),
                "correlation": round(float(np.corrcoef(da, db)[0, 1]), 3), "rms_difference": round(float(np.sqrt(np.mean((da - db) ** 2))), 3)})
    print(f"sea level check: {len(days)} days, correlation {out['correlation']}, RMS {out['rms_difference']} m", flush=True)
    return out


def current_skill(wr: np.ndarray, wm: np.ndarray, cell: np.ndarray) -> dict:
    """Measured (`wr`) against modelled (`wm`) currents as u + iv, each pair at
    a radar cell (`cell`, an index), the pairs with no model value left out:
    the bay's scores (fvcom.correct.vector_skill: mean speeds, RMS of the
    vector difference, complex correlation, ref:kundu1976); each one's mean
    current (`radar_mean`, `mesh_mean`: east, north, m/s); and the same scores
    with each cell's own mean taken out of both (`demeaned`), so that a steady
    offset shows as one (#150): an offset between the means lowers the
    correlation but not the demeaned correlation. Fewer than 24 pairs: their
    number only."""
    from fdmr_plugins.fvcom.correct import vector_skill

    ok = np.isfinite(wm)
    wr, wm, cell = wr[ok], wm[ok], np.asarray(cell)[ok]
    if len(wr) < 24:
        return {"pairs": len(wr)}
    n = int(cell.max()) + 1
    count = np.maximum(np.bincount(cell, minlength=n), 1)

    def anomaly(w: np.ndarray) -> np.ndarray:
        mean = (np.bincount(cell, weights=w.real, minlength=n) + 1j * np.bincount(cell, weights=w.imag, minlength=n)) / count
        return w - mean[cell]

    mr, mm = wr.mean(), wm.mean()
    d = vector_skill(anomaly(wr), anomaly(wm))
    return {**vector_skill(wr, wm), "radar_mean": [round(float(mr.real), 3), round(float(mr.imag), 3)],
            "mesh_mean": [round(float(mm.real), 3), round(float(mm.imag), 3)],
            "demeaned": {k: d[k] for k in ("rms_difference", "correlation", "veering_deg")}}


def currents_check(cfg: dict, m: mesh.Mesh, hours: dict[int, dict], now: int, cache: Path | None = None, radar=None) -> dict | None:
    """The reach's currents against HF radar ([currents_check]), paired as the
    bay's (fdmr_runner.bay.currents_check: every past hour both have, at each
    radar cell with data at least half the hours and a node within `near_m`)
    and scored by `current_skill`: the water carried, as published (the
    whole, and `regions`), and beside it the model's own top level
    (`top_level`: about the depth the radar sees, #150; the model's own,
    before the join's correction) and, where published, the surface view
    (`surface_view`, #111)."""
    cc = cfg.get("currents_check")
    past = sorted(t for t in hours if t <= now)
    if not cc or not past:
        return None
    from .bay import fetch_radar

    r = radar or fetch_radar(cfg, hours, now, cache)
    observation = {"observation_provenance": r.provenance} if getattr(r, "provenance", None) else {}
    ok = np.isfinite(r.u) & np.isfinite(r.v)
    near_m = cc.get("near_m", 400.0)
    node_of = {}
    for iy, ix in zip(*np.where(ok.mean(axis=0) >= 0.5)):
        d = np.hypot((m.lon - r.lon[ix]) * np.cos(np.radians(r.lat[iy])), m.lat - r.lat[iy]) * fdmr_geo.M_PER_DEG
        k = int(np.argmin(d))
        if d[k] <= near_m:
            node_of[(int(iy), int(ix))] = k
    if not node_of:
        return {"cells": 0, "note": "no radar cell lies near a mesh node", **observation}
    cells = list(node_of)
    iy, ix = np.array([c[0] for c in cells]), np.array([c[1] for c in cells])
    nodes = np.array([node_of[c] for c in cells])
    times = {int(round(t / HOUR)) * HOUR: i for i, t in enumerate(r.t)}
    kinds = {"carried": ("u", "v", None), "top_level": ("u_top", "v_top", None), "surface_view": ("u_views", "v_views", 0)}
    wr, cell, used = [], [], 0
    wm: dict[str, list] = {k: [] for k in kinds}
    for t in past:
        i, h = times.get(int(t)), hours[t]
        if i is None or "u" not in h:
            continue
        have = ok[i, iy, ix]
        if not have.any():
            continue
        used += 1
        wr.append(r.u[i, iy[have], ix[have]] + 1j * r.v[i, iy[have], ix[have]])
        cell.append(np.flatnonzero(have))
        for kind, (ku, kv, view) in kinds.items():
            if ku in h:
                u, v = (h[ku], h[kv]) if view is None else (h[ku][view], h[kv][view])
                wm[kind].append(np.asarray(u, dtype=float)[nodes[have]] + 1j * np.asarray(v, dtype=float)[nodes[have]])
            else:
                wm[kind].append(np.full(int(have.sum()), np.nan, dtype=complex))
    if not wr:
        return {"cells": len(cells), "hours": 0, "note": "no hour in common", **observation}
    wr_, cell_ = np.concatenate(wr), np.concatenate(cell)
    wm_ = {k: np.concatenate(v) for k, v in wm.items()}
    lat, lon = np.asarray(r.lat)[iy][cell_], np.asarray(r.lon)[ix][cell_]

    def scores(sel: np.ndarray) -> dict:
        s = current_skill(wr_[sel], wm_["carried"][sel], cell_[sel])
        for kind in ("top_level", "surface_view"):
            if np.isfinite(wm_[kind][sel]).sum() >= 24:
                s[kind] = current_skill(wr_[sel], wm_[kind][sel], cell_[sel])
        return s

    out = {**({"name": cc["name"]} if cc.get("name") else {}), "cells": len(cells), "hours": used,
           **scores(np.ones(len(wr_), bool)), "source": f"{cc['server']} {cc['dataset']}", **observation}
    regions = []
    for g in cc.get("regions", []):
        s_, n_, w_, e_ = g["box"]
        sel = (lat >= s_) & (lat <= n_) & (lon >= w_) & (lon <= e_)
        inside = int(sum(1 for a, b in zip(iy, ix) if s_ <= r.lat[a] <= n_ and w_ <= r.lon[b] <= e_))
        regions.append({"name": g["name"], "cells": inside, **scores(sel)})
    if regions:
        out["regions"] = regions
    return out


def currents_line(name: str, s: dict) -> str:
    """One line of the log for a currents check's scores (`current_skill`)."""
    if "correlation" not in s:
        return f"  {name}: {s.get('pairs', 0)} pairs"
    top = s.get("top_level", {})
    return (f"  {name}: {s['pairs']} pairs; carried {s['correlation']} ({s['veering_deg']} deg), demeaned {s['demeaned']['correlation']}"
            + (f"; top level {top['correlation']} ({top['veering_deg']} deg), demeaned {top['demeaned']['correlation']}" if "demeaned" in top else "")
            + f"; mean radar {s['radar_mean']}, carried {s['mesh_mean']}" + (f", top level {top['mesh_mean']}" if "mesh_mean" in top else "") + " m/s")


# Publishing.


def for_checks_only(hours: dict[int, dict]) -> None:
    """Drops from each hour what only the checks read (the top level's
    temperature and current), in place. The wind stays: `publish` writes it
    for what floats (#114)."""
    for h in hours.values():
        for k in CHECKS_ONLY:
            h.pop(k, None)


def publish(cfg: dict, region_dir: Path, m: mesh.Mesh, edge_sets: dict, hours: dict[int, dict], now: int, latest: int,
            out_root: Path, keep: int = 3, extras: dict | None = None, store_path: str | None = None) -> Path:
    import fdmr_py

    from fdmr_plugins.fvcom.fields import VIEWS, write_days, write_views, write_wind

    from .bay import shore_types
    from .region import load_region

    reach = cfg["reach"]
    pub = out_root / stamp(latest)
    if pub.exists():
        shutil.rmtree(pub)
    (pub / "geometry").mkdir(parents=True)
    k = mesh.diffusivity(m, hours)
    # Where what floats strands (#114): the land edges typed by the region's shoreline classes.
    shores = shore_types(region_dir, m, edge_sets)
    if shores and shores["edges"]:
        extras = {**(extras or {}), "shores": len(shores["edges"])}
    (pub / "geometry" / f"{reach}.json").write_text(json.dumps(mesh.geometry(m, reach, edge_sets, k, shores), separators=(",", ":"), allow_nan=False),
                                                    encoding="utf-8")
    start, end = min(hours), max(hours) + HOUR
    flow = ("u", "v", "level", "u_views", "v_views", "wind_u", "wind_v")
    clean = {t: {kk: np.nan_to_num(v, nan=0.0).astype(np.float32) if kk in flow else v for kk, v in h.items()}
             for t, h in hours.items()}
    days, layered_days = write_days(clean, reach, pub / reach, start, end, depth=np.asarray(m.depth, dtype=np.float32))
    # What floats needs besides the depth mean (#114): the currents near the
    # surface and the bed, the model's own wind, and the waves' Stokes drift.
    view_days = write_views(clean, reach, pub / reach, start, end) if cfg.get("views") else []
    wind_days = write_wind(clean, reach, pub / reach, start, end)
    waves_file = None
    if cfg.get("waves") and store_path:
        from . import waves

        try:
            w = waves.series(store_path, cfg["waves"], start, end)
            if w:
                w["nodes"] = list(range(len(m.x)))  # the open coast: every node is the sea's
                (pub / reach / "waves.json").write_text(json.dumps(w, separators=(",", ":"), allow_nan=False), encoding="utf-8")
                waves_file = "waves.json"
        except Exception as e:  # the currents are published whatever happens to the waves
            print(f"waves FAILED {e}", flush=True)
    reaches = load_region(region_dir).reaches
    rc = next((r for r in reaches if r["id"] == reach), {})
    solid, floor = writer.certainty_for(reaches, reach)
    floor_at = float(rc.get("certainty", {}).get("floor_days", (end - now) / DAY)) * DAY  # falls to its floor by then
    entry = {
        "id": reach, "kind": rc.get("kind", "coastal-field"), "dims": 2, "elements": len(m.x), "layers": 1,
        "fields": ["u", "v", "level"], "quality_fields": ["temperature", "salinity", "depth"], "bed_fields": ["depth"],
        "time": {"start": utc(start), "step_s": HOUR, "days": days},
        "now": utc(now // HOUR * HOUR),
        "certainty": [round(fdmr_py.certainty_at(min(t - now, floor_at), solid, floor_at, floor), 4) for t in range(start, end, HOUR)],
        "flow_source": f"{rc.get('flow_source', 'noaa-ofs')} cycle {stamp(latest)}",
        **(extras or {}),
    }
    if wind_days:
        entry["wind"] = {"file": "wind", "fields": ["wind_u", "wind_v"], "days": wind_days}
        if cfg.get("ofs") == "wcofs":
            entry["wind"].update(frame="east_north", source_frame="roms_grid")
    if waves_file:
        entry["waves"] = waves_file
    if view_days:
        entry["views"] = {"file": "views", "names": list(VIEWS), "fields": ["u", "v"], "days": view_days,
                          "surface_m": float(cfg["views"]["surface_m"]), "bed": "the source model's bottom level"}
    lc = cfg.get("layers")
    if lc and layered_days:
        entry["layered"] = {"file": "layers", "scheme": lc["scheme"], "bounds": [round(float(b), 6) for b in lc["bounds"]],
                            "names": list(lc["names"]), "fields": ["temperature", "salinity"], "days": layered_days}
    (pub / "reach.json").write_text(json.dumps(entry, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    writer.swap_link(out_root, pub.name)
    writer.prune_folders(out_root, keep, pub.name)
    return pub


def levels_only(cfg: dict, work: Path, now: int, deadline: float | None) -> int:
    """The `--levels` run: the model's own 3D fields (`[model_levels]`,
    prepare_levels, gather_levels), within `deadline`; without
    `[model_levels]` (or `keep = false`) what was kept is removed. Kept out
    of the cycle's run, whose time is the published reach's."""
    lim = limits(cfg, deadline)
    t0 = time.time()
    try:
        latest = noaa_ofs.latest_cycle(cfg["ofs"], cfg["cycles"], now, cfg["forecast_hours"], lim)
        if latest is None:
            print("no complete cycle in the last day")
            return 1
        g = prepare_grid(cfg, work, latest, lim)
        keep = prepare_levels(cfg, work, g, latest, lim)
        if keep is None:
            print("model levels: not kept ([model_levels] keep)", flush=True)
            return 0
        gather_levels(cfg, work, g, now, latest, keep, deadline)
    except noaa_ofs.OutOfTime as e:
        print(f"model levels: out of time ({e}); the next run goes on", flush=True)
    print(f"model levels in {time.time() - t0:.0f} s", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("--publish", help="publish the reach into this folder (its `latest` link)")
    ap.add_argument("--bay", help="the bay reach as published (its `latest`), to join to")
    ap.add_argument("--store", help="the local store: the wind forecast and the checks' measurements")
    ap.add_argument("--archive", action="store_true", help="also fetch the archive the extension is fitted to")
    ap.add_argument("--archive-limit", type=int, help="fetch at most this many of the archive's output times in this run")
    ap.add_argument("--days", type=int, help="days of the past (default: days_back in coast.toml)")
    ap.add_argument("--end", type=int, default=14, help="days after today the reach runs to (default 14)")
    only = ap.add_mutually_exclusive_group()
    only.add_argument("--grid-only", action="store_true",
                      help="prepare the verified coastal grid before the Bay ownership cut, then stop")
    only.add_argument("--levels", action="store_true",
                    help="only fetch the model's own 3D fields ([model_levels]), within [model_levels] budget_min, then stop")
    ap.add_argument("--stop-by", type=float,
                    help="start no fetch after this time (s since 1970 UTC): the cycle's own limit, beside [budget]'s")
    args = ap.parse_args(argv)
    region_dir, work = Path(args.region), Path(args.work)
    cfg = load(region_dir)
    if cfg is None:
        print("no coast.toml in this region")
        return 0
    now = int(time.time())
    budget = cfg.get("budget", {})
    if args.levels:
        return levels_only(cfg, work, now, deadline_in((model_levels(cfg) or {}).get("budget_min"), args.stop_by))
    if args.grid_only and cached_grid(cfg, work) is not None:
        print("coastal grid preflight: matching cached source and window", flush=True)
        return 0
    # Fetching from NOAA in all (the latest cycle, the grid, the archive's
    # share and the output times) stops after `[budget] fetch_min`: the Delta
    # cycle of 1 Dec 2026 12:20 UTC ran past its 50 minutes waiting on CO-OPS.
    fetch_end = deadline_in(budget.get("fetch_min"), args.stop_by)
    lim = limits(cfg, fetch_end)
    latest = noaa_ofs.latest_cycle(cfg["ofs"], cfg["cycles"], now, cfg["forecast_hours"], lim)
    if latest is None:
        print("no complete cycle in the last day")
        return 1
    print(f"latest cycle {stamp(latest)}", flush=True)
    g = prepare_grid(cfg, work, latest, lim)
    if args.grid_only:
        print("coastal grid preflight: ready", flush=True)
        return 0
    bounds = np.asarray(cfg["layers"]["bounds"], dtype=float) if cfg.get("layers") else None
    problems: list[dict] = []
    extras: dict = {}
    p = partner(Path(args.bay).resolve(), cfg["reach"]) if args.bay else None
    required_partner = cfg.get("join", {}).get("partner")
    if required_partner and (args.publish or args.bay) and (p is None or p["id"] != required_partner):
        raise ValueError(f"coastal join requires published partner {required_partner!r} with reciprocal edges")
    m = mesh.build(g, p)
    if p is not None and not len(m.join):
        raise ValueError("coastal join requires receiving shared edges")
    upper = cfg.get("upper_m")
    if upper:
        m.depth = np.minimum(m.depth, upper)
    edge_sets = mesh.edges(m, p["id"] if p else None)
    print(f"mesh: {len(m.x)} nodes, {len(m.tri)} triangles; edges: " + ", ".join(f"{k} {len(v)}" for k, v in edge_sets.items()), flush=True)
    fetched = 0
    if args.archive and "extension" in cfg:
        t = time.time()
        archive(cfg, work, g, now, latest, args.archive_limit, deadline_in(budget.get("archive_min"), fetch_end))
        print(f"archive in {time.time() - t:.0f} s", flush=True)
    # The model's own levels (#149) are fetched in a run of their own (--levels), not here.
    boxes, fetched, left = gather(cfg, work, g, now, latest, args.days or cfg.get("days_back", 14), bounds, fetch_end)
    if left:
        problems.append({"step": "output times", "error": f"{left} not fetched within the {budget.get('fetch_min')} min "
                         "for fetching; left for the next run"})
    if not boxes:
        print("no output times held")
        return 1
    ts = np.array(sorted(boxes))
    at = {int(t): mesh_box(cfg, g, m, boxes[int(t)]) for t in ts}
    hours = fields.between(ts, at, np.arange(ts[0], ts[-1] + 1, HOUR))
    water = f"the top {upper:g} m (or the whole depth where shallower)" if upper else "the whole depth"
    assumed = [{"input": "the coastal model's own forecast", "how": f"its output every {cfg['output_every_h']} hours filled to each hour, "
                f"the current and level by cubic spline, temperature and salinity by straight lines; current, temperature and salinity of {water}"}]
    if "extension" in cfg:
        try:
            r = fit(cfg, work, g, m, boxes, latest)
            if r is not None:
                f, _, _, check = r
                if check:
                    extras["extension_check"] = check
                from .forecast_coverage import pst_end_after

                end = pst_end_after(now // HOUR * HOUR + args.end * DAY)
                hours = {**hours, **extension_hours(cfg, f, hours, held_wind(cfg, g, boxes), end, args.store)}
                extras["extension_from"] = utc(ts[-1] + HOUR)
                assumed.append({"input": "the coast past the model's forecast", "how": f"from {extras['extension_from']}: tides"
                                + (" and wind drift, driven by the Weather Service's forecast wind, then the record's mean wind" if f.has_wind else "")
                                + ", fitted to the model's record; steric sea-level offset kept, subtidal current offset spun down by slab friction; temperature and salinity held at its last forecast hour"})
        except Exception as e:  # without the extension the coast still has the model's 72 hours
            print(f"extension FAILED {e}", flush=True)
            problems.append({"step": "extension", "error": str(e)[:300]})
    if p is not None and len(m.join):
        try:
            bay_hours = partner_fields(p)
            jc = cfg.get("join", {})
            try:
                extras["overlap"] = overlap(m, p, hours, bay_hours, now)
            except Exception as e:
                problems.append({"step": "join overlap check", "error": str(e)[:300]})
            tsj = np.array(sorted(hours))
            mc = match_bay_sections(p, m, hours, bay_hours, tsj, jc.get("segment_m", 5000.0))
            added = np.stack([np.hypot(mc["data"][int(t)]["u"] - hours[int(t)]["u"], mc["data"][int(t)]["v"] - hours[int(t)]["v"]) for t in tsj])
            hours.update(mc["data"])
            total = mc["compare"](mc["noaa"].sum(axis=1), mc["target"].sum(axis=1))
            ren = lambda d: {k.replace("noaa", "coast").replace("dsm2", "bay"): v for k, v in d.items()}  # noqa: E731
            per = []
            for k, s_ in enumerate(mc["active"]):
                c = ren(mc["compare"](mc["noaa"][:, k], mc["target"][:, k]))
                per.append({**c, "edges": int((mc["seg"] == s_).sum())})
            extras["join_correction"] = {
                **ren(total), "method": mc["method"], "edge_count": len(m.join), "crossing_count": len(mc["active"]),
                "segment_m": mc["segment_m"], "support": mc["support"],
                "section": "each model's own depth plus water level; discharge matched by sections of exactly shared edges",
                "limits": "section totals only; local edge transfers may cancel; no local volume, tangential or level-datum constraint",
                "views": "same barotropic increment in every current view; source shear retained",
                "crossings": per, "largest_miss": round(float(np.abs(mc["after"] - mc["target"]).max()), 6),
                "largest_added_speed": round(mc["added_speed"], 3),
                "added_speed_median": round(float(np.nanmedian(added)), 3), "added_speed_p95": round(float(np.nanpercentile(added, 95)), 3)}
            worst = np.unravel_index(int(np.nanargmax(added)), added.shape)[1]
            mean_added = np.nanmean(added, axis=0)
            for k in np.argsort(mean_added)[::-1][:3]:
                print(f"    node {k} at {m.lon[k]:.3f}, {m.lat[k]:.3f}, {m.depth[k]:.0f} m: mean added {mean_added[k]:.3f}, "
                      f"max {np.nanmax(added[:, k]):.3f} m/s; join node {k in set(m.join.ravel().tolist())}", flush=True)
            print(f"  added current: median {np.nanmedian(added):.3f}, 95th percentile {np.nanpercentile(added, 95):.3f} m/s; largest at "
                  f"{m.lon[worst]:.3f}, {m.lat[worst]:.3f} ({m.depth[worst]:.0f} m deep)", flush=True)
            for k, c in enumerate(per):
                print(f"  part {k}: {c['edges']} edges; net coast {c['coast_net']}, bay {c['bay_net']}; tide coast {c['coast_tidal']}, "
                      f"bay {c['bay_tidal']} m3/s (correlation {c['tidal_correlation']})", flush=True)
            print(f"join correction: {len(mc['active'])} crossings matched hour by hour; before, net coast "
                  f"{total.get('noaa_net')} m3/s, bay {total.get('dsm2_net')}; largest current added {mc['added_speed']:.3f} m/s", flush=True)
        except Exception as e:
            # A declared physical join is required. Retain the previous
            # publication rather than publishing an uncorrected coupled reach.
            raise RuntimeError(f"required coastal join failed: {e}") from e
        try:
            from fdmr_plugins.fvcom.correct import seam

            mine, theirs = join_nodes(p, m)
            series = {}
            for fld in ("temperature", "salinity"):
                bt = np.array(sorted(t for t, h in bay_hours.items() if fld in h))
                if len(bt):
                    series[fld] = (bt, np.stack([bay_hours[int(t)][fld][theirs] for t in bt]))
            sq = seam(hours, Plane(m.x, m.y, m.tri, m.depth), mine.tolist(), series, jc.get("seam_m", 5000.0))
            extras["quality_seam"] = {k: {"mean_step_before": round(float(np.nanmean([x for x in v["step_before"] if x is not None] or [np.nan])), 2),
                                          "mean_step_after": round(float(np.nanmean([x for x in v["step_after"] if x is not None] or [np.nan])), 2)}
                                      for k, v in sq.items()}
        except Exception as e:
            print(f"quality seam FAILED {e}", flush=True)
            problems.append({"step": "quality seam", "error": str(e)[:300]})
    if args.store:
        try:
            extras["buoy_checks"] = buoy_checks(cfg, m, hours, now, args.store)
        except Exception as e:
            print(f"buoy checks FAILED {e}", flush=True)
            problems.append({"step": "buoy checks", "error": str(e)[:300]})
        try:
            record = {int(datetime.strptime(f.stem, "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()): f
                      for f in (work / "archive").glob("*.npz")}
            record.update({t: pth for t, pth in boxes.items() if t <= latest})  # nowcasts: the archive and the past held
            sl = sea_level_check(cfg, region_dir, g, record, args.store)
            if sl:
                extras["sea_level_check"] = sl
        except Exception as e:
            print(f"sea level check FAILED {e}", flush=True)
            problems.append({"step": "sea level check", "error": str(e)[:300]})
    cc = cfg.get("currents_check")
    if cc:
        try:
            res = currents_check(cfg, m, hours, now, cache=work / f"hfradar_{cc['dataset']}.npz")
            if res:
                extras["currents_check"] = res
                print(f"currents check: {res.get('cells')} cells, {res.get('hours')} hours", flush=True)
                for s in [{**res, "name": "the whole box"}, *res.get("regions", [])]:
                    print(currents_line(s["name"], s), flush=True)
        except Exception as e:
            print(f"currents check FAILED {e}", flush=True)
            problems.append({"step": "currents check", "error": str(e)[:300]})
    if hours and args.end > 0:
        from .forecast_coverage import Window, assess_forcing

        origin_h = now // HOUR * HOUR
        win = Window(origin_h, args.end * DAY, HOUR)
        native_end = int(ts[-1])
        raw_set = set(int(x) for x in ts)
        hyd = {tt: (("supplied_forecast" if tt in raw_set else "interpolated") if tt <= native_end else "extended") for tt in hours if tt > origin_h}
        baro = {tt: (("supplied_forecast" if tt in raw_set else "interpolated") if tt <= native_end else "held_tail") for tt in hours if tt > origin_h}
        extras["forcing_coverage"] = assess_forcing(win, {"hydrodynamics": hyd, "baroclinic_scalars": baro})
    extras["assumptions"] = assumed
    extras["fetched_mb"] = round(fetched / 1e6, 1)
    if problems:
        extras["problems"] = problems
    if args.publish:
        for_checks_only(hours)
        pub = publish(cfg, region_dir, m, edge_sets, hours, now, latest, Path(args.publish), extras=extras, store_path=args.store)
        size = sum(q.stat().st_size for q in pub.rglob("*") if q.is_file())
        print(f"published {pub} ({size / 1e6:.1f} MB)")
    import resource
    print(f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e3:.0f} MB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
