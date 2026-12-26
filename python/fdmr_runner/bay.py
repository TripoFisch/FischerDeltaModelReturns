"""Fetch NOAA's Bay forecast and publish it as the Bay reach (specification 7.3).

    python -m fdmr_runner.bay REGION_DIR WORK_DIR [--publish OUT_DIR] [--days 14]

Reads REGION_DIR/bay.toml. The first run downloads one whole field file, reads
from it where each variable lies (fdmr_plugins.fvcom.layout) and builds the
coarse mesh (fdmr_plugins.fvcom.mesh), kept in WORK_DIR. Every run then makes
sure WORK_DIR holds each hour from `--days` back to the end of the latest
cycle's forecast, each fetched once as a byte range and kept as its fields on
the coarse mesh: the past from nowcasts, which do not change, and the forecast
from the latest cycle, replaced each cycle. With `--publish`, the hours become
a reach in OUT_DIR/<stamp>, with OUT_DIR/latest pointing at it, for the
region's publish step to take in (`--with-reach`).

Every hour is then corrected so that its net flow across the join to the Delta
is DSM2's (fdmr_plugins.fvcom.correct): NOAA's own net flow there is set by its
open tidal boundary upstream, not by the river.

Past NOAA's forecast (48 hours) the Bay is carried on to the end of the Delta's
forecast by a fit of tides plus outflow drift (fdmr_plugins.fvcom.extend),
refitted daily to the archive (`--archive` fetches it) and driven by the
outflow forecast: the latest measured daily outflow (bay.toml [extension]),
moved by however much DSM2's tidally averaged flow across the Delta's join to
the Bay changes after it (`--store`, `--delta`). Temperature and salinity are
held at NOAA's last forecast hour there.

With bay.toml [layers], temperature and salinity are also published in those
layers (issue #122): NOAA's own sigma layers remapped to them conservatively
(fdmr_plugins.layers), corrected as the depth means are, so that their depth
mean is always the published depth-averaged field.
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
from fdmr_plugins.fvcom import extend, fields, mesh
from fdmr_plugins.fvcom.flux import mesh_outflow
from fdmr_plugins.fvcom.layout import Layout, read_layout

from . import coastal_grid as grid_cache
from . import writer

HOUR = 3600
DAY = 86_400
# Hours before the forecast's end over which the extension's non-tidal offset is taken.
ANOMALY_H = 72
# Raised whenever the coarsening changes, so meshes and hours made the old way are made again.
MESH_VERSION = 3  # 3: islands kept as holes, narrow water on NOAA's own nodes, the wind kept (#106, #117, #47)


def stamp(t: int) -> str:
    return writer.folder_name(t)


def load(region_dir: Path) -> dict | None:
    p = region_dir / "bay.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def prepare(cfg: dict, work: Path, cycle: int) -> tuple[Layout, mesh.Coarse, dict]:
    """The file layout and coarse mesh, made once (again if the mesh settings change)."""
    work.mkdir(parents=True, exist_ok=True)
    template = work / "template.nc"
    if not template.exists():
        noaa_ofs.download(noaa_ofs.file_url(cfg["ofs"], cycle, "f", 0), template)
    lay_file = work / "layout.json"
    layout = Layout.from_json(lay_file.read_text(encoding="utf-8")) if lay_file.exists() else None
    if layout is None or not all(n in layout.vars for n in fields.ALL_VARS):  # made before the wind was read
        layout = read_layout(template, fields.ALL_VARS)
        lay_file.write_text(layout.to_json(), encoding="utf-8")
    settings = json.dumps({"mesh": cfg["mesh"], "version": MESH_VERSION}, sort_keys=True)
    mesh_file, made_with = work / "mesh.npz", work / "mesh.settings.json"
    if mesh_file.exists() and made_with.exists() and made_with.read_text(encoding="utf-8") == settings:
        coarse = mesh.Coarse.load(mesh_file)
    else:
        coarse = build_mesh(cfg, template)
        coarse.save(mesh_file)
    if cfg.get("views") and coarse.el_depth is None:  # a mesh made before the views (#111): same mesh, its triangles kept
        coarse.with_triangles(mesh.read_fine(template))
        coarse.save(mesh_file)
        made_with.write_text(settings, encoding="utf-8")
        # Everything held at the old mesh's nodes: hours, forecasts, the archive
        # the extension is fitted to, and the fit itself.
        for old in ("hours", "forecast", "archive"):
            shutil.rmtree(work / old, ignore_errors=True)
        for old in work.glob("extension_fit*.npz"):
            old.unlink()
    edges = mesh.classify(coarse, cfg["mesh"]["open_sea"], cfg["mesh"].get("handoffs", []))
    return layout, coarse, edges


def build_mesh(cfg: dict, template: Path) -> mesh.Coarse:
    """The coarse mesh from NOAA's (bay.toml [mesh]): its triangles east of
    `west_of` (if set) and west of `east_of`, less the region's `land`, with
    narrow water of `native_m2` or more kept on NOAA's own nodes."""
    m = cfg["mesh"]
    fine = mesh.read_fine(template)
    keep = np.all(fine.lon[fine.tri] < m["east_of"], axis=1)
    if "west_of" in m:
        keep &= np.all(fine.lon[fine.tri] > m["west_of"], axis=1)
    land = mesh.on_land(fine, [x["outline"] for x in m.get("land", [])])
    keep &= ~land
    report: list = []
    coarse = mesh.coarsen(fine, keep, m["k"], m["min_m"], m["max_m"], m.get("native_m2"), report)
    print(f"mesh made: {len(coarse.x)} nodes, {len(coarse.tri)} triangles; {land.sum()} of NOAA's triangles cut out as land; "
          f"{len(report)} pieces of narrow water kept on NOAA's own nodes ({sum(r[3] for r in report)} nodes, "
          f"{sum(r[2] for r in report) / 1e6:.1f} km2)", flush=True)
    return coarse


def layer_scheme(cfg: dict, work: Path) -> tuple[np.ndarray, np.ndarray] | None:
    """NOAA's own sigma interfaces (from the whole file kept in WORK_DIR) and
    the published layers' (bay.toml [layers]), or None for a Bay published
    depth-averaged only."""
    lc = cfg.get("layers")
    if not lc:
        return None
    from fdmr_plugins.layers import check_bounds

    return fields.sigma_interfaces(work / "template.nc"), check_bounds(lc["bounds"])


def save_hour(path: Path, f: dict) -> None:
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **f)
    tmp.replace(path)


def view_scheme(cfg: dict, work: Path) -> tuple[np.ndarray, float] | None:
    """NOAA's own sigma interfaces and the surface view's depth (bay.toml
    [views], issue #111), or None for a Bay published without views."""
    vc = cfg.get("views")
    if not vc:
        return None
    return fields.sigma_interfaces(work / "template.nc"), float(vc["surface_m"])


def fetch_hour(cfg: dict, layout: Layout, coarse: mesh.Coarse, t: int, source: tuple[int, str, int], path: Path, quality: bool = True,
               layers: tuple[np.ndarray, np.ndarray] | None = None, views: tuple[np.ndarray, float] | None = None) -> str:
    url = noaa_ofs.file_url(cfg["ofs"], *source)
    lo, hi = layout.span() if quality else layout.span(fields.FLOW_VARS)
    when, f = fields.hour(layout, noaa_ofs.fetch_range(url, lo, hi), lo, coarse, quality, layers if quality else None,
                          views if quality else None)
    if when != t:
        raise ValueError(f"{url} holds {stamp(when)}, not {stamp(t)}: the file layout may have changed")
    if all(n in layout.vars for n in fields.WIND_VARS):
        wlo, whi = layout.span(fields.WIND_VARS)
        f.update(fields.wind_of(layout, noaa_ofs.fetch_range(url, wlo, whi), wlo, coarse))
    save_hour(path, f)
    return url.rsplit("/", 1)[1]


def has_layers(path: Path, bounds: np.ndarray) -> bool:
    """Whether a kept hour holds the published layers, in this scheme."""
    with np.load(path) as d:
        return "layer_bounds" in d.files and len(d["layer_bounds"]) == len(bounds) and np.allclose(d["layer_bounds"], bounds, atol=1e-5)


def add_layers(cfg: dict, layout: Layout, coarse: mesh.Coarse, t: int, source: tuple[int, str, int], path: Path,
               layers: tuple[np.ndarray, np.ndarray]) -> None:
    """A kept hour given the published layers: only temperature and salinity
    fetched again (a third of the bytes), the rest kept as it is."""
    url = noaa_ofs.file_url(cfg["ofs"], *source)
    lo, hi = layout.span(fields.QUALITY_VARS)
    block = noaa_ofs.fetch_range(url, lo, hi)
    if fields.when_of(layout, block, lo) != t:
        raise ValueError(f"{url} does not hold {stamp(t)}: the file layout may have changed")
    with np.load(path) as d:
        f = {k: d[k] for k in d.files}
    f.update(fields.layers_of(layout, block, lo, coarse, *layers))
    save_hour(path, f)


def add_views(cfg: dict, layout: Layout, coarse: mesh.Coarse, t: int, source: tuple[int, str, int], path: Path,
              views: tuple[np.ndarray, float]) -> None:
    """A kept hour given the currents' views (#111): only the flow fetched
    again, the rest kept as it is."""
    url = noaa_ofs.file_url(cfg["ofs"], *source)
    lo, hi = layout.span(fields.FLOW_VARS)
    when, f = fields.hour(layout, noaa_ofs.fetch_range(url, lo, hi), lo, coarse, False, None, views)
    if when != t:
        raise ValueError(f"{url} does not hold {stamp(t)}: the file layout may have changed")
    with np.load(path) as d:
        kept = {k: d[k] for k in d.files}
    kept.update({k: f[k] for k in ("u_views", "v_views")})
    save_hour(path, kept)


def has_views(path: Path) -> bool:
    with np.load(path) as d:
        return "u_views" in d.files


def gather(cfg: dict, work: Path, layout: Layout, coarse: mesh.Coarse, now: int, latest: int, days: int,
           layers: tuple[np.ndarray, np.ndarray] | None = None, views: tuple[np.ndarray, float] | None = None) -> dict[int, Path]:
    """Every hour from `days` back to the end of the latest forecast, fetched if
    missing; with `layers`, a kept hour without the published layers (kept
    before they were published, or in another scheme) is given them."""
    hours_dir, fc_dir = work / "hours", work / "forecast" / stamp(latest)
    hours_dir.mkdir(parents=True, exist_ok=True)
    fc_dir.mkdir(parents=True, exist_ok=True)
    start = (now - days * DAY) // HOUR * HOUR
    want: dict[int, Path] = {}
    todo, upgrade, viewless = [], [], []
    for t in range(start, latest + cfg["forecast_hours"] * HOUR + 1, HOUR):
        path = (hours_dir if t <= latest else fc_dir) / f"{stamp(t)}.npz"
        want[t] = path
        if not path.exists():
            todo.append((t, noaa_ofs.source_of(t, cfg["cycles"], latest), path))
        else:
            if layers is not None and not has_layers(path, layers[1]):
                upgrade.append((t, noaa_ofs.source_of(t, cfg["cycles"], latest), path))
            if views is not None and not has_views(path):
                viewless.append((t, noaa_ofs.source_of(t, cfg["cycles"], latest), path))
    failed = 0
    with ThreadPoolExecutor(4) as pool:
        futures = {pool.submit(fetch_hour, cfg, layout, coarse, t, src, p, True, layers, views): t for t, src, p in todo}
        futures.update({pool.submit(add_layers, cfg, layout, coarse, t, src, p, layers): t for t, src, p in upgrade})
    with ThreadPoolExecutor(4) as pool:  # after the layers: both rewrite the same files
        futures.update({pool.submit(add_views, cfg, layout, coarse, t, src, p, views): t for t, src, p in viewless})
        for fut, t in futures.items():
            try:
                fut.result()
            except Exception as e:  # one missing hour must not stop the rest
                failed += 1
                print(f"{stamp(t)} FAILED {e}", flush=True)
    print(f"hours: {len(want)} wanted, {len(todo)} fetched, {len(upgrade)} given layers and {len(viewless)} given views, {failed} failed", flush=True)
    # Older forecasts and hours long past are not needed again.
    for old in (work / "forecast").iterdir():
        if old != fc_dir:
            shutil.rmtree(old, ignore_errors=True)
    for p in hours_dir.glob("*.npz"):
        if p.stem < stamp(start - 2 * DAY):
            p.unlink()
    return {t: p for t, p in want.items() if p.exists()}


def archive(cfg: dict, work: Path, layout: Layout, coarse: mesh.Coarse, latest: int, days: int, every_h: int) -> int:
    """The flow every `every_h` hours over the `days` before the latest cycle, from
    NOAA's archive of nowcasts, for fitting the extension (fdmr_plugins.fvcom.extend).
    Kept in WORK_DIR/archive, fetched once each. Returns how many are held."""
    adir = work / "archive"
    adir.mkdir(parents=True, exist_ok=True)
    step = every_h * HOUR
    first = (latest - days * DAY) // step * step
    todo = [(t, adir / f"{stamp(t)}.npz") for t in range(first, latest + 1, step) if not (adir / f"{stamp(t)}.npz").exists()]
    failed = 0
    with ThreadPoolExecutor(4) as pool:
        futures = {pool.submit(fetch_hour, cfg, layout, coarse, t, noaa_ofs.source_of(t, cfg["cycles"], latest), p, False): t for t, p in todo}
        for k, (fut, t) in enumerate(futures.items()):
            try:
                fut.result()
            except Exception as e:  # a missing hour leaves a gap, not a stop
                failed += 1
                print(f"archive {stamp(t)} FAILED {e}", flush=True)
            if k % 200 == 199:
                print(f"archive: {k + 1} of {len(todo)}", flush=True)
    for p in adir.glob("*.npz"):
        if p.stem < stamp(first):
            p.unlink()
    held = len(list(adir.glob("*.npz")))
    print(f"archive: {len(todo) - failed} fetched, {failed} failed, {held} held", flush=True)
    return held


def daily_outflow(store_path: str, o: dict, t0: int, t1: int) -> tuple[list[tuple[int, float]], int]:
    """The measured daily outflow from t0: (day start, m3/s) for each day held,
    and the end of the last day held. CDEC stamps a daily value at the start of
    its day in Pacific Standard Time."""
    from fdmr_store import Store

    s = Store(store_path)
    vals = [(v.t, v.value) for v in s.values(o["source"], o["site"], o["parameter"], t0 - 2 * DAY, t1 + 1, present=True)]
    s.close()
    if not vals:
        raise ValueError(f"no outflow record for {o['site']}")
    return vals, vals[-1][0] + DAY


def on_hours(days: list[tuple[int, float]], t: np.ndarray) -> np.ndarray:
    """Daily values held through each day, at times t; held at the last past its end."""
    starts = np.array([d for d, _ in days])
    q = np.array([v for _, v in days])
    return q[np.clip(np.searchsorted(starts, t, side="right") - 1, 0, len(q) - 1)]


def flow_stack(files: list, wind_node: int | None = None) -> tuple[dict[str, np.ndarray], np.ndarray | None]:
    """u, v and level from hour files (or hours held as dicts), stacked (hours
    x nodes), each file read and closed; with `wind_node`, NOAA's wind there
    too (hours x 2, m/s; None unless every hour holds it)."""
    out: dict[str, list] = {"u": [], "v": [], "level": []}
    wind: list | None = [] if wind_node is not None else None
    for f in files:
        d = f if isinstance(f, dict) else np.load(f)
        try:
            keys = d.keys() if isinstance(d, dict) else d.files
            for k in out:
                out[k].append(d[k])
            if wind is not None:
                if "wind_u" in keys:
                    wind.append((float(d["wind_u"][wind_node]), float(d["wind_v"][wind_node])))
                else:
                    wind = None
        finally:
            if not isinstance(d, dict):
                d.close()
    return {k: np.stack(v) for k, v in out.items()}, (np.array(wind) if wind else None)


def wind_node(cfg: dict, coarse: mesh.Coarse) -> int | None:
    """The node nearest the place whose wind drives the extension's wind term (bay.toml [extension.wind])."""
    w = cfg.get("extension", {}).get("wind")
    if not w:
        return None
    return int(np.argmin(np.hypot((coarse.lon - w["lon"]) * np.cos(np.radians(w["lat"])), coarse.lat - w["lat"])))


def forecast_wind(store_path: str, w: dict, t: np.ndarray) -> np.ndarray:
    """The Weather Service's forecast wind at the region's place (bay.toml
    [extension.wind] forecast, its grid cell), eastward and northward (m/s),
    at times t; NaN where it has none."""
    from fdmr_adapters.noaa_weather import NWS_FORECAST
    from fdmr_store import Store

    fc = w["forecast"]
    site = f"{fc['office']}/{fc['x']},{fc['y']}"
    s = Store(store_path)
    sp = {v.t: v.value for v in s.values(NWS_FORECAST, site, "wind_speed", int(t[0]), int(t[-1]) + 1, present=True)}
    dr = {v.t: v.value for v in s.values(NWS_FORECAST, site, "wind_direction", int(t[0]), int(t[-1]) + 1, present=True)}
    s.close()
    out = np.full((len(t), 2), np.nan)
    for i, tt in enumerate(np.asarray(t).tolist()):
        if tt in sp and tt in dr:
            a = np.radians(dr[tt])  # the direction it blows from
            out[i] = (-sp[tt] * np.sin(a), -sp[tt] * np.cos(a))
    return out


def wind_series(fit: extend.Fit, held: np.ndarray | None, ahead: np.ndarray, t_held: np.ndarray, t_ahead: np.ndarray) -> np.ndarray:
    """The extension's wind regressor (extend.remembered) at t_held then t_ahead:
    NOAA's own wind over the hours held, then the forecast wind ahead (NaN where
    none), and past the forecast's last value the record's mean pseudo-stress,
    approached with the fit's memory."""
    raw = np.concatenate([held if held is not None else np.full((len(t_held), 2), np.nan), ahead])
    known = np.isfinite(raw).all(axis=1)
    stress = extend.pseudo_stress(raw[:, 0], raw[:, 1])
    if known.any():
        stress[np.arange(len(raw)) > np.flatnonzero(known).max()] = fit.wind_mean
    else:
        stress[:] = fit.wind_mean
    return extend.remembered(np.concatenate([t_held, t_ahead]), stress, fit.memory_h)


def refit(cfg: dict, work: Path, store_path: str, now: int, coarse: mesh.Coarse | None = None) -> extend.Fit | None:
    """The extension's fit, made again when a day old: the archive against the
    outflow, and the wind (bay.toml [extension.wind]) where the archive holds
    it. Each refit with the wind also scores the wind term on the last weeks,
    held out (extend.held_out), kept beside the fit as extension_check.json."""
    path = work / "extension_fit.npz"
    if path.exists() and path.stat().st_mtime > now - 20 * HOUR:
        return extend.Fit.load(path)
    files = sorted((work / "archive").glob("*.npz"))
    if len(files) < 30 * 12:
        print(f"extension: only {len(files)} archived hours; not fitted", flush=True)
        return extend.Fit.load(path) if path.exists() else None
    ts = np.array([int(datetime.strptime(f.stem, "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()) for f in files])
    days, _ = daily_outflow(store_path, cfg["extension"]["outflow"], int(ts.min()), int(ts.max()))
    t0 = time.time()
    w = cfg["extension"].get("wind")
    stack, wind = flow_stack(files, wind_node(cfg, coarse) if coarse is not None else None)
    q = on_hours(days, ts)
    stress = extend.pseudo_stress(wind[:, 0], wind[:, 1]) if wind is not None else None
    f = extend.fit(ts, q, stack, wind=stress, memory_h=w["memory_h"] if w and stress is not None else None)
    f.save(path)
    print(f"extension: fitted {len(ts)} archived hours in {time.time() - t0:.0f} s{' with the wind' if f.has_wind else ''}; "
          "median share of variance explained: " + ", ".join(f"{k} {np.median(v):.3f}" for k, v in f.skill.items()), flush=True)
    if f.has_wind:
        days_out = w.get("test_days", 28)
        check = {"memory_h": w["memory_h"], "test_days": days_out, "scores": extend.held_out(ts, q, stack, stress, w["memory_h"], days_out),
                 "other_memories": {str(m): extend.held_out(ts, q, stack, stress, m, days_out) for m in w.get("try_memory_h", [])}}
        (work / "extension_check.json").write_text(json.dumps(check), encoding="utf-8")
        print(f"extension: the wind term on the last {days_out} days, held out: {check['scores']}", flush=True)
    return f


def crossings(join: dict) -> list[dict]:
    """Every place the network crosses into the mesh (fdmr_runner.handoff):
    its cuts, and any junction serving as one (a junction is a cut at its
    channel's end)."""
    out = [dict(c) for c in join.get("cuts", [])]
    for j in join.get("junctions", []):
        out.append({"element": j["element"], "at": float(j["fraction"]), "inside": "down" if j["fraction"] == 1 else "up",
                    "x": j["x"], "y": j["y"]})
    return out


def dsm2_cut_flows(delta_dir: Path, join: dict) -> tuple[np.ndarray, np.ndarray]:
    """DSM2's flow into the mesh at each crossing (m3/s, Delta to Bay
    positive), at its published steps: (times, flows[step, crossing]). A
    channel's flow at a place along it is taken linear between its two ends."""
    import fdmr_py

    cr = crossings(join)
    ts, qs = [], []
    for f in sorted((delta_dir / network_id(delta_dir)).glob("*.fdf")):
        if f.name.count(".") > 1:  # .nodes, .links, .quality
            continue
        _, _, n, _, steps, t0, step, flds = fdmr_py.read_field_file(str(f))
        get = {name: np.asarray(v, dtype=float).reshape(steps, n) for name, _, v in flds}
        q = np.zeros((steps, len(cr)))
        for k, c in enumerate(cr):
            e, a = c["element"], c["at"]
            along = get["flow_up"][:, e] * (1 - a) + get["flow_down"][:, e] * a  # positive downstream
            q[:, k] = along if c["inside"] == "down" else -along
        ts.append(t0 + step * np.arange(steps))
        qs.append(q)
    return np.concatenate(ts), np.concatenate(qs)


def dsm2_outflow(delta_dir: Path, join: dict, tidal: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """DSM2's flow from the Delta into the Bay across the join (m3/s; with
    `tidal`, tidally filtered, fdmr_plugins.fvcom.correct.tidal_mean), at its
    published steps: the sum over the crossings (dsm2_cut_flows). Near the
    record's ends the nearest full-window mean is held: the Bay's outflow
    correction needs a value at every step, and its ends are the forecast's,
    where it fades anyway (not "missing" as X2 and the skill scores use, #71)."""
    t, q = dsm2_cut_flows(delta_dir, join)
    q = q.sum(axis=1)
    if not tidal or len(t) < 2:
        return t, q
    from fdmr_plugins.fvcom.correct import tidal_mean

    return t, tidal_mean(q, HOUR / (t[1] - t[0]))


def network_id(net_dir: Path) -> str | None:
    """The id of the network reach published in `net_dir` (its reach.json):
    the mesh's handoff edges toward it are keyed by it too (bay.toml
    [[mesh.handoffs]] id), so no reach's name is written into this code (#68)."""
    f = Path(net_dir) / "reach.json"
    return json.loads(f.read_text(encoding="utf-8"))["id"] if f.exists() else None


def has_network(net_dir: Path) -> bool:
    """Whether a network reach is published in `net_dir`, with its geometry."""
    nid = network_id(net_dir)
    return nid is not None and (Path(net_dir) / "geometry" / f"{nid}.json").exists()


def join_of(delta_dir: Path, coarse: mesh.Coarse, reach: str, edges: dict) -> dict:
    """The join between the network reach published in `delta_dir` and this mesh."""
    from .handoff import network_to_mesh

    nid = network_id(delta_dir)
    net = json.loads((delta_dir / "geometry" / f"{nid}.json").read_text(encoding="utf-8"))
    return network_to_mesh(nid, net, reach, mesh.geometry(coarse, reach, edges))


def add_cut_edges(coarse: mesh.Coarse, edges: dict, join: dict, near_m: float) -> dict:
    """Keep configured river mouths and open one shore face per other slough
    crossing. A radius around a cut can include both banks of a narrow slough.
    Midpoint ownership agrees with match_crossings, including at adjacent cuts.
    Use point-to-segment distance to find the face the channel actually enters."""
    reach = join["from"]
    pts = np.array([[c["x"], c["y"]] for c in crossings(join)])
    if not len(pts):
        return edges
    mouth = edges.get(reach, [])
    other = {tuple(sorted(e)) for name, es in edges.items() if name != reach for e in es}
    bank = np.array([e for e in mesh.boundary_edges(coarse.tri).tolist() if tuple(e) not in other])
    if not len(bank):
        return edges
    configured = {tuple(sorted(e)) for e in mouth}
    given = np.array([tuple(e) in configured for e in bank])
    xy = np.column_stack((coarse.x, coarse.y))
    a, b = xy[bank[:, 0]], xy[bank[:, 1]]
    side = b - a
    mid = (a + b) / 2
    owner = np.linalg.norm(mid[:, None] - pts, axis=2).argmin(axis=1)
    extra = []
    for k, pt in enumerate(pts):
        candidates = np.flatnonzero(owner == k)
        if not len(candidates):
            continue
        v = side[candidates]
        offset = pt - a[candidates]
        t = np.clip((offset * v).sum(axis=1) / (v * v).sum(axis=1), 0, 1)
        dist = np.linalg.norm(offset - t[:, None] * v, axis=1)
        nearest = dist.argmin()
        if dist[nearest] <= near_m and not given[candidates[nearest]]:
            extra.append(bank[candidates[nearest]].tolist())
    return {**edges, reach: mouth + extra}




def overlap(coarse: mesh.Coarse, edges: dict, hours: dict[int, Path], delta_dir: Path, reach: str, now: int) -> dict:
    """Where the two models meet (specification 7.4): their flows across the
    join over the past days both hold, Delta to Bay positive. `net` is the mean
    (m3/s), `tidal` the standard deviation about it (m3/s, the size of the tide)."""
    jn = join_of(delta_dir, coarse, reach, edges)
    td, qd = dsm2_outflow(delta_dir, jn)
    past = {t: p for t, p in hours.items() if t <= now}
    tm, qm = mesh_outflow(coarse, edges.get(network_id(delta_dir), []), past)
    qm = -qm  # out of the mesh is into the Delta; Delta to Bay positive
    lo, hi = max(td.min(), tm.min()), min(td.max(), tm.max())
    pick_d, pick_m = (td >= lo) & (td <= hi), (tm >= lo) & (tm <= hi)
    if pick_d.sum() < 100 or pick_m.sum() < 25:
        return {}
    dsm2 = qd[pick_d]
    noaa = qm[pick_m]
    utc = lambda x: datetime.fromtimestamp(int(x), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")  # noqa: E731
    out = {
        "where": f"the join from the network reach to {reach}", "from": utc(lo), "to": utc(hi),
        "dsm2": {"net": round(float(dsm2.mean()), 1), "tidal": round(float(dsm2.std()), 1)},
        "noaa": {"net": round(float(noaa.mean()), 1), "tidal": round(float(noaa.std()), 1)},
    }
    print(f"overlap at the join, {out['from']} to {out['to']}: net DSM2 {out['dsm2']['net']}, NOAA {out['noaa']['net']} m3/s; "
          f"tidal DSM2 {out['dsm2']['tidal']}, NOAA {out['noaa']['tidal']} m3/s", flush=True)
    return out


def compare_days(model: dict[int, float], measured: dict[int, float], dry: dict[int, bool]) -> dict:
    """Daily model against daily measured values on the days both have: the
    means and their difference, over all days and split into dry and wet days
    (a day with no `dry` entry counts in all days only). A daily mean swings
    with the spring-neap filling and draining of the water, so a split with
    fewer than `MIN_SPLIT_DAYS` days gives only its count."""
    def summary(days: list[int], least: int = 1) -> dict:
        if len(days) < max(least, 1):
            return {"days": len(days)}
        m, g = np.array([model[d] for d in days]), np.array([measured[d] for d in days])
        return {"days": len(days), "model_mean": round(float(m.mean()), 1), "measured_mean": round(float(g.mean()), 1),
                "difference": round(float((m - g).mean()), 1)}

    both = sorted(d for d in model if d in measured and np.isfinite(model[d]) and np.isfinite(measured[d]))
    return {"all": summary(both), "dry": summary([d for d in both if dry.get(d) is True], MIN_SPLIT_DAYS),
            "wet": summary([d for d in both if dry.get(d) is False], MIN_SPLIT_DAYS)}


MIN_SPLIT_DAYS = 5  # a dry or wet split with fewer days than this gives only its count, not a mean (FDMR's choice)


def outflow_checks(cfg: dict, delta_dir: Path, jn: dict, store_path: str, now: int) -> list[dict]:
    """The network's net outflow across the join (tidally filtered, daily
    means over the days published) against each measured outflow in bay.toml
    [[outflow_checks]], split by whether the day was dry (bay.toml
    [outflow_dry]: a daily series at or above zero on a dry day)."""
    from fdmr_store import Store

    from .delta import pst_midnight

    td, qd = dsm2_outflow(delta_dir, jn, tidal=True)
    days = range(pst_midnight(int(td[0])) + DAY, min(pst_midnight(now), int(td[-1]) - DAY) + 1, DAY)
    model = {}
    for d in days:
        sel = (td >= d) & (td < d + DAY)
        if sel.sum() >= 18 * 4:
            model[d] = float(qd[sel].mean())
    store = Store(store_path)
    dc = cfg.get("outflow_dry")
    dry = {}
    if dc:
        for v in store.values(dc["source"], dc["site"], dc["parameter"], days.start, days.stop):
            if v.value is not None:
                dry[v.t] = v.value >= 0
    out = []
    for c in cfg.get("outflow_checks", []):
        meas = {v.t: v.value for v in store.values(c["source"], c["site"], c["parameter"], days.start, days.stop, present=True)}
        r = {"name": c["name"], "site": c["site"], **compare_days(model, meas, dry)}
        out.append(r)
        a = r["all"]
        if a["days"]:
            print(f"outflow check, {c['name']}: {a['days']} days, network {a['model_mean']} against {a['measured_mean']} m3/s"
                  + (f"; dry days {r['dry']['model_mean']} against {r['dry']['measured_mean']}" if "model_mean" in r["dry"] else ""), flush=True)
    store.close()
    return out


def correct_outflow(coarse: mesh.Coarse, edges: dict, hours: dict[int, Path | dict], delta_dir: Path, reach: str) -> tuple[dict[int, dict], dict]:
    """Every hour, with flows added so that the mesh's flow through the join by
    each crossing is the network's flow in that channel there, at that hour,
    tide and net alike (specification 7.4): the same water crosses from both
    sides, in the same direction, at every crossing, so parcels and flow
    particles pass without piling up or thinning out, and no circulation
    through the join (in by one channel, out by another) survives. Each
    handoff edge counts toward its nearest crossing. The hourly added flow carries
    the crossing residuals through the wet cross-sections to the open sea.
    Boundary-node velocities recover the specified edge-normal discharges. The mesh's tides elsewhere are its own. Returns the hours and a
    summary: per crossing and in total, both models' net and tidal flow before
    the correction, how often they ran opposite ways, and what was added."""
    from fdmr_plugins.fvcom.correct import match_crossings

    jn = join_of(delta_dir, coarse, reach, edges)
    cr = crossings(jn)
    net = json.loads((delta_dir / "geometry" / f"{network_id(delta_dir)}.json").read_text(encoding="utf-8"))
    ts = np.array(sorted(hours))
    data = {tt: (hours[tt] if isinstance(hours[tt], dict) else dict(np.load(hours[tt]))) for tt in ts}
    td, Q = dsm2_cut_flows(delta_dir, jn)
    m = match_crossings(coarse, edges[network_id(delta_dir)], edges["open"], np.array([[c["x"], c["y"]] for c in cr]), data, ts, td, Q)
    data, seg, active, noaa, target, after, added_speed, compare = (
        m["data"], m["seg"], m["active"], m["noaa"], m["target"], m["after"], m["added_speed"], m["compare"])

    per = []
    for k, s in enumerate(active):
        c = cr[s]
        per.append({"channel": net["elements"][c["element"]]["id"], "lon": c.get("lon"), "lat": c.get("lat"),
                    "edges": int((seg == s).sum()), **compare(noaa[:, k], target[:, k]),
                    "largest_miss": round(float(np.abs(after[:, k] - target[:, k]).max()), 2)})
    unmatched = [net["elements"][cr[s]["element"]]["id"] for s in range(len(cr)) if s not in active]
    total = compare(noaa.sum(axis=1), target.sum(axis=1))
    added = target.sum(axis=1) - noaa.sum(axis=1)
    summary = {
        **total,
        "method": "hourly depth-weighted potential flow with conservative boundary velocities",
        "added_mean": round(float(added.mean()), 1), "added_range": [round(float(added.min()), 1), round(float(added.max()), 1)],
        "largest_miss": round(float(np.abs(after - target).max()), 2), "largest_added_speed": round(added_speed, 3),
        "crossings": per, "crossings_without_edges": unmatched,
    }
    print(f"outflow correction: {len(active)} crossings matched hour by hour (largest miss {summary['largest_miss']} m3/s, "
          f"largest current added {summary['largest_added_speed']} m/s); in total, net NOAA {total['noaa_net']} m3/s seaward, "
          f"DSM2 {total['dsm2_net']}; tide NOAA {total['noaa_tidal']}, DSM2 {total['dsm2_tidal']}", flush=True)
    for p in per:
        print(f"  channel {p['channel']}: before, net NOAA {p['noaa_net']}, DSM2 {p['dsm2_net']}; tide {p['noaa_tidal']} against "
              f"{p['dsm2_tidal']} (correlation {p['tidal_correlation']}); opposite ways {p['opposite_share']:.0%} of the time", flush=True)
    return data, summary


def station_daily(store, st: dict, params: list[str], to_value, days: list[int]) -> np.ndarray:
    """A station's daily mean (by day start, PST) over its sensors: each
    sensor's own daily mean, then the mean of those; NaN where no sensor has
    18 or more hours of the day."""
    out = np.full(len(days), np.nan)
    for i, d in enumerate(days):
        means = []
        for p in params:
            vs = [(v.t, v.value) for v in store.values(st["source"], st["site"], p, d, d + DAY - 1, present=True)]
            if len({t // HOUR for t, _ in vs}) >= 18:
                means.append(float(np.mean(to_value(np.array([v for _, v in vs])))))
        if means:
            out[i] = float(np.mean(means))
    return out


def network_quality(delta_dir: Path, join: dict, field: str) -> tuple[np.ndarray, np.ndarray] | None:
    """The network's value of a water-quality field in each crossing's channel,
    at its published steps: (times, values[step, crossing]); None without it."""
    import fdmr_py

    cr = crossings(join)
    ts, vs = [], []
    for f in sorted((delta_dir / network_id(delta_dir)).glob("*.quality.fdf")):
        _, _, n, _, steps, t0, step, flds = fdmr_py.read_field_file(str(f))
        got = {name: np.asarray(v, dtype=float).reshape(steps, n) for name, _, v in flds}
        if field not in got:
            return None
        ts.append(t0 + step * np.arange(steps))
        vs.append(got[field][:, [c["element"] for c in cr]])
    return (np.concatenate(ts), np.concatenate(vs)) if ts else None


def seam_quality(data: dict[int, dict], coarse: mesh.Coarse, delta_dir: Path, join: dict, fields: tuple[str, ...], seam_m: float) -> dict:
    """The mesh's water quality made to meet the network's at the join, hour by
    hour: at each crossing's nearest node the mesh takes the network's value
    in that channel, and the difference fades out along the water over
    `seam_m` (weight (1 - d/seam_m)^2, the crossings' shares summed and kept
    to at most 1). Returns, per field, the mean step across each crossing
    before and after."""
    from fdmr_plugins.fvcom.correct import seam

    cr = crossings(join)
    if not cr:
        return {}
    nodes = [int(np.argmin(np.hypot(coarse.x - c["x"], coarse.y - c["y"]))) for c in cr]
    series = {f: nq for f in fields if (nq := network_quality(delta_dir, join, f)) is not None}
    out = seam(data, coarse, nodes, series, seam_m)
    for field, r in out.items():
        b = np.array([np.nan if x is None else x for x in r["step_before"]], dtype=float)
        a = np.array([np.nan if x is None else x for x in r["step_after"]], dtype=float)
        print(f"{field} seam at the join: mean step across the crossings {np.nanmean(b):.2f} before, {np.nanmean(a):.2f} after "
              f"(largest {np.nanmax(b):.2f} before)", flush=True)
    return out


def fetch_radar(cfg: dict, hours: dict, now: int, cache: Path | None = None, cc: dict | None = None):
    """The radar's surface currents for every past hour the mesh has, at most
    [currents_check] hours (or those of `cc`, an entry of [[currents_checks]]).
    Fetch through the explicit provider order, keeping each provider's cache
    and freshness evidence separate. The cycle starts this as soon as the
    hours are gathered and the corrections run while it waits."""
    from fdmr_adapters import hfradar

    cc = cc if cc is not None else cfg["currents_check"]
    past = sorted(tt for tt in hours if tt <= now)
    want = min(int((now - past[0]) // HOUR) + 2, cc.get("hours", 24 * 16))
    return hfradar.fetch_configured(cc, want, cache)


def currents_check(cfg: dict, coarse: mesh.Coarse, hours: dict[int, Path | dict], now: int, radar=None,
                   cache: Path | None = None, cc: dict | None = None) -> dict | None:
    """The mesh's currents against high-frequency radar's measured surface
    currents (bay.toml [currents_check], or the entry `cc` of
    [[currents_checks]]), every past hour both have, at each radar cell with
    data at least half the hours and a mesh node within `near_m`. The radar
    sees the top metre or so; the mesh's currents are averaged over the depth,
    so the radar's run faster in a typical profile. Gives the mean speeds, the
    RMS of the vector difference, and the complex correlation (Kundu 1976,
    ref:kundu1976: its magnitude, 0 to 1, and the angle the mesh's currents
    turn from the radar's, degrees anticlockwise); with `regions` (each a
    `name` and a `box`: south, north, west, east), the same for the cells in
    each (issue #106)."""
    cc = cc if cc is not None else cfg.get("currents_check")
    if not cc:
        return None
    past = sorted(tt for tt in hours if tt <= now)
    if not past:
        return None
    r = radar or fetch_radar(cfg, hours, now, cache)
    observation = {"observation_provenance": r.provenance} if getattr(r, "provenance", None) else {}
    ok = np.isfinite(r.u) & np.isfinite(r.v)
    share = ok.mean(axis=0)
    cells = [(iy, ix) for iy, ix in zip(*np.where(share >= 0.5))]
    near_m = cc.get("near_m", 400.0)
    pairs_r, pairs_m, used, where, pairs_s = [], [], set(), [], []
    node_of = {}
    for iy, ix in cells:
        d = np.hypot((coarse.lon - r.lon[ix]) * np.cos(np.radians(r.lat[iy])), coarse.lat - r.lat[iy]) * fdmr_geo.M_PER_DEG
        k = int(np.argmin(d))
        if d[k] <= near_m:
            node_of[(iy, ix)] = k
    if not node_of:
        return {"cells": 0, "note": "no radar cell lies near a mesh node", **observation}
    times = {int(round(t / HOUR)) * HOUR: i for i, t in enumerate(r.t)}
    for tt in past:
        i = times.get(int(tt))
        if i is None:
            continue
        h = hours[tt] if isinstance(hours[tt], dict) else dict(np.load(hours[tt]))
        if "u" not in h:
            continue
        for (iy, ix), k in node_of.items():
            if ok[i, iy, ix]:
                pairs_r.append(complex(r.u[i, iy, ix], r.v[i, iy, ix]))
                pairs_m.append(complex(float(h["u"][k]), float(h["v"][k])))
                # The surface view (#111), where the hour has it: what the radar sees.
                pairs_s.append(complex(float(h["u_views"][0][k]), float(h["v_views"][0][k])) if "u_views" in h else np.nan)
                used.add(tt)
                where.append((r.lat[iy], r.lon[ix]))
    if not pairs_r:
        return {"cells": len(node_of), "hours": 0, "note": "no hour in common", **observation}
    from fdmr_plugins.fvcom.correct import vector_skill

    wr, wm, at = np.array(pairs_r), np.array(pairs_m), np.array(where)
    ws = np.array(pairs_s, dtype=complex)
    has_s = np.isfinite(ws)
    out = {"cells": len(node_of), "hours": len(used), **vector_skill(wr, wm), "source": f"{cc['server']} {cc['dataset']}",
           **observation}
    if has_s.sum() >= 24:  # the surface view against the same radar, beside the depth mean's (#111)
        out["surface_view"] = vector_skill(wr[has_s], ws[has_s])
    if cc.get("name"):
        out = {"name": cc["name"], **out}
    regions = []
    for g in cc.get("regions", []):
        s_, n_, w_, e_ = g["box"]
        sel = (at[:, 0] >= s_) & (at[:, 0] <= n_) & (at[:, 1] >= w_) & (at[:, 1] <= e_)
        cells = sum(1 for (iy, ix) in node_of if s_ <= r.lat[iy] <= n_ and w_ <= r.lon[ix] <= e_)
        r_ = {"name": g["name"], "cells": cells, **(vector_skill(wr[sel], wm[sel]) if sel.sum() >= 24 else {"pairs": int(sel.sum())})}
        if (sel & has_s).sum() >= 24:
            r_["surface_view"] = vector_skill(wr[sel & has_s], ws[sel & has_s])
        regions.append(r_)
    if regions:
        out["regions"] = regions
    return out


def compare_levels(model: np.ndarray, measured: np.ndarray) -> dict:
    """Two hourly water-level series at the same hours, each about its own
    mean (their datums differ: NOAA's mesh level is its model's own, a tide
    station's is its MLLW): the hours, each one's standard deviation (the size
    of the tide), their correlation, the RMS of the difference, and the
    difference of their means (datum and bias together, for the record)."""
    a, b = np.asarray(model, dtype=float), np.asarray(measured, dtype=float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    if len(a) < 24:
        return {"hours": int(len(a))}
    da, db = a - a.mean(), b - b.mean()
    return {"hours": int(len(a)), "model_sd": round(float(da.std()), 3), "measured_sd": round(float(db.std()), 3),
            "correlation": round(float(np.corrcoef(da, db)[0, 1]), 3), "rms_difference": round(float(np.sqrt(np.mean((da - db) ** 2))), 3),
            "mean_difference": round(float(a.mean() - b.mean()), 3)}


def level_checks(cfg: dict, coarse: mesh.Coarse, hours: dict[int, Path | dict], now: int, store_path: str) -> list[dict]:
    """The mesh's water level against each tide station in bay.toml
    [[level_checks]] (issue #106: the tide at the open coast), at the node
    nearest it, every past hour both have (compare_levels). A station more
    than `near_m` from every node is reported as such."""
    from fdmr_store import Store

    past = sorted(tt for tt in hours if tt <= now)
    out = []
    if not past:
        return out
    store = Store(store_path)
    for c in cfg.get("level_checks", []):
        d = np.hypot((coarse.lon - c["lon"]) * np.cos(np.radians(c["lat"])), coarse.lat - c["lat"]) * fdmr_geo.M_PER_DEG
        k = int(np.argmin(d))
        r = {"name": c["name"], "site": c["site"], "node_m": round(float(d[k]))}
        if d[k] > c.get("near_m", 1500.0):
            out.append({**r, "note": "no mesh node near the station"})
            continue
        meas = {v.t: v.value for v in store.values(c["source"], c["site"], c.get("parameter", "water_level"), past[0], past[-1] + 1, present=True)}
        ts = [tt for tt in past if tt in meas]
        model = []
        for tt in ts:
            h = hours[tt]
            if isinstance(h, dict):
                model.append(float(h["level"][k]))
            else:
                with np.load(h) as z:
                    model.append(float(z["level"][k]))
        r.update(compare_levels(np.array(model), np.array([meas[tt] for tt in ts])))
        out.append(r)
        if "correlation" in r:
            print(f"level check, {c['name']}: {r['hours']} hours, correlation {r['correlation']}, tide {r['model_sd']} m against "
                  f"{r['measured_sd']} m measured, RMS difference {r['rms_difference']} m", flush=True)
    store.close()
    return out


BOTTOM_SENSORS = ("specific_conductance_bottom", "specific_conductance_lower")  # a station's sensor near the bed


def bed_checks(cfg: dict, coarse: mesh.Coarse, hours: dict[int, Path | dict], now: int, store_path: str) -> list[dict]:
    """Salinity near the bed: the mesh's bed layer (`salinity_layers`, its last)
    against each [quality] station's sensor near the bed (issue #111), day by
    day over the past days both have, beside the depth mean against the same
    sensor. Conductance is turned to salinity by PSS-78. Per station: days,
    the measured and modelled means and their difference, bed layer and depth
    mean alike."""
    from fdmr_plugins.salinity import from_conductance
    from fdmr_store import Store

    from .delta import pst_midnight

    past = sorted(tt for tt in hours if tt <= now)
    sts = [st for st in cfg.get("quality", {}).get("stations", []) if any(p in BOTTOM_SENSORS for p in st.get("conductance", []))]
    if not past or not sts:
        return []
    days = list(range(pst_midnight(int(past[0])) + DAY, pst_midnight(now) - DAY + 1, DAY))
    data = {tt: (hours[tt] if isinstance(hours[tt], dict) else dict(np.load(hours[tt]))) for tt in past}
    conv = from_conductance
    store = Store(store_path)
    out = []
    for st in sts:
        d = np.hypot((coarse.lon - st["lon"]) * np.cos(np.radians(st["lat"])), coarse.lat - st["lat"]) * fdmr_geo.M_PER_DEG
        k = int(np.argmin(d))
        if d[k] > cfg["quality"].get("near_m", 2000.0):
            continue
        meas = station_daily(store, st, [p for p in st["conductance"] if p in BOTTOM_SENSORS], conv, days)
        bed, mean = np.full(len(days), np.nan), np.full(len(days), np.nan)
        for i, d0 in enumerate(days):
            hs = [data[tt] for tt in past if d0 <= tt < d0 + DAY and "salinity_layers" in data[tt]]
            if len(hs) >= 18:
                bed[i] = np.mean([h["salinity_layers"][-1][k] for h in hs])
                mean[i] = np.mean([h["salinity"][k] for h in hs])
        ok = np.isfinite(meas) & np.isfinite(bed)
        r = {"name": st["name"], "site": st["site"], "days": int(ok.sum())}
        if ok.sum():
            r.update({"measured_bed": round(float(meas[ok].mean()), 2), "model_bed": round(float(bed[ok].mean()), 2),
                      "bed_difference": round(float((bed[ok] - meas[ok]).mean()), 2),
                      "model_mean": round(float(mean[ok].mean()), 2), "mean_difference": round(float((mean[ok] - meas[ok]).mean()), 2)})
            print(f"bed check, {st['name']}: {r['days']} days, near the bed measured {r['measured_bed']} psu, bed layer "
                  f"{r['model_bed']} ({r['bed_difference']:+.2f}), depth mean {r['model_mean']} ({r['mean_difference']:+.2f})", flush=True)
        out.append(r)
    store.close()
    return out


def correct_quality(cfg: dict, coarse: mesh.Coarse, hours: dict[int, Path | dict], store_path: str) -> tuple[dict[int, dict], dict]:
    """The Bay's salinity and temperature corrected by the stations' measured
    misfit (bay.toml [quality]): each day, at each station, the measured daily
    mean less the model's at the station's node; spread over the mesh along the
    water (fdmr_plugins.fvcom.correct.spread); moved smoothly from day to day,
    and past the last measured day held at each station's mean misfit over its
    last three. The summary gives, per station, the mean misfit before and the
    mean miss left when the station itself is left out (an honest check: the
    correction there is made from the other stations alone)."""
    from fdmr_plugins.salinity import from_conductance
    from fdmr_plugins.fvcom.correct import station_correction, water_distances
    from fdmr_store import Store

    q = cfg["quality"]
    ts = np.array(sorted(hours))
    data = {tt: (hours[tt] if isinstance(hours[tt], dict) else dict(np.load(hours[tt]))) for tt in ts}
    have = [tt for tt in ts if "salinity" in data[tt] and "temperature" in data[tt]]
    store = Store(store_path)
    sts, nodes = [], []
    for st in q["stations"]:
        d = np.hypot((coarse.lon - st["lon"]) * np.cos(np.radians(st["lat"])), coarse.lat - st["lat"]) * fdmr_geo.M_PER_DEG
        k = int(np.argmin(d))
        if d[k] <= q.get("near_m", 2000.0):
            sts.append(st)
            nodes.append(k)
    dist = water_distances(coarse, nodes)
    from .delta import pst_midnight

    days = list(range(pst_midnight(int(ts[0])), int(ts[-1]) + 1, DAY))
    conv = {"salinity": from_conductance, "temperature": lambda x: x}
    summary: dict = {}
    for field, key in (("salinity", "conductance"), ("temperature", "temperature")):
        # A station reporting salinity itself (psu) gives it directly (`salinity`).
        meas = np.array([station_daily(store, st, st["salinity"], lambda x: x, days) if field == "salinity" and "salinity" in st
                         else station_daily(store, st, st.get(key, []), conv[field], days) for st in sts])
        data, summary[field] = station_correction(data, have, days, field, nodes, dist, sts, meas)
        loo = summary[field]["stations"]
        print(f"{field} correction: " + "; ".join(f"{s} misfit {v['misfit']:+.2f}, left out {v['left_out']:.2f}" for s, v in loo.items()), flush=True)
    store.close()
    return data, summary


def extension_hours(cfg: dict, fit: extend.Fit, hours: dict[int, Path], latest: int, end: int, store_path: str,
                    delta_dir: Path | None, coarse: mesh.Coarse, edges: dict) -> dict[int, dict[str, np.ndarray]]:
    """Hours after NOAA's forecast to `end`, from the fit, joined to the forecast's last hour."""
    last = max(hours)
    t = np.arange(last + HOUR, end, HOUR)
    if not len(t):
        return {}
    days, measured_to = daily_outflow(store_path, cfg["extension"]["outflow"], last - 30 * DAY, last)
    # The last week's measured mean, moved by however much DSM2's tidally filtered flow
    # across the join changes from its own mean over that week: DSM2's subtidal
    # flow there swings by hundreds of m3/s from day to day as the marsh and the
    # Delta fill and drain with the spring-neap cycle, so one moment of it is no anchor.
    week = [v for d, v in days if d >= measured_to - 7 * DAY]
    q_week = float(np.mean(week))
    q = np.full(len(t), q_week)
    how = f"held at the last week's measured mean, {q_week:.0f} m3/s"
    if delta_dir is not None and has_network(delta_dir):
        jn = join_of(delta_dir, coarse, cfg["reach"], edges)
        dt_, dq = dsm2_outflow(delta_dir, jn, tidal=True)
        in_week = (dt_ >= measured_to - 7 * DAY) & (dt_ < measured_to)
        if in_week.sum() > 96:
            q = q_week + (np.interp(t, dt_, dq) - float(dq[in_week].mean()))
            how = (f"the last week's measured mean {q_week:.0f} m3/s, moved with DSM2's forecast "
                   f"({q.min():.0f} to {q.max():.0f})")
    # The wind term's regressor (extend): NOAA's own wind over the hours held,
    # then the Weather Service's forecast at the same place, then the record's mean.
    wind_at: dict[int, np.ndarray] = {}
    if fit.has_wind:
        held_t = np.array(sorted(hours))
        _, nw = flow_stack([hours[tt] for tt in held_t], wind_node(cfg, coarse))
        rem = wind_series(fit, nw, forecast_wind(store_path, cfg["extension"]["wind"], t), held_t, t)
        wind_at = {int(tt): rem[i] for i, tt in enumerate(np.concatenate([held_t, t]))}
    wl = (lambda ts: np.array([wind_at[int(x)] for x in ts])) if wind_at else (lambda ts: None)  # noqa: E731
    t_all = np.concatenate([[last], t])
    pred = fit.predict(t_all, np.concatenate([[q[0]], q]), wl(t_all))
    # The slow, non-tidal offset of the last 3 days, carried on (extend.anomaly).
    recent = [tt for tt in sorted(hours) if tt > last - ANOMALY_H * HOUR]
    rec, _ = flow_stack([hours[tt] for tt in recent])
    tr = np.array(recent)
    days_q = on_hours(days, tr)
    off = extend.anomaly(fit, tr, days_q, rec, wl(tr))
    decay_h = cfg.get("extension", {}).get("velocity_decay_h", fit.memory_h)
    pred = extend.carry_anomaly(pred, off, (t_all - last) / HOUR, velocity_decay_h=decay_h)
    base = dict(np.load(hours[last]))
    joined = extend.join(base, {k: v[0] for k, v in pred.items()}, {k: v[1:] for k, v in pred.items()}, (t - last) / HOUR)
    print(f"extension: {len(t)} hours to {stamp(int(t[-1]))}; outflow {how}", flush=True)
    # Temperature and salinity held at the forecast's last hour, in its layers too.
    held = {k: base[k] for k in ("temperature", "salinity", "layer_bounds", *(fields.layered_key(f) for f in fields.LAYERED)) if k in base}
    return {int(tt): {**{k: joined[k][i] for k in joined}, **held} for i, tt in enumerate(t)}


def coast_join(region_dir: Path) -> dict | None:
    """The coastal reach's join, if the region has one (coast.toml [join],
    with the coastal reach's id as `to`)."""
    c = grid_cache.load(Path(region_dir))
    if c is None:
        return None
    return {**c["join"], "to": c["reach"]} if "join" in c else None


def cut_for_coast(coarse: mesh.Coarse, edges: dict, hours: dict[int, Path | dict], join: dict,
                  coastal_grid=None) -> tuple[mesh.Coarse, dict, dict, dict]:
    """The mesh, its edges and its hours cut `join["inside_m"]` inside its open
    boundary (fdmr_plugins.meshjoin.cut_inside): what is left, its edges
    renumbered, and the edges the cut makes keyed by the coastal reach's id,
    to which they pass what crosses them; with a summary. Unsupported coastal
    seam edges restore adjacent triangles from the original Bay source mesh
    until the final recipient is connected and covers every declared edge.
    Fields are only subset from their original source nodes, never invented
    on the coastal model's land mask."""
    from fdmr_plugins import meshjoin
    from fdmr_plugins.roms import mesh as coastal_mesh

    if coastal_grid is None:
        raise ValueError("a verified coastal grid is required before cutting Bay ownership")
    initial = meshjoin.cut_inside(coarse.x, coarse.y, coarse.tri, edges["open"], join["inside_m"])

    def validate(candidate):
        inner, used_nodes = mesh.subset(coarse, candidate)
        old_edges = meshjoin.join_edges(coarse.tri, candidate)
        mapping = np.full(len(coarse.x), -1)
        mapping[used_nodes] = np.arange(len(used_nodes))
        partner = mesh.geometry(inner, join.get("partner", "inner"), {})
        partner["join"] = mapping[old_edges].tolist()
        try:
            outer = coastal_mesh.build(coastal_grid, partner)
            return meshjoin.validate_join(partner["x"], partner["y"], partner["triangles"], partner["join"],
                                          outer.x, outer.y, outer.tri)
        except meshjoin.JoinCoverageError as error:
            original_edges = [(int(used_nodes[a]), int(used_nodes[b])) for a, b in error.edges]
            raise meshjoin.JoinCoverageError(original_edges, error.reason) from error

    keep, checked, repair = meshjoin.grow_ownership(coarse.tri, initial, validate)
    line = meshjoin.join_edges(coarse.tri, keep)
    cut, used = mesh.subset(coarse, keep)
    remap = np.full(len(coarse.x), -1)
    remap[used] = np.arange(len(used))
    bound = {tuple(e) for e in meshjoin.boundary_edges(cut.tri).tolist()}
    out: dict = {}
    for k, es in edges.items():  # each set's edges still on the cut mesh's boundary
        r = remap[np.asarray(es, dtype=int).reshape(-1, 2)]
        out[k] = [e for e in r.tolist() if tuple(sorted(e)) in bound]
    out[join["to"]] = remap[line].tolist()
    n = len(coarse.x)
    data = {}
    for t, p in hours.items():
        h = p if isinstance(p, dict) else dict(np.load(p))
        data[t] = {k: (v[..., used] if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[-1] == n else v) for k, v in h.items()}
    summary = {"inside_m": join["inside_m"], "nodes_kept": int(len(used)), "nodes_before": n, "triangles_kept": int(keep.sum()),
               "triangles_before": int(len(coarse.tri)), "join_edges": int(len(line)), "seam_validation": checked,
               "ownership_repair": {"rounds": len(repair), "history": repair,
                   "restored_triangles": np.flatnonzero(keep & ~initial).tolist(),
                   "restored_area_m2": float(mesh.tri_area(coarse.x, coarse.y, coarse.tri[keep & ~initial]).sum()),
                   "additional_source_nodes": sorted(int(v) for v in set(used)-set(np.unique(coarse.tri[initial])))}}
    print(f"cut for the coast: {join['inside_m']:g} m inside the open boundary; {len(used)} of {n} nodes kept, "
          f"{len(line)} edges on the join", flush=True)
    return cut, out, data, summary


def shore_types(region_dir: Path, coarse: mesh.Coarse, edges: dict) -> dict | None:
    """The mesh's land edges' bank types (#114), from the region's shoreline
    classes (banks.toml [esi], shoreline_esi.json) and the model-wide bank
    types (substances/banks.toml), or None where the region has none."""
    cfg_f, lines_f = Path(region_dir) / "banks.toml", Path(region_dir) / "shoreline_esi.json"
    banks_f = Path(region_dir).resolve().parent.parent / "substances" / "banks.toml"
    if not (cfg_f.exists() and lines_f.exists() and banks_f.exists()):
        return None
    esi = tomllib.loads(cfg_f.read_text(encoding="utf-8")).get("esi")
    if not esi:
        return None
    to_bank = {c: b["id"] for b in tomllib.loads(banks_f.read_text(encoding="utf-8"))["bank"] for c in b.get("esi", [])}
    lines = json.loads(lines_f.read_text(encoding="utf-8"))["lines"]
    return mesh.shore_types(coarse, edges, lines, to_bank, float(esi.get("near_m", 300.0)))


def storage_units(region_dir: Path, lon: np.ndarray, lat: np.ndarray, mean_level: np.ndarray,
                  near_m: float = 1500.0) -> list[dict] | None:
    """Tidal marsh and flats beside the mesh as the published geometry lists
    them (#134; docs/format.md, `storage`), from the region's
    marsh_storage.json (fdmr_runner.marsh_build), or None where it has none.
    Each unit's mouth is the mesh's node nearest the one it was built on
    (none within `near_m`: left out). Its table is put on the mesh's own
    datum there: NOAA's mesh level is its model's own, so a level on NAVD88
    is the mesh's mean level at the node over the hours published plus its
    height over the station's mean sea level (NOAA's datums for the 1983-2001
    epoch, against our hours' mean: a difference of epochs and of the
    model's own bias, both under a decimetre at the Bay's stations' level
    checks)."""
    p = Path(region_dir) / "marsh_storage.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    kx = 111_000.0 * np.cos(np.radians(np.asarray(lat, dtype=float)))
    out = []
    for area in d.get("areas", []):
        for k, u in enumerate(area.get("units", [])):
            ulon, ulat = u["mouth"]
            dist = np.hypot((np.asarray(lon) - ulon) * kx, (np.asarray(lat) - ulat) * 111_000.0)
            node = int(np.argmin(dist))
            if dist[node] > near_m or not np.isfinite(mean_level[node]):
                continue
            shift = float(mean_level[node]) - float(area["msl_m"])
            out.append({"name": f"{area['osm']}#{k}", "node": node, "reach_m": d.get("reach_m", 500.0),
                        "area_km2": u["area_km2"], "prism_m3": u["prism_m3"],
                        "levels": [round(v + shift, 3) for v in u["levels"]], "volumes": u["volumes"]})
    return out


def publish(cfg: dict, region_dir: Path, coarse: mesh.Coarse, edges: dict, hours: dict[int, Path | dict], now: int, latest: int, out_root: Path,
            keep: int = 3, extras: dict | None = None, store_path: str | None = None) -> Path:
    import fdmr_py

    from .region import load_region

    reach = cfg["reach"]
    pub = out_root / stamp(latest)
    if pub.exists():
        shutil.rmtree(pub)  # never rewrite a published file in place
    (pub / "geometry").mkdir(parents=True)
    data = {t: (p if isinstance(p, dict) else dict(np.load(p))) for t, p in sorted(hours.items())}
    k = mesh.diffusivity(coarse, data)  # each node's own mixing (#10), from the hours published
    shores = shore_types(region_dir, coarse, edges)
    # Which triangles lie inside the mouth (#114): what has come into the estuary; and in which of
    # its bays (#197), for the time each release spends in each.
    from .exchange import mouth_areas

    mouth = mouth_areas(region_dir, coarse.lon, coarse.lat, coarse.x, coarse.y, coarse.tri)
    extras = {**(extras or {}), **({"shores": len(shores["edges"])} if shores and shores["edges"] else {})}
    # Tidal marsh and flats beside the mesh (#134), on the mesh's datum at each mouth.
    levels = np.array([np.asarray(d["level"], dtype=float) for d in data.values() if "level" in d])
    storage = storage_units(region_dir, coarse.lon, coarse.lat, np.nanmean(levels, axis=0)) if len(levels) else None
    if storage:
        extras["storage_units"] = len(storage)
    geom = mesh.geometry(coarse, reach, edges, k, shores, mouth)
    if storage:
        geom["storage"] = storage
    (pub / "geometry" / f"{reach}.json").write_text(json.dumps(geom, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    start, end = min(data), max(data) + HOUR
    days, layered_days = fields.write_days(data, reach, pub / reach, start, end, depth=np.asarray(coarse.depth, dtype=np.float32))
    view_days = fields.write_views(data, reach, pub / reach, start, end) if cfg.get("views") else []
    reaches = load_region(region_dir).reaches
    rc = next((r for r in reaches if r["id"] == reach), {})
    solid, floor = writer.certainty_for(reaches, reach)  # region.toml only (#77)
    utc = writer.utc
    entry = {
        "id": reach, "kind": rc.get("kind", "2d-field"), "dims": 2, "elements": len(coarse.x), "layers": 1,
        "fields": list(fields.FIELDS), "quality_fields": [*fields.QUALITY, "depth"],
        "bed_fields": ["depth"],  # the place's, not the water's: not carried on with it (#48)
        "time": {"start": utc(start), "step_s": HOUR, "days": days},
        "now": utc(now // HOUR * HOUR),
        "certainty": [round(fdmr_py.certainty_at(t - now, solid, end - now, floor), 4) for t in range(start, end, HOUR)],
        "flow_source": f"{rc.get('flow_source', 'noaa-ofs')} cycle {stamp(latest)}",
        # NOAA's own salinity and temperature, before our correction, in the quality files (#103).
        **({"source_fields": {f: f"{f}_source" for f in fields.QUALITY}}
           if all(f"{f}_source" in d for d in data.values() for f in fields.QUALITY) else {}),
        **(extras or {}),
    }
    lc = cfg.get("layers")
    if lc and layered_days:
        # Temperature and salinity per layer (format 1.2, issue #122): the
        # scheme, its layers' names, and the days with a layers file.
        entry["layered"] = {"file": "layers", "scheme": lc["scheme"], "bounds": [round(float(b), 6) for b in lc["bounds"]],
                            "names": list(lc["names"]), "fields": list(fields.LAYERED), "days": layered_days}
    # What the Bay draws in and what leaves for good (fdmr_runner.exchange, #110),
    # worked out each night into the work dir, carried by each publish after it.
    ex = out_root.parent / "exchange.json"
    if ex.exists():
        shutil.copyfile(ex, pub / reach / "exchange.json")
        entry["exchange"] = "exchange.json"
    # What floats needs besides the currents (#114): the wind the source model
    # was driven by, and the waves' Stokes drift on the open coast.
    wind_days = fields.write_wind(data, reach, pub / reach, start, end)
    if wind_days:
        entry["wind"] = {"file": "wind", "fields": ["wind_u", "wind_v"], "days": wind_days}
    wc = cfg.get("waves")
    if wc and store_path:
        from . import waves

        try:
            w = waves.series(store_path, wc, start, end)
            if w:
                w["nodes"] = waves.sea_nodes(region_dir, coarse.lon, coarse.lat, coarse.x, coarse.y, coarse.tri)
                (pub / reach / "waves.json").write_text(json.dumps(w, separators=(",", ":"), allow_nan=False), encoding="utf-8")
                entry["waves"] = "waves.json"
        except Exception as e:  # the currents are published whatever happens to the waves
            print(f"waves FAILED {e}", flush=True)
    vc = cfg.get("views")
    if vc and view_days:
        # The currents in views over the depth (format 1.3, issue #111): the
        # views' names, surface first, and the days with a views file. The
        # depth mean is the reach's own day file.
        entry["views"] = {"file": "views", "names": list(fields.VIEWS), "fields": ["u", "v"], "days": view_days,
                          "surface_m": float(vc["surface_m"]), "bed": "the source model's bottom layer"}
    (pub / "reach.json").write_text(json.dumps(entry, separators=(",", ":")), encoding="utf-8")
    writer.swap_link(out_root, pub.name)
    writer.prune_folders(out_root, keep, pub.name)
    return pub


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("--publish", help="publish the reach into this folder (its `latest` link)")
    ap.add_argument("--days", type=int, help="days of the past (default: days_back in bay.toml)")
    ap.add_argument("--archive", action="store_true", help="also fetch the archive the extension is fitted to (bay.toml [extension])")
    ap.add_argument("--store", help="the local store, for the outflow the extension needs")
    ap.add_argument("--delta", help="the Delta's published reach, for DSM2's outflow forecast")
    ap.add_argument("--coast-grid", type=Path, help="verified coastal grid.npz, prepared before a joined Bay publication")
    ap.add_argument("--end", type=int, default=14, help="days after today the extension runs to (default 14, as the Delta)")
    args = ap.parse_args(argv)
    region_dir, work = Path(args.region), Path(args.work)
    cfg = load(region_dir)
    if cfg is None:
        print("no bay.toml in this region")
        return 0
    coastal_join = coast_join(region_dir)
    coastal_grid = None
    if coastal_join:
        if args.coast_grid is None or args.coast_grid.name != "grid.npz" or not args.coast_grid.is_file():
            raise ValueError("the coastal join requires --coast-grid from the coastal grid preflight")
        coast_cfg = grid_cache.load(region_dir)
        if coast_cfg is None:
            raise ValueError("the coastal join requires coast.toml for coastal grid preflight")
        coastal_grid = grid_cache.cached_grid(coast_cfg, args.coast_grid.parent)
        if coastal_grid is None:
            raise ValueError("coastal grid settings do not match this region; run the coastal grid preflight")
    now = int(time.time())
    latest = noaa_ofs.latest_cycle(cfg["ofs"], cfg["cycles"], now, cfg["forecast_hours"])
    if latest is None:
        print("no complete NOAA cycle in the last day")
        return 1
    print(f"latest cycle {stamp(latest)}", flush=True)
    layout, coarse, edges = prepare(cfg, work, latest)
    delta_dir = Path(args.delta).resolve() if args.delta and has_network(Path(args.delta)) else None
    if delta_dir is not None:
        edges = add_cut_edges(coarse, edges, join_of(delta_dir, coarse, cfg["reach"], edges), cfg.get("join", {}).get("cut_edges_m", 400.0))
    print(f"mesh: {len(coarse.x)} nodes, {len(coarse.tri)} triangles; edges: "
          + ", ".join(f"{k} {len(v)}" for k, v in edges.items()), flush=True)
    if args.archive and "extension" in cfg:
        x = cfg["extension"]
        t = time.time()
        archive(cfg, work, layout, coarse, latest, x["fit_days"], x["fit_every_h"])
        print(f"archive in {time.time() - t:.0f} s", flush=True)
    t = time.time()
    hours = gather(cfg, work, layout, coarse, now, latest, args.days or cfg.get("days_back", 14), layer_scheme(cfg, work),
                   view_scheme(cfg, work))
    print(f"gathered in {time.time() - t:.0f} s", flush=True)
    # The radar's fetch waits on ERDDAP (#129): run it beside the corrections.
    radar_job = None
    offshore_jobs: dict = {}
    if hours and (cfg.get("currents_check") or cfg.get("currents_checks")) and any(tt <= now for tt in hours):
        from concurrent.futures import ThreadPoolExecutor

        pool = ThreadPoolExecutor(max_workers=1 + len(cfg.get("currents_checks", [])))
        if cfg.get("currents_check"):
            radar_job = pool.submit(fetch_radar, cfg, dict(hours), now, work / "hfradar.npz")
        for k, cc in enumerate(cfg.get("currents_checks", [])):  # the offshore products (#106), likewise
            offshore_jobs[k] = pool.submit(fetch_radar, cfg, dict(hours), now, work / f"hfradar_{cc['dataset']}.npz", cc)
        pool.shutdown(wait=False)
    extras: dict = {}
    problems: list[dict] = []  # what failed in this run, published with it (#55)
    if args.delta and has_network(Path(args.delta)) and hours:
        try:
            ov = overlap(coarse, edges, hours, Path(args.delta).resolve(), cfg["reach"], now)
            if ov:
                extras["overlap"] = ov
        except Exception as e:
            print(f"overlap FAILED {e}", flush=True)
            problems.append({"step": "overlap", "error": str(e)[:300]})
        if args.store and cfg.get("outflow_checks"):
            try:
                jn = join_of(Path(args.delta).resolve(), coarse, cfg["reach"], edges)
                extras["outflow_checks"] = outflow_checks(cfg, Path(args.delta).resolve(), jn, args.store, now)
            except Exception as e:
                print(f"outflow checks FAILED {e}", flush=True)
                problems.append({"step": "outflow checks", "error": str(e)[:300]})
    if hours:
        extras["source_native_through"] = datetime.fromtimestamp(max(hours), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if args.store and "extension" in cfg and hours:
        try:
            fit = refit(cfg, work, args.store, now, coarse)
            if fit is not None and fit.has_wind and (work / "extension_check.json").exists():
                extras["extension_check"] = json.loads((work / "extension_check.json").read_text(encoding="utf-8"))
            if fit is not None:
                from .forecast_coverage import pst_end_after

                end = pst_end_after(now // HOUR * HOUR + args.end * DAY)
                hours = {**hours, **extension_hours(cfg, fit, hours, latest, end, args.store,
                                                    Path(args.delta).resolve() if args.delta else None, coarse, edges)}
        except Exception as e:  # without the extension the Bay still has NOAA's 48 hours
            print(f"extension FAILED {e}", flush=True)
            problems.append({"step": "extension", "error": str(e)[:300]})
    assumed: list[dict] = [{"input": "NOAA's own forecast of the mesh", "how": "used as NOAA gives it, to its 48th hour"}]
    if any(isinstance(p, dict) for p in hours.values()):
        extras["extension_from"] = datetime.fromtimestamp(min(t for t, p in hours.items() if isinstance(p, dict)), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        assumed.append({"input": "the Bay past NOAA's forecast", "how": f"from {extras['extension_from']}: tides plus outflow drift" + (" and wind drift" if "extension_check" in extras else "") + ", fitted to the archive and driven by the Delta's forecast outflow" + (" and the Weather Service's forecast wind, then the year's mean wind" if "extension_check" in extras else "") + "; steric sea-level offset kept, subtidal current offset spun down by slab friction; temperature and salinity held at NOAA's last forecast hour"})
    if args.delta and has_network(Path(args.delta)) and hours and network_id(Path(args.delta)) in edges:
        try:
            hours, extras["outflow_correction"] = correct_outflow(coarse, edges, hours, Path(args.delta).resolve(), cfg["reach"])
        except Exception as e:  # uncorrected, the Bay still has NOAA's own currents
            print(f"outflow correction FAILED {e}", flush=True)
            problems.append({"step": "outflow correction", "error": str(e)[:300]})
    # NOAA's salinity and temperature as NOAA gives them, before our station
    # correction: published beside ours (`*_source`), so the ledger can judge
    # whether the correction beats the source it corrects (#103).
    before = {}
    if args.store and "quality" in cfg and hours:
        for tt, p in hours.items():
            d = p if isinstance(p, dict) else np.load(p)
            before[tt] = {f"{k}_source": np.array(d[k], copy=True) for k in ("temperature", "salinity") if k in d}
    if args.store and "quality" in cfg and hours:
        assumed.append({"input": "the Bay's salinity and temperature correction", "how": "each station's misfit spread along the water; past the last measured day, held at each station's mean misfit over its last three days"})
        try:
            hours, extras["quality_correction"] = correct_quality(cfg, coarse, hours, args.store)
        except Exception as e:  # uncorrected, the Bay keeps NOAA's own salinity and temperature
            print(f"quality correction FAILED {e}", flush=True)
            problems.append({"step": "quality correction", "error": str(e)[:300]})
    if delta_dir is not None and hours:
        try:
            hours = {tt: (p if isinstance(p, dict) else dict(np.load(p))) for tt, p in hours.items()}
            extras["quality_seam"] = seam_quality(hours, coarse, delta_dir, join_of(delta_dir, coarse, cfg["reach"], edges),
                                                  ("salinity", "temperature"), cfg.get("join", {}).get("seam_m", 2000.0))
        except Exception as e:  # the mesh keeps its own values at the join
            print(f"quality seam FAILED {e}", flush=True)
            problems.append({"step": "quality seam", "error": str(e)[:300]})
    if before and hours and "quality_correction" in extras:
        hours = {tt: {**(p if isinstance(p, dict) else dict(np.load(p))), **before.get(tt, {})} for tt, p in hours.items()}
    if hours and args.store and cfg.get("layers") and cfg.get("quality"):
        try:
            extras["bed_checks"] = bed_checks(cfg, coarse, hours, now, args.store)
        except Exception as e:  # a check; the layers are published whatever it says
            print(f"bed checks FAILED {e}", flush=True)
            problems.append({"step": "bed checks", "error": str(e)[:300]})
    if hours and args.store and cfg.get("level_checks"):
        try:
            extras["level_checks"] = level_checks(cfg, coarse, hours, now, args.store)
        except Exception as e:  # a check; the levels are published whatever it says
            print(f"level checks FAILED {e}", flush=True)
            problems.append({"step": "level checks", "error": str(e)[:300]})
    for k, cc in enumerate(cfg.get("currents_checks", []) if hours else []):  # offshore radar, by region (#106)
        try:
            radar = offshore_jobs[k].result() if k in offshore_jobs else None
            res = currents_check(cfg, coarse, hours, now, radar=radar, cache=work / f"hfradar_{cc['dataset']}.npz", cc=cc)
            extras.setdefault("currents_checks", []).append(res)
            print(f"currents check, {cc['name']}: {res}", flush=True)
        except Exception as e:  # a check; the currents are published whatever it says
            print(f"currents check {cc.get('name')} FAILED {e}", flush=True)
            problems.append({"step": f"currents check, {cc.get('name')}", "error": str(e)[:300]})
    if hours and cfg.get("currents_check"):
        try:
            t = time.time()
            radar = radar_job.result() if radar_job is not None else None
            print(f"radar waited on for {time.time() - t:.0f} s after the corrections", flush=True)
            extras["currents_check"] = currents_check(cfg, coarse, hours, now, radar=radar, cache=work / "hfradar.npz")
            print(f"currents check: {extras['currents_check']}", flush=True)
        except Exception as e:  # a check; the currents are published whatever it says
            print(f"currents check FAILED {e}", flush=True)
            problems.append({"step": "currents check", "error": str(e)[:300]})
    if hours and coastal_join:
        # Past the line where the coastal reach takes over (#113), the water is
        # its: the published mesh ends there, every check above having judged
        # NOAA's whole mesh.
        # A failed cut must not publish a new Bay paired with an incompatible
        # old coast. The cycle's coupled publication guard checks the final pair.
        coarse, edges, hours, extras["coast_cut"] = cut_for_coast(coarse, edges, hours, coastal_join, coastal_grid)
        restored = len(extras["coast_cut"]["ownership_repair"]["restored_triangles"])
        assumed.append({"input": "the Bay mesh's ocean edge", "how": f"initial cut {extras['coast_cut']['inside_m'] / 1000:g} km inside NOAA's open "
                        f"boundary; retained {restored} source Bay triangles so every shared edge has connected coastal water"})
    if hours and args.end > 0:
        from .forecast_coverage import Window, assess_forcing

        origin_h = now // HOUR * HOUR
        win = Window(origin_h, args.end * DAY, HOUR)
        native_end = int(datetime.strptime(extras["source_native_through"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp()) if "source_native_through" in extras else max(hours)
        hyd = {tt: ("supplied_forecast" if tt <= native_end else "extended") for tt in hours if tt > origin_h}
        baro = {tt: ("supplied_forecast" if tt <= native_end else "held_tail") for tt in hours if tt > origin_h}
        extras["forcing_coverage"] = assess_forcing(win, {"hydrodynamics": hyd, "baroclinic_scalars": baro})
    extras["assumptions"] = assumed
    if problems:
        extras["problems"] = problems
    if args.publish:
        pub = publish(cfg, region_dir, coarse, edges, hours, now, latest, Path(args.publish), extras=extras, store_path=args.store)
        size = sum(p.stat().st_size for p in pub.rglob("*") if p.is_file())
        print(f"published {pub} ({size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
