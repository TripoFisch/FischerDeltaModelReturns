"""A ROMS output time on the mesh's nodes, and the hours between them.

From one output time of the box (`grid.Grid`'s window, as fetched): the
current of the water carried (the top `upper_m`, or the whole depth where
shallower, grid's docstring), from ROMS's 3D `u` and `v` moved to the rho
points and turned east and north (`grid.to_rho`), each level weighted by its
share of that water; the level (`zeta`); temperature and salinity averaged
the same way (`grid.depth_mean`) and in the region's published layers of
that water (`grid.in_layers`); the wind at 10 m (`Uwind`, `Vwind`, for
the extension's wind term and for what floats, #114); and, given a
`surface_m`, the current in two views over the depth (#111, as the fvcom
plug-in's `u_views`, `v_views`): near the surface, the top `surface_m` (or
the top level where that is thicker), and near the bed, the bottom level. Without the 3D fields (the archive), the current
is ROMS's own depth mean (`ubar`, `vbar`), the same where the water is
shallower than `upper_m`.

Time steps (issue #113). A model may write its 3D fields less often than the
published hour (WCOFS: every 3 hours). The hours between are filled per node
by `between`: the current and the level, which swing with the tide, by a
cubic spline through the output times (not-a-knot; de Boor 1978,
ref:deboor1978, ch. IV), which follows a 12.4-hour tide sampled every 3
hours closely where straight lines would cut its peaks (they reach only
cos(pi 1.5/12.42) = 73% of a crest midway between samples); temperature,
salinity and the wind, which change slowly over hours, by straight lines.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from .grid import Grid, depth_mean, in_layers, interfaces, to_rho
from .mesh import Mesh

TIDAL = ("u", "v", "level", "u_views", "v_views")  # by cubic spline between output times
VIEW_KEYS = ("u_views", "v_views")  # held by the newer output times only, where kept from before them
SLOW_PREFIX = ("temperature", "salinity", "wind")  # by straight lines


def request(g: Grid, quality: bool = True) -> dict[str, list[tuple[int, int]]]:
    """What to cut from one output file of the model (OPeNDAP index ranges,
    both ends included): the window's rho points and the faces around them;
    without `quality`, the flow and the wind only (the archive)."""
    (e0, e1), (x0, x1) = g.eta, g.xi
    rho = [(e0, e1 - 1), (x0, x1 - 1)]
    uf = [(e0, e1 - 1), (x0 - 1, x1 - 1)]
    vf = [(e0 - 1, e1 - 1), (x0, x1 - 1)]
    t = [(0, 0)]
    lev = [(0, len(g.s_w) - 2)]
    out = {"ocean_time": t, "zeta": t + rho, "u": t + lev + uf, "v": t + lev + vf, "Uwind": t + rho, "Vwind": t + rho}
    if quality:
        out.update({"temp": t + lev + rho, "salt": t + lev + rho})
    return out


def box(g: Grid, raw: Mapping[str, np.ndarray], bounds: np.ndarray | None = None,
        upper_m: float | None = None, surface_m: float | None = None) -> dict[str, np.ndarray]:
    """One output time's fields on the window's rho points (float32, NaN on
    land): u, v, level, wind_u, wind_v; with the 3D temperature and salinity,
    those of the water carried, in `bounds`' layers too, and at the top level
    (`temperature_top`, the sea's surface, for checks against buoys)."""
    def clean(a, mask=None):
        a = np.asarray(a, dtype=float)[0]
        a = np.where(np.abs(a) > 1e30, np.nan, a)
        return a if mask is None else np.where(mask, a, np.nan)

    zeta = np.nan_to_num(clean(raw["zeta"], g.mask))
    frac = interfaces(g, zeta, upper_m)
    land = lambda a: np.where(g.mask, a, np.nan)  # noqa: E731
    views = {}
    if "u" in raw:
        ue3, vn3 = to_rho(g, clean(raw["u"]), clean(raw["v"]))  # (levels, eta, xi), bed first
        ue, vn = depth_mean(ue3, frac), depth_mean(vn3, frac)
        if surface_m:
            top = interfaces(g, zeta, surface_m)  # the top surface_m; the top level alone where it is thicker
            for key, a in (("u_views", ue3), ("v_views", vn3)):
                views[key] = np.stack([land(depth_mean(a, top)), land(a[0])])
    else:
        ue, vn = to_rho(g, clean(raw["ubar"]), clean(raw["vbar"]))
    out = {"u": land(ue), "v": land(vn), "level": land(zeta), **views}
    if "Uwind" in raw:
        out["wind_u"] = clean(raw["Uwind"])
        out["wind_v"] = clean(raw["Vwind"])
    if "temp" in raw:
        for name, var in (("temperature", "temp"), ("salinity", "salt")):
            v = np.where(g.mask[None], clean(raw[var]), np.nan)
            out[name] = depth_mean(v, frac)
            if bounds is not None:
                out[f"{name}_layers"] = in_layers(v, frac, bounds)
            if name == "temperature":
                out["temperature_top"] = v[-1]
        if bounds is not None:
            out["layer_bounds"] = np.asarray(bounds, dtype=float)
    return {k: np.asarray(v, dtype=np.float32) for k, v in out.items()}


def on_mesh(m: Mesh, b: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """A box's fields (`box`) at the mesh's nodes."""
    return {k: (np.asarray(v, dtype=np.float32) if k == "layer_bounds" else m.at_nodes(v).astype(np.float32)) for k, v in b.items()}


def between(times: np.ndarray, fields: Mapping[int, Mapping[str, np.ndarray]], hours: np.ndarray) -> dict[int, dict[str, np.ndarray]]:
    """Hourly fields from fields at output times (`times`, s, ascending, each a
    key of `fields`), at `hours` within their span (see the module's
    docstring: the tide's fields by cubic spline, the rest by straight lines).
    An output time's own hour keeps its own values."""
    from scipy.interpolate import CubicSpline

    times = np.asarray(times, dtype=float)
    hours = np.asarray([h for h in hours if times[0] <= h <= times[-1]], dtype=float)
    keys = [k for k in fields[int(times[0])] if all(k in fields[int(t)] for t in times)]
    out: dict[int, dict[str, np.ndarray]] = {int(h): {} for h in hours}
    for k in keys:
        stack = np.stack([np.asarray(fields[int(t)][k], dtype=float) for t in times])  # (times, ...)
        if k == "layer_bounds":
            for h in out:
                out[h][k] = stack[0].astype(np.float32)
            continue
        if k in TIDAL and len(times) >= 4:
            ok = np.isfinite(stack).all(axis=0)
            filled = np.where(ok[None], stack, 0.0)
            vals = CubicSpline(times, filled, axis=0, bc_type="not-a-knot")(hours)
            vals = np.where(ok[None], vals, np.nan)
        else:
            i = np.clip(np.searchsorted(times, hours, side="right") - 1, 0, len(times) - 2)
            w = ((hours - times[i]) / (times[i + 1] - times[i]))
            w = w.reshape(-1, *([1] * (stack.ndim - 1)))
            vals = stack[i] * (1 - w) + stack[i + 1] * w
        for j, h in enumerate(out):
            out[h][k] = vals[j].astype(np.float32)
    for t in times:  # an output time keeps its own values exactly
        if int(t) in out:
            out[int(t)] = {k: np.asarray(v, dtype=np.float32) for k, v in fields[int(t)].items() if k in keys}
    # The views, held only by the output times fetched since they were asked
    # for: filled over the last unbroken run of times that hold them.
    run = len(times)
    while run > 0 and all(k in fields[int(times[run - 1])] for k in VIEW_KEYS):
        run -= 1
    if run and run < len(times) - 1:
        vt = times[run:]
        vh = np.array([h for h in hours if vt[0] <= h <= vt[-1]])
        for h, v in between(vt, {int(t): {k: fields[int(t)][k] for k in VIEW_KEYS} for t in vt}, vh).items():
            out[int(h)].update(v)
    return out
