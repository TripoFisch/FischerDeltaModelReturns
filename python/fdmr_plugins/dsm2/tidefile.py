"""A tidefile in DSM2's format from our own solver (#120), so that DWR's QUAL
(salinity, temperature) and GTM (sediment) run on our flows.

What they read, from DSM2 v8.5.1's source (ref:dsm2, the build the runner
uses; paths below are under its dsm2/src):

- The `hydro` group's attributes (hdf_tidefile/hdf5_read_attributes.f90,
  tide_time.f90; gtm_core/hdf_util.f90). "Start time" is the first record's
  time in minutes since 31 Dec 1899 (DSM2's julian minute), Pacific Standard
  Time. "Time interval" is in minutes and "Number of intervals" counts the
  records. QUAL takes the record for a time t as (t - start) / interval,
  rounded up (getHDF5IndexAtOrBeyondTime). The counts (channels, reservoirs,
  external flows, computational points...) are checked against the grid.
  GTM also reads "Hydro theta" and "Number of quadrature points".
- `hydro/input` and `hydro/geometry`: every input table HYDRO read, and its
  computational points and virtual cross-sections. QUAL and GTM build their
  grids from them (fixed/read_grid_from_tidefile.f90,
  gtm_core/hydro_data_tidefile.f90). QUAL's own input files then add only
  its concentrations and outputs. Written from DWR's inputs as the driver
  reads them, as HYDRO writes them (`layout`, #144: no HYDRO run), or
  copied unchanged from a tidefile HYDRO wrote.
- `hydro/data`: one record per interval, 32-bit floats, in feet and cfs,
  each dataset with attributes `start_time` ("YYYY-MM-DD HH:MM:SS", PST)
  and `interval` ("5min").

QUAL reads these (hdf_tidefile/hdf5_read.f90):
- "channel stage", (records, channels, 2): depth above the channel's bed at
  each end (geometry/channel_bottom), ft, at the record's time;
- "channel flow", (records, channels, 2): flow at each end, cfs, positive
  downstream. It is the mean over the interval ending at the record, with
  each step weighted theta at its end and 1 - theta at its start
  (hydrolib/tidefile.f90, AverageFlow). On that weighting a channel's water
  changes by exactly its end flows;
- "channel area", (records, channels, 2): the flow area at each end, ft²;
- "channel avg area", (records, channels): the channel's water over its
  length, ft². Each step, QUAL resets each channel's parcels to this volume
  (qual/qual.f90);
- "reservoir height": each reservoir's water surface, ft. QUAL works out the
  volume from it by DWR's area table (qual/process_tide.f90);
- "reservoir flow", (records, connections): positive out of the reservoir,
  cfs, the interval's mean;
- "qext flow": each external flow, cfs, the interval's mean;
- "transfer flow": each transfer between objects, the interval's mean.

GTM reads the values at the record's time at HYDRO's computational points
(gtm_core/hydro_data_tidefile.f90). These are "inst flow" and "inst water
surface", (records, points), and "inst reservoir flow", "inst qext flow",
"inst transfer flow" and "reservoir height". GTM works out areas itself
from the virtual cross-sections.

HYDRO's flow through each gate device ("inst device flow") is read by
neither, and is not written: our gates are links with no devices.

From our solver (`from_solver`), on the sections it ran on:
- each channel end's level and flow are its end points'. The interval's mean
  flow is weighted theta at the step's end and 1 - theta at its start, as
  HYDRO's is. Over every step, each channel's water then changes by exactly
  its end flows (fdmr_math's `channel_volumes`);
- the end areas, and the water each channel holds, come from the solver's
  own sections: the mean area is that water over the channel's length;
- a pool's level, and the flows through its openings, weighted in the same
  way. A gate on a channel end is a link: the channel end's flow is the
  gate's flow, whatever set it (replayed today, operated later);
- the external flows: `run.qext` holds each at each record's time (#138),
  written as it is to "inst qext flow" and weighted in the same way for
  "qext flow", as HYDRO records them (hydrolib/tidefile.f90). The solver
  took one at a node at the step's end, which the node passes into the
  channels' end flows, and one into a pool weighted so already, as HYDRO's
  reservoirs take it (hydrolib/reservoirs.f90): on either, the weighted
  record is the water each received over the interval;
- the computational points' level and flow, drawn linearly from the
  solver's points by distance along the channel.

Record 0 is the window's start: the solver's starting state.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from .layout import DSM2_VERSION, TIME_CHUNK, Layout

FT = 0.3048
CFS = FT**3
DSM2_EPOCH = datetime(1899, 12, 31, tzinfo=timezone.utc)  # julian minute 0 (common/utilities.f90, cdt2jmin)


@dataclass
class Records:
    """A tidefile's data over n records, the first at the window's start, in SI."""

    level: np.ndarray  # (n, channels, 2) m: the water surface at each channel end
    flow: np.ndarray  # (n, channels, 2) m3/s, positive downstream, the interval's mean
    area: np.ndarray  # (n, channels, 2) m2, at each end
    mean_area: np.ndarray  # (n, channels) m2: the channel's water over its length
    pool_level: np.ndarray  # (n, reservoirs) m
    pool_flow: np.ndarray  # (n, connections) m3/s out of the reservoir, the interval's mean
    qext: np.ndarray  # (n, external flows) m3/s, the interval's mean
    transfer: np.ndarray  # (n, transfers) m3/s, the interval's mean
    point_level: np.ndarray  # (n, computational points) m, at the record's time
    point_flow: np.ndarray  # (n, computational points) m3/s, at the record's time
    pool_flow_now: np.ndarray  # (n, connections) m3/s, at the record's time
    qext_now: np.ndarray  # (n, external flows) m3/s, at the record's time
    transfer_now: np.ndarray  # (n, transfers) m3/s, at the record's time

    @property
    def n(self) -> int:
        return self.level.shape[0]


# Each dataset of hydro/data: the Records field it holds, and its scale from SI to DSM2's units.
DATASETS = {
    "channel stage": ("level", 1 / FT),  # less the bed, below
    "channel flow": ("flow", 1 / CFS),
    "channel area": ("area", 1 / FT**2),
    "channel avg area": ("mean_area", 1 / FT**2),
    "reservoir height": ("pool_level", 1 / FT),
    "reservoir flow": ("pool_flow", 1 / CFS),
    "qext flow": ("qext", 1 / CFS),
    "transfer flow": ("transfer", 1 / CFS),
    "inst water surface": ("point_level", 1 / FT),
    "inst flow": ("point_flow", 1 / CFS),
    "inst reservoir flow": ("pool_flow_now", 1 / CFS),
    "inst qext flow": ("qext_now", 1 / CFS),
    "inst transfer flow": ("transfer_now", 1 / CFS),
}


def from_tidefile(path: Path, first: int, n: int) -> Records:
    """HYDRO's own records `first` to `first + n - 1`, in SI (the identity test)."""
    import h5py

    with h5py.File(path, "r") as f:
        d = f["hydro/data"]
        bottom = f["hydro/geometry/channel_bottom"][:].astype(float).T  # (channels, 2) ft
        win = slice(first, first + n)
        got = {}
        for name, (attr, scale) in DATASETS.items():
            v = d[name][win].astype(float)
            if name == "channel stage":
                v = v + bottom[None]
            got[attr] = v / scale
    return Records(**got)


def _blend(prev: np.ndarray, now: np.ndarray, theta: float) -> np.ndarray:
    """Each record's interval mean, theta at its end and 1 - theta at its start;
    record 0, with no interval before it, its own value."""
    out = now.copy()
    out[1:] = theta * now[1:] + (1.0 - theta) * prev[:-1]
    return out


def from_solver(layout, net, run, e: np.ndarray, points, pool_sizes: list[int] | None = None) -> Records:
    """Our solver's records over a window (`network.read`, then
    `network.simulate(..., every=1, points=True)`, or with gates operated
    `operate.simulate(..., points=True)`): e is the elements' unknowns at
    each step, `points` the channels' state at the start and at each step.
    `layout`: the tidefile's layout from the driver (`layout.Layout.from_inputs`,
    #144), or the path of the HYDRO tidefile the network was read from.
    `pool_sizes`: each pool's unknowns, where its gated openings add their
    devices' flows (`operate.pool_sizes`); none, its level and its
    openings' flows."""
    lay = layout if isinstance(layout, Layout) else Layout.read(layout)
    if net.flooded:
        raise ValueError("a tidefile is written for DWR's grid: a flooded 2D block has no place in it")
    if run.qext is None:
        raise ValueError("the run has no external flows kept one by one (network.read keeps them)")
    n = run.steps + 1
    if points.volume.shape[0] != n or e.shape[0] != run.steps:
        raise ValueError("a tidefile needs every step: simulate with every=1 and points")
    if lay.interval * 60 != run.dt:
        raise ValueError(f"the run's step ({run.dt:g} s) is not the tidefile's interval")
    if lay.transfers:
        raise ValueError("the layout has transfers between objects, which our network does not carry")
    numbers = lay.channel_numbers
    cp = lay.comp_points
    n_conn = lay.connections
    if numbers != list(net.channel_ids):
        raise ValueError("the network's channels are not in the tidefile's order")
    theta = run.theta
    level = np.stack([np.stack([z[:, 0], z[:, -1]], axis=1) for z in points.z], axis=1)
    q_now = np.stack([np.stack([q[:, 0], q[:, -1]], axis=1) for q in points.q], axis=1)
    lengths = np.array([c[2] for c in net.channels])

    # The pools: each one's unknowns are its level, then its openings' flows into it.
    start = run.initial[2]
    pool_level = np.empty((n, len(net.pools)))
    into = np.zeros((n, n_conn))  # each connection's flow into its reservoir, at the record's time
    off = 0
    for p, pool in enumerate(net.pools):
        size = pool_sizes[p] if pool_sizes else 1 + len(pool[1])
        pool_level[0, p] = start[p][0]
        pool_level[1:, p] = e[:, off]
        for j, col in enumerate(net.pool_columns[p]):
            into[0, col] = start[p][1 + j]
            into[1:, col] = e[:, off + 1 + j]
        off += size + 1  # its unknowns, then the water it holds

    # The external flows, each at each record's time: weighted once for the interval's mean (#138).
    qx = run.qext
    qext = _blend(qx, qx, theta)

    # HYDRO's computational points, drawn from ours by distance along the channel.
    pl = np.empty((n, len(cp)))
    pq = np.empty((n, len(cp)))
    for i, (c1, dist) in enumerate(zip(cp["channel"], cp["distance"])):
        c = int(c1) - 1
        m = points.z[c].shape[1]
        x = min(max(float(dist) * FT / lengths[c] * (m - 1), 0.0), m - 1.0)
        j = min(int(x), m - 2)
        w = x - j
        pl[:, i] = (1 - w) * points.z[c][:, j] + w * points.z[c][:, j + 1]
        pq[:, i] = (1 - w) * points.q[c][:, j] + w * points.q[c][:, j + 1]

    none = np.zeros((n, 1))  # no transfers: HYDRO keeps a column even so
    return Records(
        level=level, flow=_blend(q_now, q_now, theta), area=points.area, mean_area=points.volume / lengths[None, :],
        pool_level=pool_level, pool_flow=-_blend(into, into, theta), qext=qext, transfer=none,
        point_level=pl, point_flow=pq, pool_flow_now=-into, qext_now=qx, transfer_now=none,
    )


def _copy_attrs(src, dst) -> None:
    """Every attribute of src onto dst, with its exact type (DSM2 reads its
    strings as fixed-length)."""
    import h5py

    for name in src.attrs:
        if name in ("DIMENSION_LIST", "REFERENCE_LIST"):
            continue
        a = h5py.h5a.open(src.id, name.encode())
        buf = np.empty(a.shape, dtype=a.dtype)
        a.read(buf)
        b = h5py.h5a.create(dst.id, name.encode(), a.get_type(), a.get_space())
        b.write(buf)


def julmin_label(jmin: int) -> tuple[str, str]:
    """DSM2's two labels for a julian minute: "30NOV2022 2400" (midnight as
    the day before's 2400) and "2022-12-01 00:00:00"."""
    t = DSM2_EPOCH + timedelta(minutes=jmin)
    iso = t.strftime("%Y-%m-%d %H:%M:%S")
    if t.hour == 0 and t.minute == 0:
        return (t - timedelta(days=1)).strftime("%d%b%Y").upper() + " 2400", iso
    return t.strftime("%d%b%Y %H%M").upper(), iso


def _shapes(lay: Layout) -> dict:
    """Each dataset's shape past its records: a HYDRO tidefile's own, or what
    HYDRO would write for a layout from the driver (one column of transfers
    even with none, as HYDRO keeps)."""
    if lay.source is not None:
        import h5py

        with h5py.File(lay.source, "r") as f:
            return {name: f["hydro/data"][name].shape[1:] for name in DATASETS}
    a = lay.attrs
    ch, cp, res, conn = a["Number of channels"], a["Number of comp pts"], a["Number of reservoirs"], lay.connections
    q, tr = a["Number of QExt"], max(1, a["Number of flow transfers"])
    return {"channel stage": (ch, 2), "channel flow": (ch, 2), "channel area": (ch, 2), "channel avg area": (ch,),
            "reservoir height": (res,), "reservoir flow": (conn,), "qext flow": (q,), "transfer flow": (tr,),
            "inst water surface": (cp,), "inst flow": (cp,), "inst reservoir flow": (conn,), "inst qext flow": (q,),
            "inst transfer flow": (tr,)}


def _series_attrs(ds, iso: str, interval: int) -> None:
    """A dataset's time-series attributes, as HYDRO writes them
    (hdf_tidefile/hdf5_init.f90, AddTimeSeriesAttributes)."""
    for name, text in (("CLASS", "TIMESERIES"), ("start_time", iso), ("interval", f"{interval}min"),
                       ("model", "Hydro"), ("model_version", DSM2_VERSION[:3])):
        ds.attrs.create(name, np.array([text.encode()]), dtype=f"S{len(text)}")


def write(layout, out: Path, first: int, rec: Records, source: str, keep_before: bool = False) -> None:
    """A tidefile at `out`: the layout's attributes, input tables and
    geometry, and its data `rec`, whose record 0 falls at the layout's
    record `first`. `layout`: from the driver (`layout.Layout.from_inputs`,
    #144: no HYDRO run), or the path of a HYDRO tidefile, whose layout is
    copied unchanged. `source` says where the data came from (an attribute
    of its own, "Data source").

    With `keep_before`, a HYDRO tidefile's own records before `first` are
    kept ahead of `rec`, and the file starts where that tidefile does:
    HYDRO's flows up to a moment, then ours. QUAL cannot chain two
    tidefiles for this: it keys its TIDEFILE table by start, sorted as
    text, so "prev" comes before "runtime" and is refused (seen 29 Nov 2026)."""
    import h5py

    lay = layout if isinstance(layout, Layout) else Layout.read(layout)
    if keep_before and lay.source is None:
        raise ValueError("keep_before needs a tidefile with records before the window")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shapes = _shapes(lay)
    for name, (attr, _) in DATASETS.items():
        want = (rec.n, *shapes[name])
        if getattr(rec, attr).shape != want:
            raise ValueError(f"{name}: {getattr(rec, attr).shape} against the tidefile's {want}")
    bottom = lay.bottom  # (channels, 2) ft
    ahead = first if keep_before else 0
    start = lay.start + (first - ahead) * lay.interval
    total = ahead + rec.n
    _, iso = julmin_label(start)
    with h5py.File(out, "w") as dst:
        top = dst.create_group("hydro")
        lay.write(top, start, total)
        top.attrs["Data source"] = np.bytes_(source)
        data = top.create_group("data")
        src = h5py.File(lay.source, "r") if lay.source is not None else None
        try:
            if src is not None:
                _copy_attrs(src["hydro/data"], data)
            else:
                data.attrs.create("Start Time", np.array([start], dtype=np.int32))
                data.attrs.create("Time Interval", np.array([lay.interval], dtype=np.int32))
            for name, (attr, scale) in DATASETS.items():
                v = getattr(rec, attr) * scale
                if name == "channel stage":
                    v = v - bottom[None]  # depth above the bed, ft
                if src is not None:
                    ds0 = src["hydro/data"][name]
                    chunks = (min(ds0.chunks[0], total), *ds0.chunks[1:]) if ds0.chunks else None
                else:
                    ds0 = None
                    chunks = (min(TIME_CHUNK, total), *shapes[name]) if all(shapes[name]) else None
                ds = data.create_dataset(name, shape=(total, *shapes[name]), dtype=np.float32, chunks=chunks)
                for k in range(0, ahead, 4096):  # HYDRO's records, as they are
                    ds[k:min(k + 4096, ahead)] = ds0[k:min(k + 4096, ahead)]
                ds[ahead:] = v.astype(np.float32)
                if ds0 is not None:
                    _copy_attrs(ds0, ds)
                    ds.attrs.modify("start_time", np.array([iso.encode()], dtype=ds0.attrs["start_time"].dtype))
                else:
                    _series_attrs(ds, iso, lay.interval)
        finally:
            if src is not None:
                src.close()
