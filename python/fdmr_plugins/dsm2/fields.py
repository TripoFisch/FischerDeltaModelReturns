"""HYDRO's results as published field files (docs/format.md).

HYDRO writes flow, area and water level for every channel every 5 minutes in
its HDF5 "tidefile", in feet and Pacific Standard Time. This publishes one
file per UTC day at 15-minute steps, in SI units:

- flow_up, flow_down: flow at the channel's upstream and downstream ends,
  positive downstream, m3/s, as 32-bit floats (a small slough carries a few
  m3/s beside channels carrying thousands);
- area: the channel's mean cross-section area, m2;
- level: the water surface, the mean of the two ends, m above DSM2's datum;

Water quality goes in a file of its own, `<day>.quality.fdf`, so that moving
parcels does not mean downloading it: with QUAL's output, ec (uS/cm, specific
conductance as QUAL computes it) and salinity (psu, PSS-78 from the math
library), each the channel's mean; with the fingerprint study's output,
source:<group> for each water source, the share (0 to 1) of the channel's
water that came from it; with the sediment run's (GTM), ssc, suspended
sediment, mg/L, the mean of the channel's two ends; bed_mud, the sediment
settled on the channel's bed, kg/m2, and erosion, the rate it is scoured
back up, kg/m2/s, each the mean over the channel's cells (for pollutants
that ride on the sediment, issue #16).

A reader works out velocity (flow / area) and volume (area x length) itself.
"""

from __future__ import annotations

import re
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import fdmr_py
import numpy as np

from .dss import PST

FT = 0.3048
CFS = FT**3
DAY = 86_400
FIELDS = ["flow_up", "flow_down", "area", "level"]


def tidefile_start(attr: bytes | str) -> int:
    """The UTC time of a tidefile's first record, from its start_time attribute (PST)."""
    s = attr.decode() if isinstance(attr, bytes) else str(attr)
    return int(datetime.strptime(s.strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()) + PST


_UNIT_S = {"min": 60, "hour": 3600, "day": 86_400}


def interval_s(attr: bytes | str) -> int:
    """A series' step, s, from its `interval` attribute ("5min", "15min", "1hour", "1day")."""
    s = (attr.decode() if isinstance(attr, bytes) else str(attr)).strip().lower()
    m = re.fullmatch(r"(\d+)\s*(min|hour|day)", s)
    if not m:
        raise ValueError(f"an interval not understood: {s!r}")
    return int(m.group(1)) * _UNIT_S[m.group(2)]


@dataclass(frozen=True)
class Constituents:
    """Concentrations in a QUAL or GTM HDF5 output, indexed (record,
    constituent, element), or (record, constituent, channel, end) for GTM's
    channel ends, which are averaged."""

    names: list[str]
    data: Any  # an h5py dataset, or an array indexed the same way
    t0: int  # UTC time of the first record
    rec_s: int  # the file's own step, s

    @classmethod
    def open(cls, stack: ExitStack, path: Path, dataset: str) -> tuple[Any, Constituents]:
        """An output file, closed with `stack`, and its `dataset`."""
        import h5py

        h = stack.enter_context(h5py.File(path, "r"))
        data = h[dataset]
        names = [x.decode().strip() for x in h["output/constituent_names"][:]]
        return h, cls(names, data, tidefile_start(data.attrs["start_time"][0]), interval_s(data.attrs["interval"][0]))

    def get(self, k: int, a: int, steps: int, step: int, width: int) -> np.ndarray:
        """Constituent k at `steps` published steps of `step` s from UTC time a,
        as (steps, width); missing (NaN) where the file holds no record."""
        if step % self.rec_s:
            raise ValueError(f"a {step} s published step is not a whole number of the output's {self.rec_s} s")
        every = step // self.rec_s
        out = np.full((steps, width), np.nan)
        j0 = (a - self.t0) // self.rec_s
        if j0 >= 0:
            have = np.asarray(self.data[j0 : j0 + steps * every : every, k])
            if have.ndim == 3:  # a channel's two ends
                have = have.mean(axis=2)
            out[: have.shape[0]] = have
        return out


def _bed(sediment_file: Path, gtm: Any, ssc: Constituents) -> Constituents | None:
    """The settled bed and its erosion, cell by cell (gtm-sediment.patch,
    <output>_bed.bin, written with GTM's output), averaged over each channel's
    cells; none without the file."""
    bed_file = sediment_file.with_name(sediment_file.stem + "_bed.bin")
    if not bed_file.exists():
        return None
    ch = gtm["geometry/channel"][:]
    n_cell = int(ch["end_cell"].max())
    raw = np.fromfile(bed_file, dtype="<f4")
    raw = raw[: raw.size // (2 * n_cell) * 2 * n_cell].reshape(-1, 2, n_cell)
    members = [np.arange(s - 1, e) for s, e in zip(ch["start_cell"], ch["end_cell"])]
    bed = np.stack([np.stack([raw[:, k, m].mean(axis=1) for m in members], axis=1) for k in (0, 1)], axis=1)
    return Constituents(["bed_mud", "erosion"], bed, ssc.t0, ssc.rec_s)


@dataclass(frozen=True)
class _Quality:
    """The water-quality outputs a run has (`write_days`)."""

    ec: Constituents | None = None  # QUAL's channels
    pool_ec: Constituents | None = None  # QUAL's reservoirs
    temperature: Constituents | None = None
    ssc: Constituents | None = None  # GTM's channel ends
    bed: Constituents | None = None
    sources: Constituents | None = None  # the fingerprint study's

    def fields(self, a: int, steps: int, step: int, n: int) -> list[tuple]:
        """The day's quality fields for `n` channels."""
        out: list[tuple] = []
        if self.ec is not None:
            flat = self.ec.get(self.ec.names.index("ec"), a, steps, step, n).ravel().tolist()
            out += [("ec", "uS/cm", True, flat), ("salinity", "psu", True, fdmr_py.practical_salinity(flat))]
        if self.temperature is not None:
            t = self.temperature.get(self.temperature.names.index("temp"), a, steps, step, n)
            out.append(("temperature", "degC", True, t.ravel().tolist()))
        if self.ssc is not None:
            out.append(("ssc", "mg/L", True, self.ssc.get(self.ssc.names.index("ssc"), a, steps, step, n).ravel().tolist()))
            if self.bed is not None:
                for k, (name, unit) in enumerate((("bed_mud", "kg/m2"), ("erosion", "kg/m2/s"))):
                    out.append((name, unit, True, self.bed.get(k, a, steps, step, n).ravel().tolist()))
        if self.sources is not None:
            for k, g in enumerate(self.sources.names):
                share = np.clip(self.sources.get(k, a, steps, step, n) / 100.0, 0.0, 1.0)
                out.append((f"source:{g}", "1", True, share.ravel().tolist()))
        return out


def _open_quality(stack: ExitStack, qual_file: Path | None, sources_file: Path | None, temp_file: Path | None,
                  sediment_file: Path | None) -> _Quality:
    ec = pool_ec = temperature = ssc = bed = sources = None
    if qual_file:
        h, chan = Constituents.open(stack, qual_file, "output/channel avg concentration")
        if "ec" in chan.names:
            # The reservoirs' records are on the channels' clock (study.with_hdf5_output).
            ec, pool_ec = chan, Constituents(chan.names, h["output/reservoir concentration"], chan.t0, chan.rec_s)
    if sources_file:
        _, sources = Constituents.open(stack, sources_file, "output/channel avg concentration")
    if sediment_file:
        h, ssc = Constituents.open(stack, sediment_file, "output/channel concentration")
        bed = _bed(Path(sediment_file), h, ssc)
    if temp_file:
        _, temperature = Constituents.open(stack, temp_file, "output/channel avg concentration")
    return _Quality(ec, pool_ec, temperature, ssc, bed, sources)


@dataclass(frozen=True)
class _Junctions:
    """Where each external flow joins the network (`write_days`): one element
    per junction (in `node_ids` order), then one per pool."""

    node_ids: list[int]
    extras: Any  # grid.Extras
    target: np.ndarray  # each external flow's element, -1 where it is none of them
    is_export: np.ndarray  # whether each is one of the named exports

    @classmethod
    def of(cls, node_ids: list[int], extras: Any, exports: set[str] | None) -> _Junctions:
        k_of = {n: i for i, n in enumerate(node_ids)}
        k_of.update({("pool", p["id"]): len(node_ids) + j for j, p in enumerate(extras.pools)})
        target = np.array([k_of.get(e["node"], -1) if "node" in e else k_of[("pool", e["pool"])] for e in extras.external])
        is_export = np.array([e["name"] in (exports or set()) for e in extras.external])
        return cls(node_ids, extras, target, is_export)

    @property
    def size(self) -> int:
        return len(self.node_ids) + len(self.extras.pools)

    def fields(self, qx: np.ndarray, height: np.ndarray, pool_ec: np.ndarray | None) -> list[tuple]:
        """The day's node fields from HYDRO's external flows `qx` (m3/s,
        positive into the system), its pools' water surface `height` (m) and,
        with QUAL's output, the pools' ec."""
        steps, n_aux, n_j = qx.shape[0], self.size, len(self.node_ids)
        inflow = np.zeros((steps, n_aux))
        export = np.zeros((steps, n_aux))
        withdrawal = np.zeros((steps, n_aux))
        ok = self.target >= 0
        np.add.at(inflow.T, self.target[ok], np.clip(qx[:, ok], 0, None).T)
        taken = np.clip(-qx, 0, None)
        np.add.at(export.T, self.target[ok & self.is_export], taken[:, ok & self.is_export].T)
        np.add.at(withdrawal.T, self.target[ok & ~self.is_export], taken[:, ok & ~self.is_export].T)
        volume = np.full((steps, n_aux), np.nan)
        for j, p in enumerate(self.extras.pools):
            volume[:, n_j + j] = np.clip(height[:, j] - p["bottom_m"], 0, None) * p["area_m2"]
        out = [
            ("inflow", "m3/s", True, inflow.ravel().tolist()),
            ("export", "m3/s", True, export.ravel().tolist()),
            ("withdrawal", "m3/s", True, withdrawal.ravel().tolist()),
            ("volume", "m3", False, volume.ravel().tolist()),
        ]
        if pool_ec is not None:
            ec_nodes = np.full((steps, n_aux), np.nan)
            ec_nodes[:, n_j:] = pool_ec
            out.append(("ec", "uS/cm", True, ec_nodes.ravel().tolist()))
            # Each pool's salinity, by the channels' own conversion (PSS-78), for the map's salinity layer.
            out.append(("salinity", "psu", True, fdmr_py.practical_salinity(ec_nodes.ravel().tolist())))
        return out


def write_days(
    tidefile: Path, reach: str, out_dir: Path, start: int, end: int, step: int = 900,
    node_ids: list[int] | None = None, extras=None, exports: set[str] | None = None,
    qual_file: Path | None = None,
    sources_file: Path | None = None,
    temp_file: Path | None = None,
    sediment_file: Path | None = None,
) -> list[str]:
    """Field files for every UTC day overlapping [start, end); returns the day names.

    With `node_ids` and `extras` (grid.Extras), each day also gets:

    - `<day>.nodes.fdf`: one element per junction (in `node_ids` order), then
      one per pool. `inflow`, `export` and `withdrawal` (m3/s) are the water
      coming in from outside there, taken by the named exports, and taken by
      anything else (farms, diversions). `volume` (m3) is each pool's water,
      no value at plain junctions.
    - `<day>.links.fdf`: one element per pool connection, `flow` (m3/s),
      positive from the pool to its junction (HYDRO's sign, checked 25 Nov 2026
      against each pool's water budget).
    """
    import h5py

    out_dir.mkdir(parents=True, exist_ok=True)
    days = []
    with ExitStack() as stack:
        quality = _open_quality(stack, qual_file, sources_file, temp_file, sediment_file)
        f = stack.enter_context(h5py.File(tidefile, "r"))
        junctions = _Junctions.of(node_ids, extras, exports) if node_ids is not None and extras is not None else None
        flow, area, stage = f["hydro/data/channel flow"], f["hydro/data/channel avg area"], f["hydro/data/channel stage"]
        # The tidefile's "channel stage" is depth above the channel bed at each end
        # (checked 25 Nov 2026: 59.9 ft over a bed at -54.5 ft at a main river
        # channel); the water surface is the bed plus that depth.
        bottom = f["hydro/geometry/channel_bottom"][:]  # (2, channels), ft
        t5 = tidefile_start(flow.attrs["start_time"][0])
        rec_s = interval_s(flow.attrs["interval"][0])  # the tidefile's own step (5 minutes, as the study sets it)
        if step % rec_s:
            raise ValueError(f"a {step} s published step is not a whole number of the tidefile's {rec_s} s")
        every = step // rec_s
        n5 = flow.shape[0]
        for d0 in range(start // DAY * DAY, end, DAY):
            a, b = max(d0, start), min(d0 + DAY, end)
            a += (-(a - t5)) % step  # first step on the grid and inside the tidefile
            i0, i1 = (a - t5) // rec_s, min(n5, (b - t5 + rec_s - 1) // rec_s)
            if i0 < 0 or i0 >= i1:
                continue
            q = flow[i0:i1:every, :, :] * CFS
            steps, n = q.shape[0], q.shape[1]
            ar = area[i0:i1:every, :] * FT**2
            lv = (stage[i0:i1:every, :, :] + bottom.T[None, :, :]).mean(axis=2) * FT
            name = datetime.fromtimestamp(d0, timezone.utc).strftime("%Y-%m-%d")
            fields = [
                ("flow_up", "m3/s", False, q[:, :, 0].ravel().tolist()),
                ("flow_down", "m3/s", False, q[:, :, 1].ravel().tolist()),
                ("area", "m2", True, ar.ravel().tolist()),
                ("level", "m", True, lv.ravel().tolist()),
            ]
            fdmr_py.write_field_file(str(out_dir / f"{name}.fdf"), reach, 1, n, 1, steps, a, step, fields)
            q_fields = quality.fields(a, steps, step, n)
            if q_fields:
                fdmr_py.write_field_file(str(out_dir / f"{name}.quality.fdf"), f"{reach}:quality", 1, n, 1, steps, a, step, q_fields)
            if junctions is not None:
                pool_ec = None
                if quality.pool_ec is not None:
                    pool_ec = quality.pool_ec.get(quality.pool_ec.names.index("ec"), a, steps, step, len(extras.pools))
                node_fields = junctions.fields(f["hydro/data/qext flow"][i0:i1:every, :] * CFS,
                                               f["hydro/data/reservoir height"][i0:i1:every, :] * FT, pool_ec)
                fdmr_py.write_field_file(
                    str(out_dir / f"{name}.nodes.fdf"), f"{reach}:nodes", 1, junctions.size, 1, steps, a, step, node_fields
                )
                links = f["hydro/data/reservoir flow"][i0:i1:every, :] * CFS
                fdmr_py.write_field_file(
                    str(out_dir / f"{name}.links.fdf"), f"{reach}:links", 1, links.shape[1], 1, steps, a, step,
                    [("flow", "m3/s", False, links.ravel().tolist())],
                )
            days.append(name)
    return days
