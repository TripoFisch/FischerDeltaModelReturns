"""Our own solver operating DWR's gates itself, by DWR's own operating rules
(#120), in place of replaying the flows HYDRO computed through them.

From a finished HYDRO run's tidefile, which echoes every input table HYDRO
read, and the DSS files its rules name:

- **Gates.** Each of DWR's gates (GATE) becomes a structure of its devices
  (GATE_WEIR_DEVICE, GATE_PIPE_DEVICE: widths, crests, heights, duplicates,
  coefficients each way, default operation), passing flow by DSM2's device
  laws (`fdmr_math::saint_venant::Gate`). A gate on a channel's end joins
  that end's own node to the junction; a gate into a reservoir is that
  pool's opening.
- **Rules.** DWR's OPERATING_RULE and OPRULE_EXPRESSION tables are read by
  `oprule` and act on the gates' settings and on the flows they name, on our
  solver's own water, between its steps.
- **Their series.** OPRULE_TIME_SERIES, read from DWR's DSS files as HYDRO
  reads them (`common/readtvd.f90`): a gate series, or any series not to be
  interpolated, holds its last value; a period average holds over its period.
- **The start.** The rules carry state (which have fired, what each setting
  follows), so they are first run from HYDRO's own start to the window's,
  on HYDRO's own water (its instantaneous record at every computational
  point): at the window's start they stand as HYDRO's did.

A flow a rule may set is taken out of the forcing replayed from HYDRO and
given by the rules instead; until a rule first sets it, it follows its own
input (HYDRO's instantaneous record of it). HYDRO adds a flow at a node at
the step's new time (hydrolib/netbnd.f90, ApplyBoundaryValues; ref:dsm2),
and the replayed forcing is that record; so a rule's flow is handed to our
solver at the step's end too, and recorded so for the tidefile (#138). The
rules speak DSM2's units (feet, cubic feet per second); this edge converts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import oprule
from .dss import PST, Dss, interval, is_irregular
from .fields import interval_s, tidefile_start
from .network import CFS, FT, Network, Run, _s

# DSM2's default operations: (fraction to the node, fraction from it) (common/gates.f90).
DEFAULT_OP = {"gate_open": (1.0, 1.0), "gate_close": (0.0, 0.0), "unidir_to_node": (1.0, 0.0),
              "unidir_from_node": (0.0, 1.0)}
EXT_FLOW = re.compile(r"ext_flow\s*\(\s*name\s*=\s*([A-Za-z][_@A-Za-z0-9]*)", re.IGNORECASE)
YEAR = 365 * 86_400
LOOKBACK = 50 * YEAR  # s: how far back an irregular series is read for its last value
READ_LIMIT = 200_000  # the most values dsstool's readir returns at once (runner/dsm2/dsstool.f90)


@dataclass
class DeviceRow:
    """One of a gate's devices, as DWR's tables give it (feet)."""

    name: str
    pipe: bool
    count: float
    width: float  # a pipe's radius
    elev: float
    height: float
    cf_to: float
    cf_from: float
    op: tuple[float, float]  # default fractions (to the node, from it)


@dataclass
class GateRow:
    name: str
    reservoir: bool
    obj: str  # the channel's number, or the reservoir's name
    node: int  # the external node it joins
    devices: list[DeviceRow] = field(default_factory=list)


@dataclass
class Tables:
    gates: list[GateRow]
    rules: list[tuple[str, str, str]]
    expressions: list[tuple[str, str]]
    series: list[tuple[str, str, str, str]]  # name, fill-in, file, path


def tables(tidefile: Path) -> Tables:
    """DWR's gate, rule and rule-series tables, as HYDRO echoed them."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        inp = f["hydro/input"]
        gates = [GateRow(_s(r["name"]), _s(r["from_obj"]).lower() == "reservoir", _s(r["from_identifier"]),
                         int(r["to_node"])) for r in inp["gate"][:]]
        by = {g.name.lower(): g for g in gates}
        # HYDRO numbers a gate's devices weirs first, then pipes, each in table order.
        for r in inp["gate_weir_device"][:]:
            by[_s(r["gate_name"]).lower()].devices.append(DeviceRow(
                _s(r["device"]).lower(), False, float(r["nduplicate"]), float(r["width"]), float(r["elev"]),
                float(r["height"]), float(r["cf_to_node"]), float(r["cf_from_node"]),
                DEFAULT_OP[_s(r["default_op"]).lower()]))
        for r in inp["gate_pipe_device"][:]:
            by[_s(r["gate_name"]).lower()].devices.append(DeviceRow(
                _s(r["device"]).lower(), True, float(r["nduplicate"]), float(r["radius"]), float(r["elev"]),
                0.0, float(r["cf_to_node"]), float(r["cf_from_node"]), DEFAULT_OP[_s(r["default_op"]).lower()]))
        rules = [(_s(r["name"]), _s(r["action"]), _s(r["trigger"])) for r in inp["operating_rule"][:]]
        expressions = [(_s(r["name"]), _s(r["definition"])) for r in inp["oprule_expression"][:]]
        series = [(_s(r["name"]).lower(), _s(r["fillin"]).lower(), _s(r["file"]), _s(r["path"]))
                  for r in inp["oprule_time_series"][:]]
    return Tables(gates, rules, expressions, series)


def series_on_steps(row: tuple[str, str, str, str], times: np.ndarray, tool, units: list | None = None) -> np.ndarray:
    """A series' value at each step's time, as HYDRO takes it (rule series and
    boundary inputs alike): a value stamped at the time itself; else, unless
    interpolated, an instantaneous or irregular series' last value and a
    period average's own period (the value stamped at the period's end).
    A missing value takes the one before it (DWR's `cont_missing`). `tool`:
    dsstool's path, or a reader with `Dss`'s `read` and `read_irregular`.
    `units`, if given, gets the series' DSS units appended ("" for a constant)."""
    name, fill, file, path = row
    if file.lower() == "constant":
        if units is not None:
            units.append("")
        return np.full(len(times), float(path))
    d = tool if hasattr(tool, "read") else Dss(tool)
    if is_irregular(path):
        # A year at a time: dsstool hands back at most READ_LIMIT values a read.
        pts: list[tuple[int, float]] = []
        end = int(times[-1]) + 86_400
        start = int(times[0]) - YEAR
        while True:
            for a in range(start, end, YEAR):
                got, u, _ = d.read_irregular(file, path, a, min(a + YEAR, end))
                if units is not None and u:
                    units.append(u)
                if len(got) >= READ_LIMIT:
                    raise ValueError(f"{name}: {path} has more values in a year than dsstool reads at once")
                pts += got
            if any(x[0] <= times[0] for x in pts) or int(times[0]) - start >= LOOKBACK:
                break
            end, start = start, start - 5 * YEAR
        pts = sorted(set(pts))
        t = np.array([p[0] for p in pts], dtype=np.int64)
        v = np.array([p[1] for p in pts])
        i = np.searchsorted(t, times, side="right") - 1
        if len(t) == 0 or i.min() < 0:
            raise ValueError(f"{name}: {path} has no value before {int(times[0])}")
        return v[i]
    iv = interval(path)
    first = int(times[0]) - (int(times[0]) - PST) % iv
    last = int(times[-1]) + (-(int(times[-1]) - PST)) % iv
    n = (last - first) // iv + 1
    vals, u, kind = d.read(file, path, first, n)
    if units is not None:
        units.append(u)
    good = [v for v in vals if v is not None]
    if not good:
        raise ValueError(f"{name}: {path} holds no values")
    filled, prev = [], good[0]
    for v in vals:
        prev = prev if v is None else v
        filled.append(prev)
    stamps = first + iv * np.arange(n)
    y = np.array(filled)
    inst = kind.upper().startswith("INST")
    # HYDRO's fillin_code reads "linear" as interpolated (common/utilities.f90).
    if (fill in ("interp", "linear") or (fill == "data" and inst)) and "GATE" not in path.upper():
        return np.interp(times, stamps, y)
    k = (times - first) // iv
    on = (times - first) % iv == 0
    return np.where(on | inst, y[np.minimum(k, n - 1)], y[np.minimum(k + 1, n - 1)])


class Water:
    """The water the rules read, in DSM2's units, at the current step: `k`
    is the record of the step's time."""

    def __init__(self, op: Operated) -> None:
        self.op = op
        self.k = 0
        self.dt = op.dt

    @property
    def time(self) -> int:
        return self.op.t0 + self.k * self.op.dt

    def ts(self, name: str) -> float:
        return float(self.op.ts[name][self.k])

    def input_flow(self, name: str) -> float:
        return float(self.op.qext[name][self.k])

    def has(self, kind: str, x) -> bool:
        return x in self.op.ts if kind == "ts" else x in self.op.chan_index

    def length(self, ch: int) -> float:
        return self.op.lengths[self.op.chan_index[ch]]

    def chan_stage(self, ch: int, d: float) -> float:
        return self.at(ch, d)[0]

    def chan_flow(self, ch: int, d: float) -> float:
        return self.at(ch, d)[1]

    def chan_vel(self, ch: int, d: float) -> float:
        # HYDRO's ChannelVelocity: the flow there over the section's area at the level there.
        z, q = self.at(ch, d)
        return q / self.op.area_ft2(self.op.chan_index[ch], d, z)

    def res_stage(self, res: str) -> float:
        raise oprule.RuleError("res_stage is not read from this water")

    def res_flow(self, res: str, node: int) -> float:
        raise oprule.RuleError("res_flow is not interpreted (no DWR rule uses it)")


class HydroWater(Water):
    """HYDRO's own water, from its instantaneous record at its computational
    points, read linearly between them (HYDRO's CompPointAtDist); `s` is
    the record of the state to read."""

    def __init__(self, op: Operated, tidefile: Path, records: int) -> None:
        super().__init__(op)
        self.s = 0
        self.tidefile, self.records = tidefile, records
        self.cols: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}

    def _channel(self, c: int):
        if c not in self.cols:
            import h5py

            with h5py.File(self.tidefile, "r") as f:
                cp = f["hydro/geometry/hydro_comp_point"][:]
                rows = sorted((float(r["distance"]), int(r["comp_index"]) - 1) for r in cp if int(r["channel"]) == c + 1)
                idx = [i for _, i in rows]
                d = f["hydro/data"]
                ws = d["inst water surface"][: self.records, min(idx): max(idx) + 1][:, [i - min(idx) for i in idx]]
                fl = d["inst flow"][: self.records, min(idx): max(idx) + 1][:, [i - min(idx) for i in idx]]
            self.cols[c] = (np.array([x for x, _ in rows]), ws.astype(float), fl.astype(float))
        return self.cols[c]

    def at(self, ch: int, d: float) -> tuple[float, float]:
        x, ws, fl = self._channel(self.op.chan_index[ch])
        return float(np.interp(d, x, ws[self.s])), float(np.interp(d, x, fl[self.s]))

    def res_stage(self, res: str) -> float:
        """A reservoir's level, ft: HYDRO's "reservoir height" at the record (the forebay guard, #184)."""
        if not hasattr(self, "_pools"):
            import h5py

            with h5py.File(self.tidefile, "r") as f:
                names = [_s(x).lower() for x in f["hydro/geometry/reservoir_names"][:]]
                self._pools = (names, f["hydro/data/reservoir height"][: self.records, :].astype(float))
        names, z = self._pools
        if res not in names:
            raise oprule.RuleError(f"no reservoir {res}")
        return float(z[self.s, names.index(res)])


class OurWater(Water):
    """Our solver's water, read linearly between its points."""

    def __init__(self, op: Operated, sv) -> None:
        super().__init__(op)
        self.sv = sv

    def at(self, ch: int, d: float) -> tuple[float, float]:
        c = self.op.chan_index[ch]
        z, q, _ = self.sv.channel(c)
        x = np.linspace(0.0, self.op.lengths[c], len(z))
        return float(np.interp(d, x, z)) / FT, float(np.interp(d, x, q)) / CFS

    def res_stage(self, res: str) -> float:
        """A pool's level, ft: the first of its unknowns in the solver's elements (`Operated.pool_at`)."""
        if res not in self.op.pool_at:
            raise oprule.RuleError(f"no reservoir {res}")
        return float(self.sv.elements()[self.op.pool_at[res]]) / FT


@dataclass
class Operated:
    """DWR's gates and rules set up over one HYDRO run."""

    tables: Tables
    t0: int
    dt: int
    ts: dict[str, np.ndarray]
    qext: dict[str, np.ndarray]  # the flows rules may set: HYDRO's instantaneous record, cfs
    chan_index: dict[int, int]  # DWR's channel number -> the tidefile's order
    lengths: list[float]  # ft
    variables: dict[tuple, oprule.Variable] = field(default_factory=dict)
    rules: oprule.Rules | None = None
    sv: object = None
    sections: object = None  # the network's channels, for areas at a level
    pool_at: dict = field(default_factory=dict)  # each pool's name -> its level's place in the solver's elements

    def area_ft2(self, c: int, d: float, z: float) -> float:
        """Channel c's area at distance d (ft) with the water at z (ft):
        its two nearest sections' areas at that level, mixed by distance."""
        m = len(self.sections[c][4])
        f = min(max(d / self.lengths[c], 0.0), 1.0) * (m - 1)
        j = min(int(f), m - 2)
        w = f - j
        a = (1 - w) * self.sv.area(c, j, z * FT) + w * self.sv.area(c, j + 1, z * FT)
        return a / (FT * FT)

    def gate_settings(self, name: str) -> list[float]:
        """A gate's parameters for the solver, SI: standing or not, then each
        device's width, base, height, count, coefficients and fractions."""
        g = name.lower()
        v = self.variables
        out = [v[("gate_install", g)].value]
        for d in next(x for x in self.tables.gates if x.name.lower() == g).devices:
            k = (g, d.name)
            out += [v[("gate_width", *k)].value * FT, v[("gate_elev", *k)].value * FT, v[("gate_height", *k)].value * FT,
                    v[("gate_nduplicate", *k)].value, v[("gate_coef", *k, "to_node")].value,
                    v[("gate_coef", *k, "from_node")].value, v[("gate_op", *k, "to_node")].value,
                    v[("gate_op", *k, "from_node")].value]
        return out


def variables(t: Tables, controlled: list[str]) -> dict[tuple, oprule.Variable]:
    """Every setting a rule may act on, at DWR's table values."""
    V = oprule.Variable
    out: dict[tuple, oprule.Variable] = {}
    for g in t.gates:
        n = g.name.lower()
        out[("gate_install", n)] = V(f"{n} installed", 1.0, False)
        for d in g.devices:
            k = (n, d.name)
            for key, val in (("gate_width", d.width), ("gate_elev", d.elev), ("gate_height", d.height),
                             ("gate_nduplicate", d.count)):
                out[(key, *k)] = V(f"{n} {d.name} {key}", val, True, oprule.const(val))
            for direction, op, cf in (("to_node", d.op[0], d.cf_to), ("from_node", d.op[1], d.cf_from)):
                out[("gate_op", *k, direction)] = V(f"{n} {d.name} op {direction}", op, True, oprule.const(op))
                out[("gate_coef", *k, direction)] = V(f"{n} {d.name} coef {direction}", cf, False)
    for name in controlled:
        out[("ext_flow", name)] = V(f"{name} flow", 0.0, True,
                                    oprule.Node(lambda m, name=name: m.input_flow(name), True))
    return out


def prepare(tidefile: Path, net: Network, run: Run, first: int, tool) -> tuple[Network, Run, Operated, dict]:
    """The network and window read by `network.read`, with DWR's gates
    operated in place of replayed: returns them changed, the gates and rules
    (their state to be run up to the window's start on HYDRO's water,
    `run_up`), and the gate specs for the binding."""
    import h5py

    t = tables(tidefile)
    with h5py.File(tidefile, "r") as f:
        inp, geo, data = f["hydro/input"], f["hydro/geometry"], f["hydro/data"]
        flow_ds = data["channel flow"]
        dt = int(interval_s(flow_ds.attrs["interval"][0]))
        t0 = tidefile_start(flow_ds.attrs["start_time"][0])
        chans = inp["channel"][:]
        chan_index = {int(c): k for k, c in enumerate(chans["chan_no"])}
        lengths = [float(x) for x in chans["length"]]
        records = first + run.steps + 1
        controlled = sorted({m.group(1).lower() for _, a, _ in t.rules for m in EXT_FLOW.finditer(a)})
        names = [_s(x).lower() for x in geo["qext"]["name"]]
        qcol = {n: names.index(n) for n in controlled}
        qext = {n: data["inst qext flow"][:records, j].astype(float) for n, j in qcol.items()}
        given = {n: v[first + 1: first + 1 + run.steps] for n, v in qext.items()}
        qnode = {}
        for r in geo["node_flow_connections"][:]:
            if _s(r["flow_type"]).lower() == "qext":
                qnode[int(r["flow_index"]) - 1] = int(r["ext_node_no"])
        dev = data["inst device flow"][first, :, :].astype(float) * CFS
    dev0 = {g.name.lower(): [float(dev[d, k]) for d in range(len(g.devices))] for k, g in enumerate(t.gates)}
    at = {}
    for name, j in qcol.items():
        if j not in qnode:
            raise oprule.RuleError(f"{name}: a rule sets a flow that is not at a node")
        at[name] = qnode[j]
    return setup(t, net, run, Inputs(t0, dt, records, qext, given, at, dev0, chan_index, lengths, qcol), tool)


@dataclass
class Inputs:
    """What setting up the gates and rules needs besides their tables, in
    DSM2's units: from a tidefile (`prepare`) or from DWR's inputs
    (`driver.operated`)."""

    t0: int  # UTC time of the rules' record 0
    dt: int
    records: int  # rule records, the start first
    qext: dict  # each flow a rule may set: its own input at every record, cfs
    given: dict  # the same over the window's steps, as the replayed forcing gives it at its node (each step's end), cfs
    nodes: dict  # each such flow's node (DWR's number)
    dev0: dict  # each gate's devices' flows at the window's start, m3/s, by gate name
    chan_index: dict  # DWR's channel number -> the network's channel order
    lengths: list  # each channel's length, ft
    columns: dict = field(default_factory=dict)  # each flow's column in the tidefile's external flows


def setup(t: Tables, net: Network, run: Run, inp: Inputs, tool) -> tuple[Network, Run, Operated, dict]:
    """The operated network from a replayed one (`prepare`, or the driver's):
    each gate link becomes a gate, each gated pool opening a pool gate, and
    each flow a rule may set is taken out of the forcing. Returns the
    network and run changed, the gates and rules, and the gate specs."""
    times = inp.t0 + inp.dt * np.arange(inp.records, dtype=np.int64)
    controlled = sorted(inp.qext)
    ts = {row[0]: series_on_steps(row, times, tool) for row in t.series}
    op = Operated(t, inp.t0, inp.dt, ts, inp.qext, inp.chan_index, inp.lengths, variables(t, controlled),
                  sections=net.channels)

    # Gates on channels: each replayed link becomes a gate from the channel
    # end's own node (DSM2's water body) to the junction (DSM2's node).
    n_pools = len(net.pools)
    row = {g.name.lower(): g for g in t.gates}
    gates, gate_names = [], []
    el = list(run.initial[2])
    link_init = el[n_pools: n_pools + len(net.links)]
    for (a, b), name, (q_link,) in zip(net.links, net.gate_names, link_init):
        own = net.node_ids.index(("gate", name))
        g = row[name.lower()]
        q = q_link if a == own else -q_link
        gates.append((own, b if a == own else a, _device_specs(g), 0))
        gate_names.append(name)
        el[n_pools + len(gates) - 1] = [q] + list(inp.dev0.get(name.lower(), [0.0] * len(g.devices)))
    params = [(e, k, s) for e, k, s in run.params if not (n_pools <= e < n_pools + len(net.links))]

    # Gates into reservoirs: each gated opening passes its devices' flows.
    pool_gates, pool_gate_names = [], []
    pools = []
    for p, ((levels, areas), openings, inflow) in enumerate(net.pools):
        ops = []
        used = [k for e, k, _ in params if e == p and k != inflow] + ([inflow] if inflow >= 0 else [])
        used += [o[3] for o in openings if o[3] >= 0]
        base = max(used, default=-1) + 1
        extra = []
        for k, (node_i, cin, cout, prm, facing) in enumerate(openings):
            if prm < 0:
                ops.append((node_i, cin, cout, prm, facing))
                continue
            g = next(x for x in t.gates if x.reservoir and x.obj.lower() == net.pool_names[p].lower()
                     and x.node == net.node_ids[node_i])
            params = [x for x in params if not (x[0] == p and x[1] == prm)]
            ops.append((node_i, 0.0, 0.0, -1, facing))
            pool_gates.append((p, k, _device_specs(g), base))
            pool_gate_names.append((p, base, g.name))
            base += 1 + 8 * len(g.devices)
            extra += list(inp.dev0.get(g.name.lower(), [0.0] * len(g.devices)))
        pools.append(((levels, areas), ops, inflow))
        el[p] = list(el[p]) + extra

    # Flows the rules may set: out of the replayed forcing, node by node.
    index = {n: i for i, n in enumerate(net.node_ids)}
    inflow = {nd: np.array(s) for nd, s in run.inflow}
    op.controlled = {}
    op.qext_columns = inp.columns  # each flow's column in the tidefile's external flows
    for name in controlled:
        nd = index[inp.nodes[name]]
        inflow[nd] = inflow.get(nd, np.zeros(run.steps)) - np.asarray(inp.given[name]) * CFS
        op.controlled[name] = nd

    net2 = Network(net.nodes, net.channels, pools, [], net.node_ids, net.channel_ids, net.pool_names, [],
                   list(net.flooded), list(net.flooded_names), list(net.pool_columns), list(net.midpoints))
    run2 = Run(run.t0, run.dt, run.steps, run.theta, run.stage, [(nd, s.tolist()) for nd, s in inflow.items()], params,
               (run.initial[0], run.initial[1], el), run.truth_flow, run.truth_stage, run.truth_pool, run.qext, run.qext_names,
               pool_qext_theta=run.pool_qext_theta)
    specs = {"gates": gates, "pool_gates": pool_gates, "gate_elements": [(n_pools + k, n) for k, n in enumerate(gate_names)],
             "pool_gate_settings": pool_gate_names}
    off = 0
    for name, size in zip(net.pool_names, pool_sizes(net2, specs)):
        op.pool_at[name.lower()] = off
        off += size + 1  # its unknowns, then the water it holds (as tidefile.from_solver reads them)
    return net2, run2, op, specs


def pool_sizes(net: Network, specs: dict) -> list[int]:
    """Each pool's unknowns in the operated network: its level, its
    openings' flows, and each gated opening's devices' flows."""
    return [1 + len(p[1]) + sum(len(g[2]) for g in specs["pool_gates"] if g[0] == k) for k, p in enumerate(net.pools)]


def _device_specs(g: GateRow) -> list[tuple]:
    """A gate's devices for the binding, SI, at DWR's table values."""
    return [(1 if d.pipe else 0, d.width * FT, d.elev * FT, d.height * FT, d.count, d.cf_to, d.cf_from, d.op[0], d.op[1])
            for d in g.devices]


def solver(net: Network, run: Run, specs: dict, tolerance: float = 1e-4, flooded_scheme: str = "semi-implicit"):
    """Our solver over the operated network, stepped one step at a time.
    `flooded_scheme`: how its flooded areas step their free surface (#174)."""
    import fdmr_py

    return fdmr_py.SaintVenant(net.nodes, net.channels, net.pools, net.links, net.flooded, run.initial, run.dt, run.steps,
                               run.theta, tolerance, run.stage, run.inflow, run.params, specs["gates"], specs["pool_gates"],
                               midpoints=net.midpoints, flooded_scheme=flooded_scheme)


def make_rules(op: Operated, water: Water) -> oprule.Rules:
    """DWR's expressions and rules, read in HYDRO's order, over `water`."""
    rules = oprule.Rules(op.variables, water)
    for name, text in op.tables.expressions:
        rules.define(name, text)
    for name, action, trigger in op.tables.rules:
        rules.add(name, action, trigger)
    return rules


def run_up(op: Operated, tidefile: Path, until: int, watch=None) -> HydroWater:
    """Run the rules on HYDRO's own water from its start to record `until`,
    as HYDRO ran them (`op.sv` gives the sections for a velocity). `watch(water)`
    is called after each step's settings are made, with the step's water."""
    water = HydroWater(op, tidefile, len(next(iter(op.ts.values()))))
    op.rules = make_rules(op, water)
    for k in range(1, until + 1):
        water.k, water.s = k, k - 1
        op.rules.before_step()
        water.s = k
        if watch is not None:
            watch(water)
        op.rules.after_step()
    return water


def simulate(op: Operated, run: Run, specs: dict, first: int, watch=None, points: bool = False):
    """Run our solver (`op.sv`, from `solver`) over the window with DWR's
    gates operated by DWR's rules (run up by `run_up`) on our own water.
    Returns node levels (steps, nodes), channel end flows (steps, channels,
    2) and the elements' summaries, as `network.simulate` does;
    `watch(step, water)` is called after each step.

    With `points`, also every channel's `network.Points`, the start first,
    gathered step by step as 32-bit floats (what a tidefile holds: 14 days
    of the Delta is about 115 MB so, against several GB as Python lists);
    and `run.qext` becomes a copy in which each flow the rules set is its
    value at each step's end, as handed to the solver, for the tidefile
    written from it (tidefile.from_solver weights it in time, #138).
    With points and flooded areas, the points' `blocks` hold each area's
    water cell by cell (`tidal_network.BlockWater`, #174), 32-bit too."""
    from fdmr_plugins.tidal_network import BlockWater

    from .network import points_from

    sv = op.sv
    water = OurWater(op, sv)
    op.rules.model = water
    zs = np.empty((run.steps, len(run.initial[0])))
    qs = np.empty((run.steps, 2 * len(run.initial[1])))
    es: np.ndarray | None = None
    flat: np.ndarray | None = None
    blocks: list = []
    flow_parts = {}
    if points:
        p0 = sv.points()
        flat = np.empty((run.steps + 1, len(p0)), dtype=np.float32)
        flat[0] = p0
        if run.qext is not None:
            run.qext = np.array(run.qext, dtype=float)
        for k in range(_flooded_count(sv)):
            held, count = sv.block_water(k)
            b = BlockWater.empty(run.steps + 1, len(held), len(count), np.float32)
            b.record(0, held, np.zeros(len(count)))
            blocks.append((b, np.array(count)))
    for i in range(run.steps):
        water.k = first + 1 + i
        op.rules.before_step()
        params = []
        for e, name in specs["gate_elements"]:
            params += [(e, k, v) for k, v in enumerate(op.gate_settings(name))]
        for p, base, name in specs["pool_gate_settings"]:
            params += [(p, base + k, v) for k, v in enumerate(op.gate_settings(name))]
        inflow = []
        for name, nd in op.controlled.items():
            given = op.variables[("ext_flow", name)].value * CFS
            inflow.append((nd, given))
            if points and run.qext is not None:
                run.qext[i + 1, op.qext_columns[name]] = given
        parts = sv.step(params, inflow)
        # Older bindings only expose end states. Preserve that interface for
        # old wheels while recording the accepted intervals when available.
        if points and parts > 1 and hasattr(sv, "flow_parts"):
            flow_parts[i + 1] = sv.flow_parts()
            if len(flow_parts[i + 1]) != parts:
                raise ValueError("incomplete flow history for divided step")
        op.rules.after_step()
        zs[i] = sv.node_levels()
        qs[i] = sv.end_flows()
        e = sv.elements()
        if es is None:
            es = np.empty((run.steps, len(e)))
        es[i] = e
        if points:
            flat[i + 1] = sv.points()
            for k, (b, count) in enumerate(blocks):
                held, now = sv.block_water(k)
                now = np.array(now)
                b.record(i + 1, held, now - count)  # the step's, from the solver's running count
                blocks[k] = (b, now)
        if watch is not None:
            watch(i, water)
    out = zs, qs.reshape(run.steps, -1, 2), es
    if not points:
        return out
    pts = points_from(flat, op.sections)
    pts.blocks = [b for b, _ in blocks]
    pts.flow_parts = flow_parts
    return (*out, pts)


def _flooded_count(sv) -> int:
    """How many flooded areas a stepped solver has."""
    k = 0
    while True:
        try:
            sv.block_layout(k)
        except ValueError:
            return k
        k += 1
