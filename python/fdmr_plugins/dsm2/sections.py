"""HYDRO's virtual cross-sections, built from DWR's own channel tables (#126).

HYDRO does not compute on DWR's surveyed sections directly. It first assigns
sections to each channel's ends, copying a neighbour's where a channel has
none near an end, then interpolates every section's width, area and wetted
perimeter onto one set of levels per channel, and then along the channel
onto its virtual sections, evenly spaced, two to each computational reach.
This module repeats that, step by step, from DSM2 8.5.1's own code
(ref:dsm2), so that our solver gets the sections HYDRO computes on without
reading HYDRO's tidefile:

- `fixed/process_channel.f90` (`process_xsect`, `process_xsect_layer`): a
  section within 2.5% of a channel's end is moved to it; each layer's area is
  recomputed from the widths, trapezoid by trapezoid, where DWR's differs;
- `fixed/process_irreg.f90` (`assign_sections` and the four steps it calls):
  the sections each channel uses, its own sorted along it, then a copy of its
  first or last at an end without one, or, where only one other channel meets
  that end, the nearest section of that channel, at its distance beyond the
  end;
- `hydrolib/virtual_xsect.f90` (`combine_heights`, `first_interpolation`,
  `second_interpolation`): the levels, every section's values at them (above
  a section's top, its width widened by the levee slope), then the virtual
  sections, linear in distance between the assigned sections either side.

Its arithmetic is kept as HYDRO's, including its single-precision steps (a
channel's DX, and one comparison of distances), so the sections are the
same to the last bit where HYDRO's are. Everything here is in DWR's feet;
the driver (`driver.py`) converts.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# HYDRO's constants are Fortran default reals (single precision) where it writes them so.
MAX_DIST_RATIO = float(np.float32(0.025))  # a section this close to an end is moved to it (ref:dsm2, common_xsect.F90, hydro_1000 build)
MAX_LAYER_HEIGHT = 100.0  # ft: every channel's levels reach at least this (ref:dsm2, common_xsect.F90)
AREA_PRECISION = 0.0001  # ft2: DWR's area is replaced by the trapezoids' where it differs by more (ref:dsm2, process_channel.f90)
ZERO_LEVEL = float(np.float32(0.001))  # ft: a level of exactly 0 is taken as this (ref:dsm2, virtual_xsect.f90)
X_TOLERANCE = float(np.float32(1.0e-10))  # ft: interp_xs_prop_horizontal's (ref:dsm2, virtual_xsect.f90)
CHAN_UP, CHAN_DOWN = "up", "down"


def f32(x: float) -> float:
    return float(np.float32(x))


def _interp(x1: float, x2: float, y1: float, y2: float, x: float) -> float:
    # HYDRO's statement function, in its own form (the order of operations matters to the last bit).
    return -((y2 - y1) / (x2 - x1)) * (x2 - x) + y2


def _extrap(x1: float, x2: float, y1: float, y2: float, x: float) -> float:
    return ((y2 - y1) / (x2 - x1)) * (x - x1) + y1


@dataclass
class Section:
    """One of DWR's surveyed sections: a channel, a distance along it, layers."""

    channel: int  # index of the channel in HYDRO's order
    ratio: float  # distance along it, as a fraction of its length
    actual: float = 0.0  # ft
    elev: list = field(default_factory=list)
    area: list = field(default_factory=list)
    width: list = field(default_factory=list)
    wet_p: list = field(default_factory=list)

    @property
    def min_elev(self) -> float:
        return min(self.elev)


@dataclass
class Assigned:
    """The sections a channel uses, in order along it (HYDRO's xsect_assg)."""

    sec: list = field(default_factory=list)  # Section indices
    dist: list = field(default_factory=list)  # ft from the channel's upstream end
    original: list = field(default_factory=list)
    n_orig: int = 0


@dataclass
class Virtual:
    """A channel's virtual sections: one set of levels, and at each virtual
    section the width, area and wetted perimeter at every level, and the bed."""

    levels: list  # ft
    width: list  # per virtual section, per level, ft
    area: list  # ft2
    wet_p: list  # ft
    min_elev: list  # per virtual section, ft


def read_sections(channels: list, rows: list) -> list[Section]:
    """DWR's XSECT_LAYER rows (chan_no, dist, elev, area, width, wet_perim),
    in the input system's order, as HYDRO reads them. `channels`: (chan_no,
    length ft) in HYDRO's order."""
    index = {c: k for k, (c, _) in enumerate(channels)}
    secs: list[Section] = []
    for chan_no, dist, elev, area, width, wet_p in rows:
        k = index[int(chan_no)]
        d = float(dist)
        if d <= MAX_DIST_RATIO:
            d = 0.0
        if d >= 1.0 - MAX_DIST_RATIO:
            d = 1.0
        if not secs or secs[-1].channel != k or secs[-1].ratio != d:
            secs.append(Section(k, d))
        s = secs[-1]
        elev, area, width = float(elev), float(area), float(width)
        if s.elev:
            if area < s.area[-1] or width < s.width[-1]:
                raise ValueError(f"channel {chan_no}: a section's area or width falls with level at {elev} ft")
            calc = s.area[-1] + (elev - s.elev[-1]) * 0.5 * (width + s.width[-1])
            if abs(area - calc) > AREA_PRECISION:
                area = calc
        s.elev.append(elev)
        s.width.append(width)
        s.area.append(area)
        s.wet_p.append(float(wet_p))
    for s in secs:
        s.actual = s.ratio * float(channels[s.channel][1])
    return secs


def _neighbours(k: int, ends: list, at: dict) -> tuple:
    """HYDRO's xsect_numbers: the other channel at each end of channel k
    (0-based, or None), which of its ends meets k's, and how many channels
    meet at each of k's ends."""
    up, down = ends[k]

    def other(node: int, first: str) -> int | None:
        ins, outs = at[node]["in"], at[node]["out"]  # channels ending there, channels starting there
        primary, secondary = (ins, outs) if first == "in" else (outs, ins)
        if primary:
            if primary[0] != k:
                return primary[0]
            return primary[1] if len(primary) > 1 else None
        if secondary[0] != k:
            return secondary[0]
        return secondary[1] if len(secondary) > 1 else None

    uc, dc = other(up, "in"), other(down, "out")
    u_end = (CHAN_DOWN if ends[uc][1] == up else CHAN_UP) if uc is not None else None
    d_end = (CHAN_UP if ends[dc][0] == down else CHAN_DOWN) if dc is not None else None
    n_up = len(at[up]["in"]) + len(at[up]["out"])
    n_down = len(at[down]["in"]) + len(at[down]["out"])
    return uc, dc, u_end, d_end, n_up, n_down


def assign(channels: list, ends: list, secs: list[Section]) -> list[Assigned]:
    """HYDRO's assign_sections: each channel's sections. `channels`:
    (chan_no, length ft); `ends`: (upnode, downnode), both in HYDRO's order."""
    n = len(channels)
    at: dict = {}
    for k, (u, d) in enumerate(ends):
        at.setdefault(u, {"in": [], "out": []})["out"].append(k)
        at.setdefault(d, {"in": [], "out": []})["in"].append(k)
    asg = [Assigned() for _ in range(n)]
    for i, s in enumerate(secs):
        a = asg[s.channel]
        a.sec.append(i)
        a.original.append(True)
    for a in asg:
        order = sorted(range(len(a.sec)), key=lambda j: secs[a.sec[j]].actual)
        a.sec = [a.sec[j] for j in order]
        a.n_orig = len(a.sec)
        a.dist = [secs[i].actual for i in a.sec]
    length = [float(c[1]) for c in channels]

    def count(c) -> int:
        return 0 if c is None else len(asg[c].sec)

    # copy_xsects: a copy of the first or last at an end without a section.
    for k in range(n):
        a = asg[k]
        if length[k] <= 0 or not a.sec:
            continue
        uc, dc, _, _, n_up, n_down = _neighbours(k, ends, at)
        first, last = secs[a.sec[0]], secs[a.sec[a.n_orig - 1]]
        if first.ratio > MAX_DIST_RATIO and (n_up != 2 or count(uc) == 0):
            a.sec.insert(0, a.sec[0])
            a.dist.insert(0, 0.0)
            a.original.insert(0, False)
        if last.ratio < 1.0 - MAX_DIST_RATIO and (n_down != 2 or count(dc) == 0):
            a.sec.append(a.sec[-1])
            a.dist.append(f32(length[k]))
            a.original.append(False)

    # assign_adjacent_xsects: where only one other channel meets an end, its nearest section.
    for k in range(n):
        a = asg[k]
        if length[k] <= 0 or not a.sec:
            continue
        uc, dc, u_end, d_end, n_up, n_down = _neighbours(k, ends, at)
        ln = f32(length[k])
        if n_up == 2 and count(uc) >= 1 and a.dist[0] > 0:
            b = asg[uc]
            originals = [i for i, o in enumerate(b.original) if o]
            o = originals[-1] if u_end == CHAN_DOWN else originals[0]
            a.sec.insert(0, b.sec[o])
            a.dist.insert(0, -(f32(length[uc]) - b.dist[o]) if u_end == CHAN_DOWN else -b.dist[o])
            a.original.insert(0, False)
        if n_down == 2 and count(dc) >= 1 and a.dist[-1] < length[k]:
            b = asg[dc]
            originals = [i for i, o in enumerate(b.original) if o]
            o = originals[0] if d_end == CHAN_UP else originals[-1]
            a.sec.append(b.sec[o])
            a.dist.append(ln + b.dist[o] if d_end == CHAN_UP else ln + f32(length[dc]) - b.dist[o])
            a.original.append(False)
    return asg


def _layers(a: Assigned, secs: list[Section]) -> list[float]:
    """HYDRO's combine_heights: every assigned section's levels, once each,
    rising (a level of exactly 0 is taken as 0.001 ft, as HYDRO's sort treats
    0 as empty), and MAX_LAYER_HEIGHT where the last section's top is below it."""
    allv = []
    for i in a.sec:
        allv += [ZERO_LEVEL if e == 0.0 else e for e in secs[i].elev]
    if not a.sec:
        allv += [ZERO_LEVEL, MAX_LAYER_HEIGHT]  # HYDRO adds 0.0, which its own sort then keeps last
    if allv[-1] < MAX_LAYER_HEIGHT:
        allv.append(MAX_LAYER_HEIGHT)
    out: list[float] = []
    for e in sorted(allv):
        if not out or e != out[-1]:
            out.append(e)
    return out


def _on_levels(s: Section, levels: list[float], levee_slope: float) -> tuple[list, list, list]:
    """HYDRO's first_interpolation for one section: its width, area and
    wetted perimeter at the channel's levels."""
    n = len(s.elev)
    w, a, p = [0.0] * len(levels), [0.0] * len(levels), [0.0] * len(levels)
    j = 0  # HYDRO's assgindex, 0-based
    for v, e in enumerate(levels):
        here = s.elev[j] if j < n else -99999.0  # past its table: HYDRO's fill value
        if e == here:
            w[v], a[v], p[v] = s.width[j], s.area[j], s.wet_p[j]
            j += 1
        elif e < s.elev[0]:
            pass
        else:
            e0 = levels[v - 1] if v else e
            w0, a0 = (w[v - 1], a[v - 1]) if v else (0.0, 0.0)
            k = sum(1 for x in s.elev if x < e) - 1  # HYDRO counts along the table the same way
            if k >= n - 1:
                w[v] = 2.0 * (1.0 / levee_slope) * (e - e0) + w0
            else:
                w[v] = _interp(s.elev[k], s.elev[k + 1], s.width[k], s.width[k + 1], e)
            a[v] = a0 + (0.5 * (w0 + w[v])) * (e - e0)
            if n == 1:
                p[v] = s.wet_p[0]
            elif k >= n - 1:
                p[v] = _extrap(s.elev[k - 1], s.elev[k], s.wet_p[k - 1], s.wet_p[k], e)
            else:
                p[v] = _interp(s.elev[k], s.elev[k + 1], s.wet_p[k], s.wet_p[k + 1], e)
            # interp_z_centroid moves assgindex back to the section's level at or below e
            # (skipping levels of exactly 0); HYDRO then steps it on by one.
            while j > 0 and ((s.elev[j] if j < n else -99999.0) > e or (j < n and s.elev[j] == 0.0)):
                j -= 1
            j += 1
    return w, a, p


def virtual(channels: list, asg: list[Assigned], secs: list[Section], levee_slope: float) -> list[Virtual]:
    """HYDRO's virtual sections for every channel. `channels`: (chan_no,
    length ft, dx ft) in HYDRO's order."""
    out = []
    for (chan_no, length, dx), a in zip(channels, asg):
        if length <= 0 or not a.sec:
            raise ValueError(f"channel {chan_no}: no length or no cross-section")
        levels = _layers(a, secs)
        tw, ta, tp = zip(*[_on_levels(secs[i], levels, levee_slope) for i in a.sec])
        # second_interpolation: the number of virtual sections from the channel's DX (single precision).
        dx_r = f32(dx)
        ln = f32(length)
        m = 3 if ln <= dx_r else 2 * int(ln / dx_r) + 1
        vdx = float(length) / (m - 1)
        width, area, wet_p = [], [], []
        for vs in range(m):
            x = float(vs) * vdx
            up = max(i for i, d in enumerate(a.dist) if d <= x)
            down = min(i for i, d in enumerate(a.dist) if f32(d) >= f32(x))
            x1, x2 = a.dist[up], a.dist[down]
            row_w, row_a, row_p = [], [], []
            for v in range(len(levels)):
                ys = (tw[up][v], tw[down][v], ta[up][v], ta[down][v], tp[up][v], tp[down][v])
                if x <= x2 + X_TOLERANCE:
                    if x1 == x2:
                        vals = (ys[0], ys[2], ys[4])
                    else:
                        vals = tuple(_interp(x1, x2, ys[2 * q], ys[2 * q + 1], x) for q in range(3))
                else:
                    vals = tuple(_extrap(x1, x2, ys[2 * q], ys[2 * q + 1], x) for q in range(3))
                row_w.append(vals[0])
                row_a.append(vals[1])
                row_p.append(vals[2])
            width.append(row_w)
            area.append(row_a)
            wet_p.append(row_p)
        out.append(Virtual(levels, width, area, wet_p, _beds(a, secs, length, m, vdx)))
    return out


def _beds(a: Assigned, secs: list[Section], length: float, m: int, vdx: float) -> list[float]:
    """HYDRO's interp_botelv_horizontal: each virtual section's bed, the
    lowest levels of the assigned sections either side, linear between."""
    mins = [secs[i].min_elev for i in a.sec]
    out = [_interp(a.dist[0], a.dist[1], mins[0], mins[1], 0.0) if len(a.sec) > 1 else mins[0]]
    for vs in range(1, m - 1):
        x = float(vs) * vdx
        up = max((i for i, d in enumerate(a.dist) if d <= x), default=-1)
        down = min((i for i, d in enumerate(a.dist) if d >= x), default=-1)
        if up == down and up >= 0:
            out.append(mins[up])
        else:
            out.append(_interp(a.dist[up], a.dist[down], mins[up], mins[down], x))
    n = len(a.sec)
    out.append(_interp(a.dist[n - 2], a.dist[n - 1], mins[n - 2], mins[n - 1], float(length)) if n > 1 else mins[0])
    return out
