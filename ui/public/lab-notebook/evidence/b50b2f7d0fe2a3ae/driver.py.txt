"""The DSM2 driver (#126): DWR's own DSM2 inputs as our solver's network.

A driver translates one source's model inputs into the block contract's
language (docs/contract.md): SI units, levels on a stated datum, times in
seconds since 1970 UTC. This one reads a DSM2 study as HYDRO itself reads
it, from its main file (hydro.inp), with no HYDRO run and no tidefile, and
gives the network, forcing and start of `fdmr_plugins.tidal_network`, with
DWR's gates and operating rules set up to be operated on our own water
(`operate`). Nothing past this edge sees DSM2's formats.

**DSM2's input system** (DSM2 8.5.1, `input_storage`, ref:dsm2), followed
here:

- **Files and layers.** The main file includes others, block by block (GRID,
  INITIAL_CONDITION, HYDRO_TIME_SERIES, OPERATION); config files give the
  ${NAME} settings (ENVVAR). Each file is a layer, numbered as first met; the
  main file is the top layer, and of the rest a later one outranks an
  earlier. Of the rows naming the same thing (a table's identifier, such as
  a channel's number or a flow's name), the top layer's is kept; a row
  written `^name ...` removes the thing.
- **Child tables** (a channel's cross-section layers, a reservoir's area
  table and connections, a gate's devices) are kept from the layer of the
  parent row kept, and dropped with it.
- **Order.** Every table is sorted by its identifier, which is the order
  HYDRO numbers channels, reservoirs and gates in.

**What is read, and how it is translated:**

- **Channels** (CHANNEL, XSECT_LAYER): lengths, Manning's n, ends, and the
  virtual cross-sections HYDRO computes on (`sections`, from DWR's layers).
- **Pools** (RESERVOIR, RESERVOIR_VOL, RESERVOIR_CONNECTION): each basin's
  area against level, and its openings with DWR's coefficients (COEF_IN into
  the pool, COEF_OUT out of it, sqrt(ft) ft2 here, m2 after).
- **Gates** (GATE, GATE_WEIR_DEVICE, GATE_PIPE_DEVICE): on a channel's end, a
  link from that end, on a node of its own, to the junction; into a
  reservoir, one of its openings; each operated by its devices (`operate`).
- **Rules** (OPERATING_RULE, OPRULE_EXPRESSION, OPRULE_TIME_SERIES): as
  `oprule` reads them, run on our water from the run's start.
- **Forcing** (BOUNDARY_STAGE, BOUNDARY_FLOW, SOURCE_FLOW,
  SOURCE_FLOW_RESERVOIR): each series read from its DSS file and taken at
  each step's time as HYDRO takes it (`operate.series_on_steps`), signed,
  summed at its node or pool, as HYDRO applies it: a flow at a node and a
  level at the step's end (hydrolib/netbnd.f90, ApplyBoundaryValues), a
  flow into a pool weighted in time (theta at the step's end, the rest at
  its start; hydrolib/reservoirs.f90).
  Each flow is kept at every step's time (`run.qext`) for the tidefile,
  which weights it in time as HYDRO's record does (#138).
- **The start** (CHANNEL_IC, RESERVOIR_IC): DWR's levels and flows, linear
  along each channel between the distances given, as HYDRO starts.

**Units, datum and time.** DSM2 works in feet and cubic feet per second; a
series' DSS units are checked (CFS, FEET) and converted here. DWR's
historical grid and its stage boundary are on NAVD88 (ref:dwr2026dsm2input),
the datum stated with the network (`DATUM`). DSS times are Pacific Standard
Time all year, converted to UTC by `dss`.

Not read, and refused if a study uses them: TRANSFER and INPUT_TRANSFER_FLOW
(flows between objects), INPUT_GATE (gate settings from a series outside the
rules), XSECT (cross-sections from CSDP files). DWR's Delta studies use none.
"""

from __future__ import annotations

import shlex
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from fdmr_plugins.tidal_network import Network, Run, hydro_grid

from . import inp, operate, sections
from .fields import interval_s
from .network import ACRE, CFS, FT, MIN_BASIN_AREA

DATUM = "NAVD88"  # DWR's historical DSM2 grid (ref:dwr2026dsm2input)

# DSM2's tables: identifier columns (typed: int, float or text), and the
# parent table a child's rows belong to (input_storage/generate.py).
INT, FLOAT, TEXT = int, float, str
TABLES: dict[str, tuple[list[tuple[str, type]], str | None]] = {
    "ENVVAR": ([("NAME", TEXT)], None),
    "SCALAR": ([("NAME", TEXT)], None),
    "IO_FILE": ([("MODEL", TEXT), ("TYPE", TEXT), ("IO", TEXT)], None),
    "CHANNEL": ([("CHAN_NO", INT)], None),
    "XSECT": ([("CHAN_NO", INT), ("DIST", FLOAT)], "CHANNEL"),
    "XSECT_LAYER": ([("CHAN_NO", INT), ("DIST", FLOAT), ("ELEV", FLOAT)], "CHANNEL"),
    "RESERVOIR": ([("NAME", TEXT)], None),
    "RESERVOIR_VOL": ([("RES_NAME", TEXT), ("ELEV", FLOAT)], "RESERVOIR"),
    "RESERVOIR_CONNECTION": ([("RES_NAME", TEXT), ("NODE", INT)], "RESERVOIR"),
    "GATE": ([("NAME", TEXT)], None),
    "GATE_PIPE_DEVICE": ([("GATE_NAME", TEXT), ("DEVICE", TEXT)], "GATE"),
    "GATE_WEIR_DEVICE": ([("GATE_NAME", TEXT), ("DEVICE", TEXT)], "GATE"),
    "TRANSFER": ([("NAME", TEXT)], None),
    "CHANNEL_IC": ([("CHAN_NO", INT), ("DISTANCE", TEXT)], None),
    "RESERVOIR_IC": ([("RES_NAME", TEXT)], None),
    "OPERATING_RULE": ([("NAME", TEXT)], None),
    "OPRULE_EXPRESSION": ([("NAME", TEXT)], None),
    "OPRULE_TIME_SERIES": ([("NAME", TEXT)], None),
    "BOUNDARY_STAGE": ([("NAME", TEXT)], None),
    "BOUNDARY_FLOW": ([("NAME", TEXT)], None),
    "SOURCE_FLOW": ([("NAME", TEXT)], None),
    "SOURCE_FLOW_RESERVOIR": ([("NAME", TEXT)], None),
    "INPUT_GATE": ([("GATE_NAME", TEXT), ("DEVICE", TEXT), ("VARIABLE", TEXT)], None),
    "INPUT_TRANSFER_FLOW": ([("TRANSFER_NAME", TEXT)], None),
    # QUAL's (qual_driver): what the inflows carry, and where it is written out.
    "NODE_CONCENTRATION": ([("NAME", TEXT), ("VARIABLE", TEXT)], None),
    "RESERVOIR_CONCENTRATION": ([("NAME", TEXT), ("VARIABLE", TEXT)], None),
    "OUTPUT_CHANNEL": ([("NAME", TEXT), ("VARIABLE", TEXT)], None),
    "OUTPUT_RESERVOIR": ([("NAME", TEXT), ("VARIABLE", TEXT)], None),
    "OUTPUT_GATE": ([("NAME", TEXT), ("VARIABLE", TEXT)], None),
}
# The main file's blocks that include files, in the order HYDRO (and QUAL) read them.
INCLUDES = ("CONFIGURATION", "GRID", "INITIAL_CONDITION", "HYDRO_TIME_SERIES", "OPERATION", "PARAMETER",
            "QUAL_TIME_SERIES", "OUTPUT_TIME_SERIES")
NOT_READ = ("XSECT", "TRANSFER", "INPUT_TRANSFER_FLOW", "INPUT_GATE")
UNITS = {"CFS": CFS, "FEET": FT, "FT": FT}
UNSTATED = ("", "UND", "UNDEF", "UNK", "UNIT-X")  # DSS's marks for units not given


@dataclass
class Inputs:
    """A DSM2 study's tables as HYDRO would hold them after reading."""

    folder: Path  # the study's folder: relative paths are read from it
    env: dict[str, str]
    tables: dict[str, list[dict]]  # keyword -> rows (column -> text), kept and sorted
    files: list[Path]  # every file read, in layer order (the main file first)
    # Each layer's name as DSM2 keeps it (input_storage's LayerManager): the
    # path as written, its settings filled in, trimmed and in lower case; the
    # main file by its own name, as HYDRO is started on it in its folder.
    layer_names: list[str] = field(default_factory=list)

    def rows(self, key: str) -> list[dict]:
        return self.tables.get(key, [])

    def scalar(self, name: str, default: str | None = None) -> str:
        for r in self.rows("SCALAR"):
            if r["NAME"].lower() == name.lower():
                return r["VALUE"]
        if default is None:
            raise KeyError(f"SCALAR {name} is not set")
        return default

    def path(self, file: str) -> str:
        """A FILE column's file, from the study's folder."""
        if file.lower() == "constant":
            return file
        p = Path(file)
        return str(p if p.is_absolute() else (self.folder / p).resolve())


def _rows(text: str, env: dict[str, str]) -> list[tuple[str, list[str], list[tuple[bool, list[str]]]]]:
    """(keyword, header, [(used, fields)]) of each table in a file that the
    driver reads, each row's settings filled in before it is split, as DSM2
    does. A row starting with ^ removes what it names."""
    out = []
    lines = [inp.strip_comment(x) for x in text.splitlines()]
    lines = [x for x in lines if x.strip()]
    i = 0
    while i < len(lines):
        key = lines[i].strip().upper()
        i += 1
        body = []
        while i < len(lines) and lines[i].strip().upper() != "END":
            body.append(lines[i])
            i += 1
        i += 1
        if key not in TABLES or not body:
            continue
        rows = []
        for line in body[1:]:
            s = inp.expand(line.strip(), env)
            used = not s.startswith("^")
            s = s.lstrip("^").strip()
            try:
                fields = shlex.split(s)
            except ValueError:
                fields = s.split()
            rows.append((used, fields))
        out.append((key, body[0].split(), rows))
    return out


def read(main: Path) -> Inputs:
    """A study's inputs from its main file (hydro.inp), as HYDRO reads them."""
    main = Path(main).resolve()
    text = main.read_text(encoding="utf-8", errors="replace")
    layers: list[Path] = [main]
    names: list[str] = [main.name.strip().lower()]

    def layer(p: Path, written: str) -> int:
        if p not in layers:
            layers.append(p)
            names.append(written.strip().lower())
        return layers.index(p)

    # Settings first: the config files' ENVVARs, then the main file's, which outranks them.
    env: dict[str, str] = {}
    blocks = inp.blocks(text)
    configs = []
    for key, _, rows in blocks:
        if key == "CONFIGURATION":
            for r in rows:
                written = inp.expand(r[0], env)
                p = Path(written)
                configs.append((p if p.is_absolute() else (main.parent / p).resolve(), written))
    for p, written in configs:
        layer(p, written)
        env.update(inp.envvars(p.read_text(encoding="utf-8", errors="replace")))
    env.update(inp.envvars(text))
    env = {k: inp.expand(v, env) for k, v in env.items()}

    files: list[tuple[Path, int]] = [(main, 0)] + [(p, layer(p, w)) for p, w in configs]
    for key, _, rows in blocks:
        if key in INCLUDES[1:]:
            for r in rows:
                written = inp.expand(r[0], env)
                p = Path(written)
                p = p if p.is_absolute() else (main.parent / p).resolve()
                files.append((p, layer(p, written)))

    raw: dict[str, list[tuple[tuple, int, bool, dict]]] = {}
    for p, lay in files:
        for key, header, rows in _rows(p.read_text(encoding="utf-8", errors="replace"), env):
            cols = [h.upper() for h in header]
            ids = TABLES[key][0]
            for used, fields in rows:
                if len(fields) < len(cols):
                    fields = fields + [""] * (len(cols) - len(fields))
                row = dict(zip(cols, fields[: len(cols)]))
                ident = tuple(kind(row[c]) for c, kind in ids)
                raw.setdefault(key, []).append((ident, lay, used, row))

    def rank(lay: int) -> int:  # the main file (0) first, then later layers before earlier
        return -(10**9) if lay == 0 else -lay

    tables: dict[str, list[dict]] = {}
    kept_layer: dict[str, dict] = {}
    for key in [k for k, (_, parent) in TABLES.items() if parent is None]:
        items = sorted(raw.get(key, []), key=lambda x: (x[0], rank(x[1])))
        seen: dict = {}
        for ident, lay, used, row in items:
            if ident in seen:
                if seen[ident] == lay:
                    raise ValueError(f"{key} {ident} is given twice in one file")
                continue
            seen[ident] = lay
            if used:
                tables.setdefault(key, []).append(row)
                kept_layer.setdefault(key, {})[ident[0]] = lay
    for key, (ids, parent) in TABLES.items():
        if parent is None:
            continue
        have = kept_layer.get(parent, {})
        items = sorted(raw.get(key, []), key=lambda x: x[0])
        tables[key] = [row for ident, lay, used, row in items if have.get(ident[0]) == lay]
    for key in NOT_READ:
        if tables.get(key):
            raise ValueError(f"the study uses {key}, which the DSM2 driver does not read")
    return Inputs(main.parent, env, tables, layers, names)


@dataclass
class Driven:
    """A study driven onto our solver: the network and run with gates as
    links and every flow in the forcing (as `network.read` gives a replayed
    HYDRO run), the operated network and run (`operate.setup`), the gates and
    rules, and the binding's gate specs."""

    net: Network
    run: Run
    net_op: Network
    run_op: Run
    op: operate.Operated
    specs: dict
    notes: list[str] = field(default_factory=list)  # what was assumed, for the assumptions page
    flow_names: list[str] = field(default_factory=list)  # every external flow, in `run.qext`'s order (HYDRO's)


def _f(x: str) -> float:
    return float(x)


def grid(inputs: Inputs) -> tuple[list, list, list, dict]:
    """Channels (chan_no, length ft, manning, upnode, downnode, dx ft) in
    HYDRO's order, and each one's sections for the solver, (levels m, widths
    m, wetted perimeters m) at each virtual section; and HYDRO's virtual
    sections themselves (ft), by channel number."""
    chans = [(int(r["CHAN_NO"]), int(r["LENGTH"]), _f(r["MANNING"]), int(r["UPNODE"]), int(r["DOWNNODE"]),
              _f(r.get("DX") or "0")) for r in inputs.rows("CHANNEL")]
    if any(c[5] <= 0 for c in chans):
        raise ValueError("a channel has no DX: HYDRO's virtual sections need each channel's")
    layers = [(r["CHAN_NO"], r["DIST"], r["ELEV"], r["AREA"], r["WIDTH"], r["WET_PERIM"]) for r in inputs.rows("XSECT_LAYER")]
    secs = sections.read_sections([(c[0], c[1]) for c in chans], layers)
    asg = sections.assign([(c[0], c[1]) for c in chans], [(c[3], c[4]) for c in chans], secs)
    virt = sections.virtual([(c[0], c[1], c[5]) for c in chans], asg, secs, _f(inputs.scalar("levee_slope", "0.33")))
    out = []
    for v in virt:
        secs_m = []
        for w_row, p_row in zip(v.width, v.wet_p):
            z, w, p = [], [], []
            for e, wi, pe in zip(v.levels, w_row, p_row):
                if z and e * FT <= z[-1] + 1e-6:
                    continue
                z.append(e * FT)
                w.append(max(wi, 0.0) * FT)
                p.append(max(pe, 0.0) * FT)
            secs_m.append((z, w, p))
        out.append(secs_m)
    return chans, out, virt, {c[0]: k for k, c in enumerate(chans)}


def gate_tables(inputs: Inputs) -> operate.Tables:
    """DWR's gates, rules and rule series, as `operate` takes them."""
    gates = [operate.GateRow(r["NAME"], r["FROM_OBJ"].lower() == "reservoir", r["FROM_IDENTIFIER"], int(r["TO_NODE"]))
             for r in inputs.rows("GATE")]
    by = {g.name.lower(): g for g in gates}
    # HYDRO numbers a gate's devices weirs first, then pipes, each in table order.
    for r in inputs.rows("GATE_WEIR_DEVICE"):
        by[r["GATE_NAME"].lower()].devices.append(operate.DeviceRow(
            r["DEVICE"].lower(), False, _f(r["NDUPLICATE"]), _f(r["WIDTH"]), _f(r["ELEV"]), _f(r["HEIGHT"]),
            _f(r["CF_TO_NODE"]), _f(r["CF_FROM_NODE"]), operate.DEFAULT_OP[r["DEFAULT_OP"].lower()]))
    for r in inputs.rows("GATE_PIPE_DEVICE"):
        by[r["GATE_NAME"].lower()].devices.append(operate.DeviceRow(
            r["DEVICE"].lower(), True, _f(r["NDUPLICATE"]), _f(r["RADIUS"]), _f(r["ELEV"]), 0.0,
            _f(r["CF_TO_NODE"]), _f(r["CF_FROM_NODE"]), operate.DEFAULT_OP[r["DEFAULT_OP"].lower()]))
    rules = [(r["NAME"], r["ACTION"], r["TRIGGER"]) for r in inputs.rows("OPERATING_RULE")]
    expressions = [(r["NAME"], r["DEFINITION"]) for r in inputs.rows("OPRULE_EXPRESSION")]
    series = [(r["NAME"].lower(), r["FILLIN"].lower(), inputs.path(r["FILE"]), r["PATH"])
              for r in inputs.rows("OPRULE_TIME_SERIES")]
    return operate.Tables(gates, rules, expressions, series)


def _series(inputs: Inputs, r: dict, times: np.ndarray, tool, kind: float, unstated: list) -> np.ndarray:
    """A boundary or source series at each time, signed, in SI (`kind`: CFS or
    FT per unit). A series whose DSS units are not stated (DSS's "UND") is
    taken in DSM2's own, and its name added to `unstated`."""
    units: list = []
    v = operate.series_on_steps((r["NAME"].lower(), r["FILLIN"].lower(), inputs.path(r["FILE"]), r["PATH"]), times, tool,
                                units)
    u = units[0].upper() if units else ""
    if u in UNSTATED:
        if r["FILE"].lower() != "constant":
            unstated.append(r["NAME"])
    elif UNITS.get(u) != kind:
        raise ValueError(f"{r['NAME']}: {r['PATH']} is in {u}, not {'CFS' if kind == CFS else 'FEET'}")
    sign = int(float(r.get("SIGN") or "1"))
    if sign not in (-1, 0, 1):
        raise ValueError(f"{r['NAME']}: sign {sign}")
    return np.asarray(v, dtype=float) * (-1.0 if sign == -1 else 1.0) * kind


def _ic_distance(text: str, length: float) -> float:
    return length if text.strip().lower() == "length" else float(text)


def drive(inputs: Inputs, start: int, steps: int, tool) -> Driven:
    """The study on our solver from `start` (UTC) for `steps` of HYDRO's
    time step, from DWR's starting state: the network, forcing, start, and
    DWR's gates and rules set up to run from the start on our own water.
    `tool`: dsstool's path, or a reader with `dss.Dss`'s `read` and
    `read_irregular`."""
    dt = interval_s(inputs.scalar("hydro_time_step"))
    theta = _f(inputs.scalar("theta", "0.6"))
    chans, secs_m, _, chan_index = grid(inputs)
    t = gate_tables(inputs)
    notes = [f"levels on {DATUM}, as DWR's grid gives them; times converted from DSS's Pacific Standard Time to UTC",
             f"{len(chans)} channels with HYDRO's virtual cross-sections built from DWR's XSECT_LAYER rows",
             f"HYDRO's time step ({dt} s) and time weighting (theta {theta:g})"]

    ends = {c[0]: [c[3], c[4]] for c in chans}
    gate_links = []
    for g in t.gates:
        if not g.reservoir:
            c, node = int(g.obj), g.node
            end = 1 if ends[c][1] == node else 0
            if ends[c][end] != node:
                raise ValueError(f"gate {g.name}: channel {c} does not end at node {node}")
            ends[c][end] = ("gate", g.name)
            gate_links.append((g.name, c, end, node))

    node_ids: list = []
    index: dict = {}

    def node(n) -> int:
        if n not in index:
            index[n] = len(node_ids)
            node_ids.append(n)
        return index[n]

    # HYDRO's computational points, and its reaches' middle sections (#143).
    channels, midpoints = [], []
    for (c, length, n, *_), secs in zip(chans, secs_m):
        pts, mid = hydro_grid(secs)
        channels.append((node(ends[c][0]), node(ends[c][1]), float(length) * FT, float(n), pts))
        midpoints.append(mid)

    # Pools: basins, then openings (DWR's connections, then gates into it), each in table order.
    res_names = [r["NAME"].lower() for r in inputs.rows("RESERVOIR")]
    pools, pool_of = [], {}
    for name in res_names:
        rows = [(_f(r["ELEV"]), _f(r["AREA"])) for r in inputs.rows("RESERVOIR_VOL") if r["RES_NAME"].lower() == name]
        z, a = [], []
        for e, ar in rows:
            if z and e * FT <= z[-1] + 1e-6:
                continue
            z.append(e * FT)
            a.append(max(ar * ACRE, MIN_BASIN_AREA))
        if not z:
            raise ValueError(f"reservoir {name} has no RESERVOIR_VOL rows: the driver takes area against level only")
        pool_of[name] = len(pools)
        pools.append([(z, a), [], -1])
    for r in inputs.rows("RESERVOIR_CONNECTION"):
        p = pool_of[r["RES_NAME"].lower()]
        pools[p][1].append((node(int(r["NODE"])), _f(r["COEF_IN"]) * FT * FT, _f(r["COEF_OUT"]) * FT * FT, -1, []))
    for g in t.gates:
        if g.reservoir:
            p = pool_of[g.obj.lower()]
            k = len([o for o in pools[p][1] if o[3] >= 0])
            pools[p][1].append((node(g.node), 0.0, 0.0, k, []))

    # Forcing at each step's time.
    times = start + dt * np.arange(steps + 1, dtype=np.int64)

    def weighted(q: np.ndarray) -> np.ndarray:  # a flow over each step, as HYDRO applies it to a reservoir
        return theta * q[1:] + (1.0 - theta) * q[:-1]

    params: list = []
    into_pool: dict = {}
    unstated: list = []
    each: dict = {}  # every external flow at each time, by name, m3/s
    for r in inputs.rows("SOURCE_FLOW_RESERVOIR"):
        q = _series(inputs, r, times, tool, CFS, unstated)
        each[r["NAME"].lower()] = q
        into_pool[r["RES_NAME"].lower()] = into_pool.get(r["RES_NAME"].lower(), 0.0) + q
    for name, q in into_pool.items():
        p = pool_of[name]
        k = len([o for o in pools[p][1] if o[3] >= 0])
        pools[p][2] = k
        params.append((p, k, weighted(q).tolist()))

    inflow_by_node: dict = {}
    inst, given_cfs, at = {}, {}, {}
    controlled = sorted({m.group(1).lower() for _, a, _ in t.rules for m in operate.EXT_FLOW.finditer(a)})
    flows = inputs.rows("BOUNDARY_FLOW") + inputs.rows("SOURCE_FLOW")
    for r in flows:
        q = _series(inputs, r, times, tool, CFS, unstated)
        each[r["NAME"].lower()] = q
        nd = int(r["NODE"])
        inflow_by_node[nd] = inflow_by_node.get(nd, 0.0) + q[1:]  # at each step's end, as HYDRO adds it
        name = r["NAME"].lower()
        if name in controlled:  # the rules work in DSM2's units
            inst[name], given_cfs[name], at[name] = q / CFS, q[1:] / CFS, nd
    missing = set(controlled) - set(inst)
    if missing:
        raise ValueError(f"rules set flows that are not node flows: {sorted(missing)}")
    notes.append(f"{len(flows)} flows at nodes and {len(into_pool)} into pools, read from DWR's DSS files as HYDRO "
                 "reads them, applied as HYDRO's scheme applies them: at a node at each step's end, into a pool "
                 "weighted in time over the step")
    inflow = [(node(n), s.tolist()) for n, s in inflow_by_node.items()]
    stage = []
    for r in inputs.rows("BOUNDARY_STAGE"):
        stage.append((node(int(r["NODE"])), _series(inputs, r, times, tool, FT, unstated)[1:].tolist()))
    if unstated:
        notes.append(f"DSS units not stated for {', '.join(sorted(unstated))}: taken in DSM2's own (feet, cubic feet per second)")

    links, gate_names = [], []
    for name, c, end, junction in gate_links:
        own, j = node(("gate", name)), node(junction)
        links.append((own, j) if end == 1 else (j, own))
        gate_names.append(name)

    # The start: DWR's levels and flows, linear along each channel.
    ic: dict = {}
    for r in inputs.rows("CHANNEL_IC"):
        c = int(r["CHAN_NO"])
        if c in chan_index:
            length = float(chans[chan_index[c]][1])
            ic.setdefault(c, []).append((_ic_distance(r["DISTANCE"], length), _f(r["STAGE"]), _f(r["FLOW"])))
    nz = np.full(len(node_ids), np.nan)
    chan_init = []
    for (c, length, *_), (up, down, _, _, secs) in zip(chans, channels):
        pts = sorted(ic.get(c, []))
        if not pts:
            raise ValueError(f"channel {c} has no CHANNEL_IC")
        d, zs, qs = (np.array(x, dtype=float) for x in zip(*pts))
        x = np.linspace(0.0, float(length), len(secs))
        z = np.interp(x, d, zs) * FT
        q = np.interp(x, d, qs) * CFS
        nz[up], nz[down] = z[0], z[-1]
        chan_init.append((z.tolist(), q.tolist()))
    for i in np.where(np.isnan(nz))[0]:
        nz[i] = np.nanmean(nz)  # a node joined only to pools: start level from its neighbours
    res_ic = {r["RES_NAME"].lower(): _f(r["STAGE"]) * FT for r in inputs.rows("RESERVOIR_IC")}
    el_init = [[res_ic[name]] + [0.0] * len(pools[p][1]) for name, p in pool_of.items()]
    el_init += [[0.0] for _ in gate_links]
    notes.append("the start from DWR's CHANNEL_IC and RESERVOIR_IC, linear along each channel; gates start passing nothing")

    # HYDRO numbers the flows boundary flows first, then sources at nodes, then into reservoirs,
    # and the reservoirs' openings in the order above: a tidefile written from this run keeps them.
    # Each flow at each step's time, the start first (as network.read keeps them, #138).
    names = [r["NAME"].lower() for key in ("BOUNDARY_FLOW", "SOURCE_FLOW", "SOURCE_FLOW_RESERVOIR") for r in inputs.rows(key)]
    qext = np.stack([each[n] for n in names], axis=1) if names else None
    columns, k = [], 0
    for p in pools:
        columns.append(list(range(k, k + len(p[1]))))
        k += len(p[1])
    net = Network(len(node_ids), channels, [tuple(p) for p in pools], links, node_ids, [c[0] for c in chans], res_names,
                  gate_names, pool_columns=columns, midpoints=midpoints)
    run = Run(int(start), float(dt), steps, theta, stage, inflow, params, (nz.tolist(), chan_init, el_init),
              qext=qext, qext_names=names, pool_qext_theta=theta)
    ops = operate.Inputs(int(start), dt, steps + 1, {n: inst[n] for n in controlled},
                         {n: given_cfs[n] for n in controlled}, at, {}, chan_index, [float(c[1]) for c in chans],
                         {n: names.index(n) for n in controlled})
    net_op, run_op, op, specs = operate.setup(t, net, run, ops, tool)
    return Driven(net, run, net_op, run_op, op, specs, notes, names)


def run(d: Driven, watch=None, points: bool = False, flooded_scheme: str = "semi-implicit"):
    """Run our solver over a driven study, DWR's gates operated by DWR's
    rules on our own water from the start (`operate.simulate`).
    `flooded_scheme`: how its flooded areas step their free surface (#174)."""
    d.op.sv = operate.solver(d.net_op, d.run_op, d.specs, flooded_scheme=flooded_scheme)
    d.op.rules = operate.make_rules(d.op, operate.OurWater(d.op, d.op.sv))
    return operate.simulate(d.op, d.run_op, d.specs, 0, watch=watch, points=points)
