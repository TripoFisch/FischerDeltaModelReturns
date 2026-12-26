"""A DSM2 tidefile's layout from the driver, with no HYDRO run (#144).

QUAL and GTM build their grids from a tidefile's layout, not from their own
input files: the `hydro` group's attributes, every input table HYDRO read
(`hydro/input`) and HYDRO's geometry (`hydro/geometry`: its computational
points, virtual cross-sections, channel bottoms, and the external flows'
order and connections). Our solver's tidefile (`tidefile.write`) used to
take that layout from HYDRO, run over the window's first day for nothing
else (#126). This module writes the same layout from DWR's inputs as the
driver reads them (`driver.read`), as HYDRO itself writes it. Each piece
follows DSM2 8.5.1's code (ref:dsm2; paths under its dsm2/src):

- **The input tables** (`hydro/input`): every table of HYDRO's input profile
  (input_storage/generate.py, "Hydro"), as input_storage keeps them: the rows
  kept after layering, sorted by identifier, typed field by field (numbers
  read with strtod or as integers, text null-padded), each an HDF5 table of
  10-row chunks compressed at level 6 (H5TBmake_table). The `layers` table
  lists the files read (input_storage's LayerManager): each path as written,
  in lower case, cut at 64 characters, uncompressed.
- **The nodes** (fixed/process_channel.f90, order_nodes): HYDRO numbers the
  nodes joined by two or more channel ends first, in rising order of their
  map number, then the rest, the same way.
- **The external flows** (hydrolib/check_fixed_hydro.f90): boundary flows,
  then sources at nodes, then sources into reservoirs, each table in its
  order. A flow at a node names the node as Fortran's list-directed integer
  (12 characters, right-aligned; fixed/process_input_node.f90); one into a
  reservoir names the reservoir. Each node's and reservoir's flows are
  listed in that order (`node_flow_connections`,
  `reservoir_flow_connections`).
- **The reservoirs' nodes** (fixed/process_reservoir.f90, common/gates.f90):
  each reservoir's connections in their table's order, then the gates from
  it in the gate table's order.
- **The computational points** (hydrolib/channel_schematic.f90 and
  hydrolib/linear.f90, SUBDVD): a channel no longer than its DX has its two
  ends; a longer one is cut into int(length / DX) equal reaches. DX is held
  in single precision (common/grid_data.f90, chan_dx), as HYDRO holds it.
- **The virtual cross-sections** (hydrolib/virtual_xsect.f90): `sections`,
  which repeats HYDRO's arithmetic; about a tenth of the rows differ from
  HYDRO's in the last bit (the build's fast floating point, #220), which
  only GTM reads. Each channel's bottom at its ends is its first and last
  virtual section's lowest level, in single precision.
- **The attributes** (hdf_tidefile/hdf5_write_attributes.f90, hdf5_init.f90):
  the counts, DSM2's fixed array limits, the time weighting, three
  quadrature points (common/grid_data.f90), and the version of the format
  (DSM2 v8.5.1). The data's source is said in an attribute of its own
  ("Data source", `tidefile.write`).

The layout of a tidefile HYDRO did write can be read back unchanged
(`Layout.read`), for the tools that compare our records with HYDRO's on its
own file. Nothing here reads the time series: the layout is the grid and
the tables, whatever the window.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from .dss import PST

# The format's version and DSM2's fixed limits, as HYDRO v8.5.1 writes them (ref:dsm2).
DSM2_VERSION = "v8.5.1"
GIT_BUILD = "1"
GIT_GUID = "c7e9f0c"  # DSM2 v8.5.1's commit (its tag), as the runner's build records it
MAX_RESERVOIRS = 100  # DSM2's most reservoirs (ref:dsm2, common/network.F90, MaxNres)
MAX_CHANNELS = 800  # DSM2's most channels (ref:dsm2, common/network.F90, MaxChannels)
MAX_QEXT = 1100  # DSM2's most external flows (ref:dsm2, common/grid_data.f90, max_qext)
MAX_TRANSFERS = 50  # DSM2's most transfers (ref:dsm2, common/grid_data.f90, max_obj2obj)
QUADRATURE_POINTS = 3  # HYDRO's quadrature points in a reach (ref:dsm2, common/grid_data.f90, nquadpts)
OBJ_NODE, OBJ_RESERVOIR = 2, 3  # common/constants.f90
TIME_CHUNK = 16  # records in a data chunk (ref:dsm2, hdf_tidefile/hdf5_modules.f90)
NAME = 32  # characters in a DSM2 name (ref:dsm2, input_storage/generate.py, DSM2_NAME_LEN)
DSM2_EPOCH = datetime(1899, 12, 31, tzinfo=timezone.utc)  # julian minute 0 (common/utilities.f90, cdt2jmin)
EPOCH = int(DSM2_EPOCH.timestamp())  # DSM2's julian minute 0, on its PST clock

# Each table's record as input_storage lays it out in memory and HDF5 stores
# it: (record size, "field format offset, ..."), from input_storage/generate.py
# (sizes) and the C structures it generates (offsets).
_INPUT = {
    "envvar": (168, "name S32 0, value S128 32"),
    "scalar": (104, "name S32 0, value S64 32"),
    "io_file": (176, "model S8 0, type S8 8, io S8 16, interval S16 24, file S128 40"),
    "channel": (48, "chan_no i4 0, length i4 4, manning f8 8, dispersion f8 16, upnode i4 24, downnode i4 28, dx f8 32"),
    "xsect": (152, "chan_no i4 0, dist f8 8, file S128 16"),
    "xsect_layer": (56, "chan_no i4 0, dist f8 8, elev f8 16, area f8 24, width f8 32, wet_perim f8 40"),
    "reservoir": (56, "name S32 0, area f8 32, bot_elev f8 40"),
    "reservoir_vol": (56, "res_name S32 0, elev f8 32, area f8 40"),
    "reservoir_connection": (64, "res_name S32 0, node i4 32, coef_in f8 40, coef_out f8 48"),
    "gate": (92, "name S32 0, from_obj S16 32, from_identifier S32 48, to_node i4 80"),
    "gate_weir_device": (136, "gate_name S32 0, device S32 32, nduplicate f8 64, width f8 72, elev f8 80, height f8 88, "
                              "cf_from_node f8 96, cf_to_node f8 104, default_op S16 112"),
    "gate_pipe_device": (128, "gate_name S32 0, device S32 32, nduplicate f8 64, radius f8 72, elev f8 80, "
                              "cf_from_node f8 88, cf_to_node f8 96, default_op S16 104"),
    "transfer": (136, "name S32 0, from_obj S16 32, from_identifier S32 48, to_obj S16 80, to_identifier S32 96"),
    "channel_ic": (40, "chan_no i4 0, distance S8 4, stage f8 16, flow f8 24"),
    "reservoir_ic": (48, "res_name S32 0, stage f8 32"),
    "operating_rule": (1064, "name S32 0, action S512 32, trigger S512 544"),
    "oprule_expression": (552, "name S32 0, definition S512 32"),
    "oprule_time_series": (568, "name S32 0, fillin S8 32, file S128 40, path S392 168"),
    "boundary_stage": (572, "name S32 0, node i4 32, fillin S8 36, file S128 44, path S392 172"),
    "boundary_flow": (576, "name S32 0, node i4 32, sign i4 36, fillin S8 40, file S128 48, path S392 176"),
    "source_flow": (576, "name S32 0, node i4 32, sign i4 36, fillin S8 40, file S128 48, path S392 176"),
    "source_flow_reservoir": (604, "name S32 0, res_name S32 32, sign i4 64, fillin S8 68, file S128 76, path S392 204"),
    "input_gate": (616, "gate_name S32 0, device S32 32, variable S16 64, fillin S8 80, file S128 88, path S392 216"),
    "input_transfer_flow": (568, "transfer_name S32 0, fillin S8 32, file S128 40, path S392 168"),
    "output_channel": (228, "name S32 0, chan_no i4 32, distance S8 36, variable S16 44, interval S16 60, "
                            "period_op S16 76, file S128 92"),
    "output_reservoir": (256, "name S32 0, res_name S32 32, node S8 64, variable S16 72, interval S16 88, "
                              "period_op S16 104, file S128 120"),
    "output_gate": (280, "name S32 0, gate_name S32 32, device S32 64, variable S16 96, interval S16 112, "
                         "period_op S16 128, file S128 144"),
}
_LAYERS = (68, "number i4 0, name S64 4")
_GEOMETRY = {
    "hydro_comp_point": (24, "comp_index i4 0, channel i4 4, distance f8 8"),
    "node_flow_connections": (68, "connection_index i4 0, int_node_no i4 4, ext_node_no i4 8, node_flow_index i4 12, "
                                  "flow_index i4 16, flow_name S32 20, flow_type S8 52"),
    "qext": (80, "name S32 0, attach_obj_name S32 32, attached_obj_type i4 64, attached_obj_no i4 68"),
    "reservoir_flow_connections": (96, "connection_index i4 0, res_name S32 4, res_index i4 36, res_flow_index i4 40, "
                                       "flow_index i4 44, flow_name S32 48, flow_type S8 80"),
    "reservoir_node_connect": (68, "res_node_index i4 0, res_name S32 4, res_index i4 36, connect_index i4 40, "
                                   "node_no i4 44, ext_node_no i4 48, connection_type S8 52"),
    "stage_boundaries": (48, "name S32 0, int_node_no i4 32, ext_node_no i4 36"),
    "virtual_xsect": (64, "chan_no i4 0, num_virt_sec i4 4, vsecno i4 8, num_elev i4 12, min_elev f8 16, "
                          "elevation f8 24, area f8 32, wet_p f8 40, width f8 48"),
}


def _dtype(spec: tuple[int, str]) -> np.dtype:
    size, fields = spec
    parts = [f.split() for f in fields.split(",")]
    return np.dtype({"names": [p[0] for p in parts], "formats": [p[1] for p in parts],
                     "offsets": [int(p[2]) for p in parts], "itemsize": size})


def _fill(dt: np.dtype):
    """input_storage's fill for each field: -901 for numbers, empty text."""
    return tuple(b"" if dt.fields[n][0].kind == "S" else dt.fields[n][0].type(-901) for n in dt.names)


def copy_attrs(src, dst) -> None:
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


def julmin(t: int) -> int:
    """DSM2's julian minute (minutes since 31 Dec 1899 on its PST clock) of a UTC time, s."""
    return (int(t) - PST - EPOCH) // 60


def fortran(text: str, size: int) -> bytes:
    """A Fortran character variable's bytes: padded with spaces."""
    b = text.encode("ascii")[:size]
    return b + b" " * (size - len(b))


def _typed(table: str, rows: list[dict], dt: np.dtype) -> np.ndarray:
    """A text table's rows as input_storage holds them: each field read as
    its type (strtod, an integer, or text null-padded), -901 or empty where
    a row does not give it."""
    out = np.zeros(len(rows), dtype=dt)
    fill = _fill(dt)
    for i, r in enumerate(rows):
        rec = []
        for n, f in zip(dt.names, fill):
            v = r.get(n.upper())
            kind = dt.fields[n][0]
            if v is None or v == "":
                rec.append(f)
            elif kind.kind == "S":
                b = v.encode("ascii")
                if len(b) > kind.itemsize:
                    raise ValueError(f"{table} {n}: {v!r} is longer than DSM2's {kind.itemsize} characters")
                rec.append(b)
            elif kind.kind == "i":
                rec.append(int(v))
            else:
                rec.append(float(v))
        out[i] = tuple(rec)
    return out


def order_nodes(ends: list[tuple[int, int]]) -> list[int]:
    """HYDRO's node numbering (order_nodes): the map numbers of the nodes
    joined by two or more channel ends, rising, then the rest, rising. A
    node's internal number is its place here, from 1."""
    count: dict[int, int] = {}
    for up, down in ends:
        count[up] = count.get(up, 0) + 1
        count[down] = count.get(down, 0) + 1
    inner = sorted(n for n, k in count.items() if k >= 2)
    outer = sorted(n for n, k in count.items() if k == 1)
    return inner + outer


def comp_points(length: int, dx: float) -> list[float]:
    """A channel's computational points, ft from its upstream end (SUBDVD):
    its ends, and between them int(length / dx) equal reaches. `dx` is the
    channel's DX in single precision, as HYDRO holds it.

    The arithmetic is the runner's build's, to the last bit: Intel's
    compiler, at its default (fast) floating point, divides by multiplying
    with the reciprocal, and works the loop four points at a time; the
    points past the last whole four come out as (i * length) * (1 / n),
    the rest as i * (length * (1 / n)). Checked on all 550 inner points of the live run
    20261129T1222Z (29 Nov 2026)."""
    ln, d = float(length), float(np.float32(dx))
    if ln <= d:
        return [0.0, ln]
    n = int(ln / d)
    r = 1.0 / float(n)
    step = ln * r
    whole = 4 * ((n - 1) // 4)
    return [0.0] + [(float(i) * ln) * r if i > whole else float(i) * step for i in range(1, n)] + [ln]


@dataclass
class Layout:
    """A tidefile's layout: the `hydro` group's attributes that do not depend
    on the window, its input tables and its geometry. `start` and `interval`
    (julian minutes) place record 0; `source` is the HYDRO tidefile a layout
    was read from, if it was."""

    attrs: dict = field(default_factory=dict)
    input: dict = field(default_factory=dict)  # table -> structured array
    geometry: dict = field(default_factory=dict)  # dataset -> array
    start: int = 0
    interval: int = 5
    source: Path | None = None

    # What `tidefile.from_solver` reads.
    @property
    def channel_numbers(self) -> list[int]:
        return [int(c) for c in self.geometry["channel_number"]]

    @property
    def comp_points(self) -> np.ndarray:
        return self.geometry["hydro_comp_point"]

    @property
    def connections(self) -> int:
        return len(self.geometry.get("reservoir_node_connect", ()))

    @property
    def bottom(self) -> np.ndarray:
        """Each channel's bed at its ends, (channels, 2) ft."""
        return np.asarray(self.geometry["channel_bottom"], dtype=float).T

    @property
    def transfers(self) -> int:
        return int(self.attrs.get("Number of flow transfers", 0))

    @classmethod
    def read(cls, path: Path) -> Layout:
        """The layout of a tidefile HYDRO wrote, to be copied unchanged."""
        import h5py

        with h5py.File(path, "r") as f:
            h = f["hydro"]
            g = h["geometry"]
            geometry = {k: g[k][:] for k in ("channel_number", "channel_bottom", "hydro_comp_point")}
            if "reservoir_node_connect" in g:
                geometry["reservoir_node_connect"] = g["reservoir_node_connect"][:]
            attrs = {"Number of flow transfers": int(h.attrs["Number of flow transfers"][0])}
            return cls(attrs, {}, geometry, int(h.attrs["Start time"][0]), int(h.attrs["Time interval"][0]), Path(path))

    @classmethod
    def from_inputs(cls, inputs, start: int, virt: list | None = None) -> Layout:
        """The layout HYDRO would write for a study (`driver.read`) whose
        record 0 falls at `start` (UTC, s). `virt`: the channels' virtual
        sections (`driver.grid`), if already built."""
        from . import driver
        from .fields import interval_s

        if inputs.rows("TRANSFER") or inputs.rows("XSECT"):
            raise ValueError("the study has transfers or CSDP cross-sections, which the layout does not write")
        tables = {name: _typed(name, inputs.rows(name.upper()), _dtype(spec)) for name, spec in _INPUT.items()}
        lay = np.zeros(len(inputs.layer_names), dtype=_dtype(_LAYERS))
        for i, name in enumerate(inputs.layer_names):
            lay[i] = (i, name.encode("ascii", "replace")[:64])
        tables["layers"] = lay

        chans = inputs.rows("CHANNEL")
        ends = [(int(r["UPNODE"]), int(r["DOWNNODE"])) for r in chans]
        nodes = order_nodes(ends)
        internal = {n: i + 1 for i, n in enumerate(nodes)}
        if virt is None:
            virt = driver.grid(inputs)[2]

        # External flows, in HYDRO's order, and where each enters.
        res_names = [r["NAME"].lower() for r in inputs.rows("RESERVOIR")]
        res_index = {n: i + 1 for i, n in enumerate(res_names)}
        qext = []
        for key in ("BOUNDARY_FLOW", "SOURCE_FLOW", "SOURCE_FLOW_RESERVOIR"):
            for r in inputs.rows(key):
                if key == "SOURCE_FLOW_RESERVOIR":
                    res = r["RES_NAME"].lower()
                    qext.append((r["NAME"].lower(), res, OBJ_RESERVOIR, res_index[res]))
                else:
                    node = int(r["NODE"])
                    qext.append((r["NAME"].lower(), f"{node:12d}", OBJ_NODE, internal[node]))
        geo: dict = {}
        geo["channel_number"] = np.array([int(r["CHAN_NO"]) for r in chans], dtype=np.int32)
        geo["channel_location"] = np.array([fortran("upstream", 12), fortran("downstream", 12)], dtype="S12")
        if res_names:
            geo["reservoir_names"] = np.array([fortran(n, NAME) for n in res_names], dtype=f"S{NAME}")
        if qext:
            geo["external_flow_names"] = np.array([fortran(q[0], NAME) for q in qext], dtype=f"S{NAME}")
        geo["channel_bottom"] = np.array([[v.min_elev[0] for v in virt], [v.min_elev[-1] for v in virt]],
                                         dtype=np.float32)
        geo["channel_dx"] = np.array([float(r.get("DX") or 0.0) for r in chans], dtype=np.float32)

        # Each reservoir's flows, then each node's.
        rows = []
        for i, name in enumerate(res_names):
            k = 0
            for j, q in enumerate(qext):
                if q[2] == OBJ_RESERVOIR and q[3] == i + 1:
                    k += 1
                    rows.append((len(rows) + 1, fortran(name, NAME), i + 1, k, j + 1, fortran(q[0], NAME), fortran("qext", 8)))
        geo["reservoir_flow_connections"] = np.array(rows, dtype=_dtype(_GEOMETRY["reservoir_flow_connections"]))
        rows = []
        for i, n in enumerate(nodes):
            k = 0
            for j, q in enumerate(qext):
                if q[2] == OBJ_NODE and q[3] == i + 1:
                    k += 1
                    rows.append((len(rows) + 1, i + 1, n, k, j + 1, fortran(q[0], NAME), fortran("qext", 8)))
        geo["node_flow_connections"] = np.array(rows, dtype=_dtype(_GEOMETRY["node_flow_connections"]))
        geo["qext"] = np.array([(fortran(q[0], NAME), fortran(q[1], NAME), q[2], q[3]) for q in qext],
                               dtype=_dtype(_GEOMETRY["qext"]))
        geo["stage_boundaries"] = np.array(
            [(fortran(r["NAME"].lower(), NAME), internal[int(r["NODE"])], int(r["NODE"])) for r in inputs.rows("BOUNDARY_STAGE")],
            dtype=_dtype(_GEOMETRY["stage_boundaries"]))

        # Each reservoir's nodes: its connections, then the gates from it.
        rows = []
        for i, name in enumerate(res_names):
            joined = [(int(r["NODE"]), "node") for r in inputs.rows("RESERVOIR_CONNECTION") if r["RES_NAME"].lower() == name]
            joined += [(int(g["TO_NODE"]), "gate") for g in inputs.rows("GATE")
                       if g["FROM_OBJ"].lower() == "reservoir" and g["FROM_IDENTIFIER"].lower() == name]
            for k, (n, kind) in enumerate(joined):
                rows.append((len(rows) + 1, fortran(name, NAME), i + 1, k + 1, internal[n], n, fortran(kind, 8)))
        geo["reservoir_node_connect"] = np.array(rows, dtype=_dtype(_GEOMETRY["reservoir_node_connect"]))

        # Computational points and virtual cross-sections, by channel.
        cp, vx = [], []
        for c, (r, v) in enumerate(zip(chans, virt)):
            pts = comp_points(int(r["LENGTH"]), float(r.get("DX") or 0.0))
            if 2 * (len(pts) - 1) + 1 != len(v.min_elev):
                raise ValueError(f"channel {r['CHAN_NO']}: {len(pts)} computational points against "
                                 f"{len(v.min_elev)} virtual sections")
            cp += [(len(cp) + k + 1, c + 1, x) for k, x in enumerate(pts)]
            m, n_el = len(v.min_elev), len(v.levels)
            for s in range(m):
                for e in range(n_el):
                    vx.append((c + 1, m, s + 1, n_el, v.min_elev[s], v.levels[e], v.area[s][e], v.wet_p[s][e], v.width[s][e]))
        geo["hydro_comp_point"] = np.array(cp, dtype=_dtype(_GEOMETRY["hydro_comp_point"]))
        geo["virtual_xsect"] = np.array(vx, dtype=_dtype(_GEOMETRY["virtual_xsect"]))

        attrs = {
            "Hydro Version": DSM2_VERSION, "Git Version": GIT_BUILD, "Git GUID": GIT_GUID,
            "Maximum number of reservoirs": MAX_RESERVOIRS, "Maximum number of channels": MAX_CHANNELS,
            "Number of reservoirs": len(res_names), "Number of channels": len(chans),
            "Number of stage boundaries": len(inputs.rows("BOUNDARY_STAGE")),
            "Number of flow boundaries": len(inputs.rows("BOUNDARY_FLOW")),
            "Number of gates": len(inputs.rows("GATE")),
            "Number of quadrature points": QUADRATURE_POINTS,
            "Hydro theta": float(inputs.scalar("theta", "0.6")),
            "Number of reservoir flow connects": len(geo["reservoir_flow_connections"]),
            "Number of node flow connects": len(geo["node_flow_connections"]),
            "Number of reservoir node connects": len(geo["reservoir_node_connect"]),
            "Number of comp pts": len(cp), "Number of virt xsects": len(vx),
            "Number of flow transfers": 0, "Max Number of flow transfers": MAX_TRANSFERS,
            "Number of QExt": len(qext), "Max Number of QExt": MAX_QEXT,
        }
        interval = interval_s(inputs.scalar("hydro_time_step")) // 60
        return cls(attrs, tables, geo, julmin(start), interval)

    def write(self, top, start: int, records: int) -> None:
        """The layout into an open tidefile's `hydro` group, its record 0 at
        julian minute `start`, `records` long."""
        label, _ = julmin_label(start)
        if self.source is not None:
            import h5py

            with h5py.File(self.source, "r") as src:
                h = src["hydro"]
                copy_attrs(h, top)
                for group in ("input", "geometry"):
                    src.copy(h[group], top, name=group)
                top.attrs.modify("Start time", np.array([start], dtype=h.attrs["Start time"].dtype))
                top.attrs.modify("Start time string", np.bytes_(label))
                top.attrs.modify("Number of intervals", np.array([records], dtype=h.attrs["Number of intervals"].dtype))
            return
        a = top.attrs
        a["Creation date"] = np.bytes_(time.ctime())
        for name, v in self.attrs.items():
            if isinstance(v, str):
                a[name] = np.bytes_(v)
            elif isinstance(v, float):
                a.create(name, np.array([v], dtype=np.float64))
            else:
                a.create(name, np.array([v], dtype=np.int32))
        a["Start time string"] = np.bytes_(label)
        a.create("Start time", np.array([start], dtype=np.int32))
        a.create("Time interval", np.array([self.interval], dtype=np.int32))
        a.create("Number of intervals", np.array([records], dtype=np.int32))
        import h5py

        inp = top.create_group("input")
        for name, arr in self.input.items():
            _table(inp, name, arr, compress=name != "layers", fill=name != "layers")
        geo = top.create_group("geometry")
        for name, arr in self.geometry.items():
            if arr.dtype.names:
                if len(arr):  # HYDRO writes these tables only when they have rows
                    _table(geo, name, arr)
            elif arr.dtype.kind == "S":  # Fortran's text: blank-padded (Write1DStringArray)
                _raw(geo, name, arr, _string(arr.dtype.itemsize, h5py.h5t.STR_SPACEPAD), None)
            else:
                geo.create_dataset(name, data=arr)


def _string(size: int, pad: int):
    import h5py

    t = h5py.h5t.C_S1.copy()
    t.set_size(size)
    t.set_strpad(pad)
    return t


def _file_type(dt: np.ndarray):
    """A table's record as input_storage gives it to HDF5: its C structure,
    text null-terminated."""
    import h5py

    t = h5py.h5t.create(h5py.h5t.COMPOUND, dt.itemsize)
    for n in dt.names:
        sub, off = dt.fields[n][:2]
        if sub.kind == "S":
            m = _string(sub.itemsize, h5py.h5t.STR_NULLTERM)
        elif sub.kind == "i":
            m = h5py.h5t.NATIVE_INT32
        else:
            m = h5py.h5t.NATIVE_DOUBLE
        t.insert(n.encode(), off, m)
    return t


def _raw(group, name: str, arr: np.ndarray, ftype, dcpl, maxshape=None):
    """A dataset of the given file type, its bytes written as they are."""
    import h5py

    space = h5py.h5s.create_simple(arr.shape, maxshape or arr.shape)
    ds = h5py.h5d.create(group.id, name.encode(), ftype, space, dcpl=dcpl)
    if arr.size:
        ds.write(h5py.h5s.ALL, h5py.h5s.ALL, np.ascontiguousarray(arr), mtype=ftype)
    return group[name]


def _table(group, name: str, arr: np.ndarray, compress: bool = True, fill: bool = True) -> None:
    """A table as HDF5's table API makes it (H5TBmake_table): 10-row chunks,
    level 6 compression, input_storage's fill, and the table's attributes."""
    import h5py

    dt = arr.dtype
    ftype = _file_type(dt)
    dcpl = h5py.h5p.create(h5py.h5p.DATASET_CREATE)
    dcpl.set_chunk((10,))
    if compress:
        dcpl.set_deflate(6)
    if fill:
        dcpl.set_fill_value(np.array(_fill(dt), dtype=dt))
    ds = _raw(group, name, arr, ftype, dcpl, (h5py.h5s.UNLIMITED,))
    ds.attrs["CLASS"] = np.bytes_(b"TABLE")
    ds.attrs["VERSION"] = np.bytes_(b"3.0")
    ds.attrs["TITLE"] = np.bytes_(name)
    for i, (n, f) in enumerate(zip(dt.names, _fill(dt))):
        ds.attrs[f"FIELD_{i}_NAME"] = np.bytes_(n)
        if fill:
            if isinstance(f, bytes):
                ds.attrs.create(f"FIELD_{i}_FILL", np.bytes_(b""), dtype="S1")
            else:
                ds.attrs[f"FIELD_{i}_FILL"] = f
