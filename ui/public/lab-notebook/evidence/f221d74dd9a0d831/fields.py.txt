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
the top level where that is thicker), and near the bed, the bottom level. With the 3D current, its top level too (`u_top`,
`v_top`, as `temperature_top`: what HF radar sees, for its check, #150).
Without the 3D fields (the archive), the current
is ROMS's own depth mean (`ubar`, `vbar`), the same where the water is
shallower than `upper_m`.

The model's own levels (issue #149). `levels` keeps an output time's 3D
fields as the model wrote them, on its own faces and s-levels (bed first),
for runs in full 3D (#112) that would otherwise fetch them again. Each is
packed to 16-bit integers over its own range at that output time (`pack`,
as netCDF's scale_factor and add_offset): 65,534 steps from its least to
its greatest value, so the error is at most half a step, the range over
131,068 (FDMR's choice: for a field spanning 12 degC, 0.0001 degC; half
the bytes of float32, whose 24 bits are finer than the model needs).
`levels_grid` is what places them in depth, kept once.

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

TIDAL = ("u", "v", "level", "u_views", "v_views", "u_top", "v_top")  # by cubic spline between output times
# Held by the newer output times only, where kept from before them: each
# group filled over the last unbroken run of times that hold it (`between`).
NEWER_KEYS = (("u_views", "v_views"), ("u_top", "v_top"))
SLOW_PREFIX = ("temperature", "salinity", "wind")  # by straight lines
# What places the model's s-levels in depth (ROMS's names, ref:roms_set_depth):
# read once from an output file, beside the grid's own (`levels_grid`).
S_COORDINATES = ("s_rho", "Cs_r", "theta_s", "theta_b", "Vstretching")
FILL = -32768  # a packed value's mark for NaN (land, or none)


def request(g: Grid, quality: bool = True, extra: Mapping[str, int] | None = None) -> dict[str, list[tuple[int, int]]]:
    """What to cut from one output file of the model (OPeNDAP index ranges,
    both ends included): the window's rho points and the faces around them;
    without `quality`, the flow and the wind only (the archive). `extra`:
    other 3D fields on the rho points (as ROMS's `w`), by name, each with its
    number of levels."""
    (e0, e1), (x0, x1) = g.eta, g.xi
    rho = [(e0, e1 - 1), (x0, x1 - 1)]
    uf = [(e0, e1 - 1), (x0 - 1, x1 - 1)]
    vf = [(e0 - 1, e1 - 1), (x0, x1 - 1)]
    t = [(0, 0)]
    lev = [(0, len(g.s_w) - 2)]
    out = {"ocean_time": t, "zeta": t + rho, "u": t + lev + uf, "v": t + lev + vf, "Uwind": t + rho, "Vwind": t + rho}
    if quality:
        out.update({"temp": t + lev + rho, "salt": t + lev + rho})
    for name, n in (extra or {}).items():
        out.setdefault(name, t + [(0, n - 1)] + rho)
    return out


def box(g: Grid, raw: Mapping[str, np.ndarray], bounds: np.ndarray | None = None,
        upper_m: float | None = None, surface_m: float | None = None) -> dict[str, np.ndarray]:
    """One output time's fields on the window's rho points (float32, NaN on
    land): u, v, level, wind_u, wind_v; with the 3D current, its top level
    (`u_top`, `v_top`, for the check against radar); with the 3D temperature
    and salinity, those of the water carried, in `bounds`' layers too, and at
    the top level (`temperature_top`, the sea's surface, for checks against
    buoys)."""
    def clean(a, mask=None):
        a = np.asarray(a, dtype=float)[0]
        a = np.where(np.abs(a) > 1e30, np.nan, a)
        return a if mask is None else np.where(mask, a, np.nan)

    # A missing wet-cell level is unknown, not zero at the vertical datum.
    # Thickness-weighted fields that require this level also remain unknown.
    zeta = clean(raw["zeta"], g.mask)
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
        views["u_top"], views["v_top"] = land(ue3[-1]), land(vn3[-1])
    else:
        ue, vn = to_rho(g, clean(raw["ubar"]), clean(raw["vbar"]))
    out = {"u": land(ue), "v": land(vn), "level": land(zeta), **views}
    # Retain source axes in both old and new boxes. WCOFS Uwind and Vwind
    # are local XI/ETA components. Rotate at the reader, before interpolation.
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


def pack(a: np.ndarray) -> tuple[np.ndarray, float, float]:
    """A field packed to 16-bit integers over its own range (the module's
    docstring): (values, scale, offset), the value being offset + scale times
    the integer; NaN as FILL. The error is at most scale / 2."""
    a = np.asarray(a, dtype=float)
    ok = np.isfinite(a)
    if not ok.any():
        return np.full(a.shape, FILL, dtype=np.int16), 1.0, 0.0
    lo, hi = float(a[ok].min()), float(a[ok].max())
    offset = (lo + hi) / 2
    scale = (hi - lo) / 65_534 if hi > lo else 1.0  # -32767 to 32767: FILL stays apart
    q = np.where(ok, np.rint((np.where(ok, a, offset) - offset) / scale), FILL)
    return np.clip(q, FILL, 32_767).astype(np.int16), scale, offset


def unpack(q: np.ndarray, scale: float, offset: float) -> np.ndarray:
    """A packed field (`pack`) back to float32, NaN where FILL."""
    q = np.asarray(q)
    return np.where(q == FILL, np.nan, offset + float(scale) * q.astype(float)).astype(np.float32)


def levels(raw: Mapping[str, np.ndarray], names: tuple[str, ...], when: int) -> dict[str, np.ndarray]:
    """One output time's 3D fields as the model wrote them (`names`, ROMS's
    own, those the answer holds), on its own faces and levels, bed first,
    each packed (`pack`: the field, `<name>_scale`, `<name>_offset`); and
    its level `zeta` (float32), which with `levels_grid` places the levels in
    depth; `time`, s since 1970."""
    def clean(a):
        a = np.asarray(a, dtype=float)[0]
        return np.where(np.abs(a) > 1e30, np.nan, a)

    out: dict[str, np.ndarray] = {"time": np.asarray(when, dtype=np.int64), "zeta": clean(raw["zeta"]).astype(np.float32)}
    for name in names:
        if name in raw:
            q, scale, offset = pack(clean(raw[name]))
            out.update({name: q, f"{name}_scale": np.asarray(scale), f"{name}_offset": np.asarray(offset)})
    return out


def read_levels(d: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """A kept output time's model levels (`levels`), unpacked to float32."""
    out = {k: np.asarray(d[k]) for k in ("time", "zeta")}
    for k in d:
        if f"{k}_scale" in d:
            out[k] = unpack(d[k], float(d[f"{k}_scale"]), float(d[f"{k}_offset"]))
    return out


def levels_grid(g: Grid, s: Mapping[str, np.ndarray], names: Mapping[str, int]) -> dict[str, np.ndarray]:
    """What places the kept levels (`levels`): the window (its first and last
    rho point along eta and xi, last excluded, in the model's own grid), its
    rho points' longitude, latitude, bed depth `h`, angle and masks (u and v
    faces too), the s-coordinates at the interfaces (`s_w`, `Cs_w`) and the
    levels' centres (`s_rho`, `Cs_r`), `hc`, `Vtransform` and, where the
    model's file has them, `Vstretching`, `theta_s`, `theta_b` (ROMS's
    names, ref:roms_set_depth); and the names kept with their levels."""
    out = {"eta": np.asarray(g.eta), "xi": np.asarray(g.xi), "lon_rho": g.lon, "lat_rho": g.lat, "h": g.h, "angle": g.angle,
           "mask_rho": g.mask, "mask_u": g.mask_u, "mask_v": g.mask_v, "s_w": g.s_w, "Cs_w": g.cs_w,
           "hc": np.asarray(g.hc), "Vtransform": np.asarray(g.vtransform),
           "names": np.asarray(list(names)), "levels": np.asarray(list(names.values()), dtype=np.int32)}
    out.update({k: np.asarray(v) for k, v in s.items() if k in S_COORDINATES})
    return out


def earth_wind(u: np.ndarray, v: np.ndarray, angle: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """True east/north from co-located ROMS winds and XI angle in radians.

    NOAA https://tidesandcurrents.noaa.gov/ofs/ofs_faq.html (ROMS wind rotation).
    Each vector requires both components. Water currents already went through
    to_rho and must never be rotated here.
    """
    c, s = np.cos(angle), np.sin(angle)
    return u*c - v*s, u*s + v*c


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
    # The views and the top level, held only by the output times fetched
    # since they were asked for: filled over the last unbroken run of times
    # that hold them.
    for group in NEWER_KEYS:
        run = len(times)
        while run > 0 and all(k in fields[int(times[run - 1])] for k in group):
            run -= 1
        if run and run < len(times) - 1:
            vt = times[run:]
            vh = np.array([h for h in hours if vt[0] <= h <= vt[-1]])
            for h, v in between(vt, {int(t): {k: fields[int(t)][k] for k in group} for t in vt}, vh).items():
                out[int(h)].update(v)
    return out
