"""One FVCOM hour on the coarse mesh, and the published day files.

Currents are depth-averaged: FVCOM's sigma layers in NOAA's files are evenly
spaced (checked 25 Nov 2026), so the depth average is the mean over layers.
Temperature and salinity are depth-averaged the same way, and also given in
the region's published layers (issue #122): NOAA's sigma layers remapped to
them conservatively (fdmr_plugins.layers), so the published layers' depth
mean is the depth-averaged field exactly.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from .. import layers as vertical
from .layout import HOURLY, Layout
from .mesh import Coarse, element_mean, node_mean

FVCOM_EPOCH = datetime(2013, 1, 1, tzinfo=timezone.utc)  # NOAA's "seconds since 2013-01-01"
FIELDS = ("u", "v", "level")
QUALITY = ("temperature", "salinity")
LAYERED = ("temperature", "salinity")  # also published per layer, `<field>_layers` in an hour


def layered_key(field: str) -> str:
    return f"{field}_layers"


FLOW_VARS = ("time", "zeta", "u", "v")  # what the flow alone needs, as for the archive
QUALITY_VARS = ("time", "temp", "salinity")  # what the layers alone need
# NOAA's wind at 10 m (m/s, at its triangles), the wind its forecast was driven
# by: kept with every hour, the archive's too, for the extension's wind term
# (fdmr_plugins.fvcom.extend). It lies apart from the rest in the file, so it
# is fetched as a second byte range (0.8 MB an hour for San Francisco Bay).
WIND_VARS = ("uwind_speed", "vwind_speed")
ALL_VARS = (*HOURLY, *WIND_VARS)


def sigma_interfaces(path: Path) -> np.ndarray:
    """FVCOM's own layer interfaces, as fractions of the depth from the surface
    (0) to the bed (1), from a whole field file's `siglev` (negative down).
    Refused unless every node has the same: the remapping takes one set."""
    import h5py

    with h5py.File(path, "r") as f:
        lev = -np.asarray(f["siglev"][:], dtype=float)  # (levels, nodes)
    if not np.allclose(lev, lev[:, :1], atol=1e-5):
        raise ValueError("FVCOM's sigma levels differ from node to node: one set of interfaces is assumed")
    return np.round(lev[:, 0], 6)


def when_of(layout: Layout, block: bytes, block_start: int) -> int:
    """The hour a block of one hourly file holds, s since 1970 UTC."""
    t = layout.decode("time", block, block_start)[0]
    return int((FVCOM_EPOCH + timedelta(seconds=float(t))).timestamp())


def layers_of(layout: Layout, block: bytes, block_start: int, c: Coarse, sigma: np.ndarray, bounds: np.ndarray) -> dict[str, np.ndarray]:
    """Temperature and salinity in the published layers (`bounds`, sigma
    fractions from the surface) on the coarse mesh: each fine node's column
    remapped from FVCOM's own layers (`sigma`, their interfaces) by
    conservative overlap, then each layer averaged over the coarse node's
    patch as the depth means are. Both steps are linear, so the layers'
    thickness-weighted mean is the depth-averaged field. Also `layer_bounds`."""
    out: dict[str, np.ndarray] = {"layer_bounds": np.asarray(bounds, dtype=np.float32)}
    for name, var in (("temperature", "temp"), ("salinity", "salinity")):
        fine = vertical.remap(layout.decode(var, block, block_start)[0], sigma, bounds)
        out[layered_key(name)] = np.stack([node_mean(c, row) for row in fine]).astype(np.float32)
    return out


def wind_of(layout: Layout, block: bytes, block_start: int, c: Coarse) -> dict[str, np.ndarray]:
    """NOAA's wind at 10 m on the coarse mesh (m/s, eastward and northward),
    from a byte block holding WIND_VARS."""
    return {"wind_u": element_mean(c, layout.decode("uwind_speed", block, block_start)[0]).astype(np.float32),
            "wind_v": element_mean(c, layout.decode("vwind_speed", block, block_start)[0]).astype(np.float32)}


def hour(layout: Layout, block: bytes, block_start: int, c: Coarse, quality: bool = True,
         layers: tuple[np.ndarray, np.ndarray] | None = None) -> tuple[int, dict[str, np.ndarray]]:
    """(time, fields on the coarse mesh) from a byte block of one hourly file;
    without `quality`, only the flow (u, v, level). With `layers` (FVCOM's own
    sigma interfaces and the published ones), temperature and salinity in the
    published layers too (`layers_of`)."""
    when = when_of(layout, block, block_start)
    u = layout.decode("u", block, block_start)[0].mean(axis=0)
    v = layout.decode("v", block, block_start)[0].mean(axis=0)
    out = {
        "u": element_mean(c, u).astype(np.float32),
        "v": element_mean(c, v).astype(np.float32),
        "level": node_mean(c, layout.decode("zeta", block, block_start)[0]).astype(np.float32),
    }
    if quality:
        out["temperature"] = node_mean(c, layout.decode("temp", block, block_start)[0].mean(axis=0)).astype(np.float32)
        out["salinity"] = node_mean(c, layout.decode("salinity", block, block_start)[0].mean(axis=0)).astype(np.float32)
        if layers is not None:
            out.update(layers_of(layout, block, block_start, c, *layers))
    return when, out


def write_days(hours: dict[int, dict[str, np.ndarray]], reach: str, out_dir: Path, start: int, end: int, step: int = 3600,
               depth: np.ndarray | None = None) -> tuple[list[str], list[str]]:
    """Day files from hourly fields (time -> fields), for every whole hour in
    [start, end) held. Like the Delta's: `<day>.fdf` holds u, v (m/s) and level
    (m); `<day>.quality.fdf` temperature (degC) and salinity (psu), and with
    `depth` (each node's still-water depth below the level's datum, m: FVCOM's
    h) the water's depth, h plus the level (FVCOM's own total depth; issue
    #48), and, where every hour holds them, `temperature_source` and
    `salinity_source`, the source model's values before a correction (#103). Elements are the mesh's nodes. A day ends where the hours held run out.

    Where every hour of a day holds the layered fields (`<field>_layers`),
    `<day>.layers.fdf` holds temperature and salinity per layer: a 3D field
    file (dims 3), its layers surface first. Returns the days written, and the
    days with a layers file."""
    import fdmr_py

    out_dir.mkdir(parents=True, exist_ok=True)
    days, layered = [], []
    for d0 in range(start // 86_400 * 86_400, end, 86_400):
        ts = []
        t = max(d0, start)
        t += (-t) % step
        while t < min(d0 + 86_400, end) and t in hours:
            ts.append(t)
            t += step
        if not ts:
            continue
        n = len(hours[ts[0]]["u"])
        name = datetime.fromtimestamp(d0, timezone.utc).strftime("%Y-%m-%d")

        def stack(k: str) -> list[float]:
            return np.stack([hours[t][k] for t in ts]).ravel().tolist()

        fdmr_py.write_field_file(str(out_dir / f"{name}.fdf"), reach, 2, n, 1, len(ts), ts[0], step,
                                 [("u", "m/s", True, stack("u")), ("v", "m/s", True, stack("v")), ("level", "m", True, stack("level"))])
        water = [("depth", "m", True, np.clip(np.stack([hours[t]["level"] for t in ts]) + depth[None, :], 0.0, None).ravel().tolist())] if depth is not None else []
        # The source model's own values before a correction (`<field>_source`, #103), where every hour has them.
        source = [(f"{f}_source", unit, True, stack(f"{f}_source")) for f, unit in (("temperature", "degC"), ("salinity", "psu"))
                  if all(f"{f}_source" in hours[t] for t in ts)]
        fdmr_py.write_field_file(str(out_dir / f"{name}.quality.fdf"), f"{reach}:quality", 2, n, 1, len(ts), ts[0], step,
                                 [("temperature", "degC", True, stack("temperature")), ("salinity", "psu", True, stack("salinity")), *water,
                                  *source])
        days.append(name)
        keys = [layered_key(f) for f in LAYERED]
        if all(k in hours[t] for t in ts for k in keys):
            nl = len(hours[ts[0]][keys[0]])
            if all(hours[t][k].shape == (nl, n) for t in ts for k in keys):
                fdmr_py.write_field_file(str(out_dir / f"{name}.layers.fdf"), f"{reach}:layers", 3, n, nl, len(ts), ts[0], step,
                                         [("temperature", "degC", True, stack(keys[0])), ("salinity", "psu", True, stack(keys[1]))])
                layered.append(name)
    return days, layered
