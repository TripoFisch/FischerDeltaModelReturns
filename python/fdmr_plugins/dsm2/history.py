"""Historical experiments outside DWR's usual input set (#169, #170): what a
replay of a past year needs beyond `fdmr_runner.experiment`'s gate overrides.

- **Forcing from tables** (`Forced`, `forcing_series`): a year DWR's input set
  does not reach (1977) is forced as the live cycle forces today (`study.build`
  with live series): each boundary series named by its DSS path's B and C
  parts, from a table of the experiment's own (daily or hourly, Pacific
  Standard Time), every other series DWR's for the same days of a reference
  year. A setting (a gate's installation, say) is held at a value.
- **A rock barrier** (`Barrier`, `add_barriers`): a channel closed at one end,
  as DWR itself models the West False River barrier in its historical inputs
  (ref:dwr2026dsm2input): a gate from the channel to its node with one weir
  device, its crest above any tide, installed (`gate_install`) between two
  times by operating rules on the clock. HYDRO and our own solver read it
  alike (`driver`, `oprule`).
- **Tracer releases** (`Release`, `release_study`): a conservative tracer
  given to one inflow for a time, as a QUAL study of its own on the run's
  tidefile (one constituent per release), and the same releases through our
  own transport block (`qual_driver.run`).
- **Where the tracer went** (`Section`, `Fluxes`): the tracer's mass through
  a channel's end and out by each external flow (exports, diversions),
  summed over the run as a share of the mass released: the Fischer Delta
  Model's own measure in SJRG-24's Table 2 (ref:flowscience2005sjrg24).

Times are UTC seconds; DSM2's clock is Pacific Standard Time.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import dss, study
from .breach import _with_file, dsm2_time
from .network import CFS, FT, _s

DAY = 86_400
HOUR = 3600


# ---------------------------------------------------------------- forcing


def pst(text: str) -> int:
    """UTC time of a date or date-time on DSM2's clock (Pacific Standard Time)."""
    return int(datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp()) + dss.PST


def read_table(path: Path) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """A forcing table: a `time` column (a date, or a date and hour, PST) and
    one column per series; empty cells are missing (NaN)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(r for r in f if not r.startswith("#")))
    t = np.array([pst(r["time"]) for r in rows], dtype=np.int64)
    cols = {k: np.array([float(r[k]) if r[k] not in ("", None) else np.nan for r in rows])
            for k in rows[0] if k != "time"}
    return t, cols


def on_steps(t: np.ndarray, v: np.ndarray, t0: int, step: int, n: int, daily: bool) -> list[float]:
    """n values every `step` s from t0. A daily table's value holds through its
    day (as DWR's own daily inputs do); an hourly one is drawn linearly
    between its hours. Missing values are bridged linearly; past either end
    the end value is held."""
    ok = np.isfinite(v)
    if not ok.any():
        raise ValueError("a forcing column with no values")
    tt, vv = t[ok], v[ok]
    times = t0 + step * np.arange(n, dtype=np.int64)
    if daily:
        full = np.interp(t, tt, vv)  # a missing day bridged linearly from its neighbours
        # A value stamped at a day's start covers [start, start + DAY); a regular DSS value covers the step ending at it.
        j = np.searchsorted(t, times - 1, side="right") - 1
        return [float(x) for x in np.where(j >= 0, full[np.clip(j, 0, None)], full[0])]
    return [float(x) for x in np.interp(times, tt, vv)]


def lowest_stage(tables: dict[str, tuple[np.ndarray, dict]], forced: list[Forced], t0: int, t1: int) -> int | None:
    """When, in [t0, t1], the lowest value of any forced STAGE series comes:
    the tide's lowest water, where shallow channels first run dry (#170).
    None if nothing forces a stage."""
    best: tuple[float, int] | None = None
    for f in forced:
        if f.c.upper() != "STAGE" or f.table not in tables:
            continue
        t, cols = tables[f.table]
        v = cols.get(f.column)
        if v is None:
            continue
        ok = np.isfinite(v) & (t >= t0) & (t <= t1)
        if ok.any():
            i = int(np.argmin(np.where(ok, v, np.inf)))
            if best is None or v[i] < best[0]:
                best = (float(v[i]), int(t[i]))
    return None if best is None else best[1]


@dataclass(frozen=True)
class Forced:
    """One series of the study given from a table: the study's series whose
    path has these B and C parts (any E and F), the table (`daily` or
    `hourly`) and its column, the table's units and a factor to DSS units.
    `how`: where the column comes from, for the run's record."""

    b: str
    c: str
    table: str
    column: str
    units: str
    scale: float = 1.0
    how: str = ""
    optional: bool = False  # a series some input sets have and others not (a later intake): skipped where absent


@dataclass(frozen=True)
class Held:
    """A setting held at one value over the run (a gate's installation, a
    weir's elevation), on every series with these B and C parts."""

    b: str
    c: str
    value: float
    units: str = "UNSPECIF"
    how: str = ""
    optional: bool = False


def matching(paths: list[str], b: str, c: str) -> list[str]:
    """The A to E parts of every path with these B and C parts."""
    out = []
    for p in paths:
        parts = dss.parts(p)
        if parts[1].upper() == b.upper() and parts[2].upper() == c.upper():
            out.append(study.ae(p))
    return sorted(set(out))


def forcing_series(run_paths: list[str], tables: dict[str, tuple[np.ndarray, dict]], forced: list[Forced],
                   held: list[Held], t0: int, t1: int) -> list:
    """The live series and settings `study.build` takes for a forced run over
    [t0, t1] (a day either side of the run), each written under every one of
    the study's paths it names. A name that matches none of the study's
    series is an error: the forcing must say what it forces."""
    live: list = []
    for f in forced:
        found = matching(run_paths, f.b, f.c)
        if not found:
            if f.optional:
                continue
            raise ValueError(f"forcing {f.b}/{f.c}: no such series in the study")
        t, cols = tables[f.table]
        if f.column not in cols:
            raise ValueError(f"forcing {f.b}/{f.c}: no column {f.column!r} in the {f.table} table")
        for p in found:
            if dss.is_irregular(p):
                raise ValueError(f"forcing {p}: a table forces regular series only; hold a setting instead")
            step = dss.interval(p)
            n = (t1 - t0) // step + 1
            vals = on_steps(t, cols[f.column] * f.scale, t0, step, n, f.table == "daily")
            live.append(study.LiveSeries(p, f.units, t0, vals))
    for h in held:
        found = matching(run_paths, h.b, h.c)
        if not found:
            if h.optional:
                continue
            raise ValueError(f"setting {h.b}/{h.c}: no such series in the study")
        live += [study.LiveSetting(p, h.units, [(t0, float(h.value))]) for p in found]
    return live


# ---------------------------------------------------------------- barriers


@dataclass(frozen=True)
class Barrier:
    """A rock barrier closing a channel at one end: DSM2's channel and the
    node at the end it closes, in from `closed` to `opened` (UTC). Its weir
    is DWR's False River barrier's (ref:dwr2026dsm2input): a crest above
    any tide, so no water passes over it while it is in.

    `pipes` > 0 gives it a bank of culverts through it, as DWR models its
    South Delta barriers' (ref:dwr2026dsm2input): `pipes` pipes of
    `pipe_radius_ft` with their inverts at `pipe_elev_ft`, flow coefficient
    `pipe_coef`. With flapgates they pass water one way only: `pipe_op`
    "unidir_to_node" lets water through only from the channel into the node,
    "unidir_from_node" only from the node into the channel, "gate_open" both
    ways (DSM2's DEFAULT_OP)."""

    name: str
    channel: int
    node: int
    closed: int
    opened: int
    width_ft: float = 300.0
    crest_ft: float = 20.0
    coef: float = 0.65
    pipes: int = 0
    pipe_radius_ft: float = 2.0
    pipe_elev_ft: float = -3.641
    pipe_coef: float = 0.6
    pipe_op: str = "gate_open"

    def __post_init__(self):
        if self.pipe_op not in PIPE_OPS:
            raise ValueError(f"{self.name}: pipe_op {self.pipe_op!r} is not one of {PIPE_OPS}")
        if self.pipes < 0:
            raise ValueError(f"{self.name}: {self.pipes} pipes")


PIPE_OPS = ("gate_open", "unidir_to_node", "unidir_from_node")


def barrier_tables(barriers: list[Barrier]) -> tuple[str, str]:
    """The grid (GATE, GATE_WEIR_DEVICE, GATE_PIPE_DEVICE) and the rules installing each barrier."""
    head = "# A historical experiment's barriers (fdmr_plugins.dsm2.history, #170)\n"
    grid = [head, "GATE", "NAME  FROM_OBJ  FROM_IDENTIFIER  TO_NODE"]
    grid += [f"{b.name}  channel  {b.channel}  {b.node}" for b in barriers]
    grid += ["END", "", "GATE_WEIR_DEVICE",
             "GATE_NAME  DEVICE  NDUPLICATE  WIDTH  ELEV  HEIGHT  CF_FROM_NODE  CF_TO_NODE  DEFAULT_OP"]
    grid += [f"{b.name}  barrier  1.000  {b.width_ft:.3f}  {b.crest_ft:.3f}  9999.000  {b.coef:.4f}  {b.coef:.4f}  gate_open"
             for b in barriers]
    grid += ["END", ""]
    piped = [b for b in barriers if b.pipes]
    if piped:
        grid += ["GATE_PIPE_DEVICE", "GATE_NAME  DEVICE  NDUPLICATE  RADIUS  ELEV  CF_FROM_NODE  CF_TO_NODE  DEFAULT_OP"]
        grid += [f"{b.name}  pipes  {b.pipes}  {b.pipe_radius_ft:.3f}  {b.pipe_elev_ft:.3f}  {b.pipe_coef:.4f}  "
                 f"{b.pipe_coef:.4f}  {b.pipe_op}" for b in piped]
        grid += ["END", ""]
    rules = [head, "OPERATING_RULE", "NAME  ACTION  TRIGGER"]
    for b in barriers:
        if b.opened <= b.closed:
            raise ValueError(f"{b.name}: removed before it was closed")
        a, z = dsm2_time(b.closed), dsm2_time(b.opened)
        rules.append(f'{b.name}_in  "SET gate_install(gate={b.name}) TO 1.0"  "DATETIME >= {a} AND DATETIME < {z}"')
        rules.append(f'{b.name}_out  "SET gate_install(gate={b.name}) TO 0.0"  "DATETIME < {a} OR DATETIME >= {z}"')
    rules += ["END", ""]
    return "\n".join(grid), "\n".join(rules)


def _barrier_how(b: Barrier) -> str:
    how = (f"channel {b.channel} closed at node {b.node} from {dsm2_time(b.closed)} to {dsm2_time(b.opened)} PST: "
           f"a weir {b.width_ft:g} ft wide, crest {b.crest_ft:g} ft")
    if b.pipes:
        way = {"gate_open": "both ways", "unidir_to_node": f"only from channel {b.channel} into node {b.node}",
               "unidir_from_node": f"only from node {b.node} into channel {b.channel}"}[b.pipe_op]
        how += (f", with {b.pipes} pipes of radius {b.pipe_radius_ft:g} ft (invert {b.pipe_elev_ft:g} ft, "
                f"coefficient {b.pipe_coef:g}) passing water {way}")
    return how


def add_barriers(run_dir: Path, mains: list[str], barriers: list[Barrier]) -> list[dict]:
    """Add the barriers to a built run folder, HYDRO's main only (QUAL takes
    the grid from HYDRO's tidefile, `breach.add`). Returns what was added."""
    if not barriers:
        return []
    grid, rules = barrier_tables(barriers)
    files = {k: run_dir / f"history_barrier_{k}.inp" for k in ("grid", "oprule")}
    files["grid"].write_text(grid, encoding="utf-8")
    files["oprule"].write_text(rules, encoding="utf-8")
    p = run_dir / mains[0]
    note = "a historical experiment's barriers (#170)"
    text = _with_file(p.read_text(encoding="utf-8"), "GRID", str(files["grid"]), note)
    text = _with_file(text, "OPERATION", str(files["oprule"]), note)
    p.write_text(text, encoding="utf-8")
    return [{"input": f"barrier {b.name}", "how": _barrier_how(b)} for b in barriers]


# ---------------------------------------------------------------- tracer releases


@dataclass(frozen=True)
class Release:
    """A tracer released with one inflow from `start` (UTC) for `hours`."""

    name: str  # its constituent's name in QUAL: lower case, no spaces
    start: int
    hours: float = 24.0


RELEASE_DSS = "release.dss"
RELEASE_STEM = "qual_release"
CONC = 1000.0  # the tracer's concentration in the inflow while released: arbitrary, shares are what count


def release_path(r: Release) -> str:
    return f"/FDMR/RELEASE/{r.name.upper()}//15MIN/FDMR-HIST/"


def release_values(r: Release, t0: int, n: int, step: int = 900) -> list[float]:
    """The release's concentration in its inflow every `step` s from t0 (a
    value covers the step ending at its time)."""
    a, b = r.start, r.start + int(r.hours * HOUR)
    return [CONC if a < t0 + i * step <= b else 0.0 for i in range(n)]


def release_study(run_dir: Path, inflow: tuple[str, str, str], releases: list[Release], tool: str,
                  t0: int, t1: int, watch_channel: int) -> str:
    """A QUAL study of the releases on the run's tidefile (`tracer.study_main`):
    each release a constituent of its own carried by `inflow` (name, "node"
    or "reservoir", where; `tracer.inflows`), each written out daily at one
    channel (QUAL only carries a constituent some output asks for). Returns
    the study's main file's name."""
    from . import tracer

    d = dss.Dss(tool)
    n = (t1 - t0) // 900 + 1
    for r in releases:
        d.write(str(run_dir / RELEASE_DSS), release_path(r), t0, release_values(r, t0, n), "UNIT", "INST-VAL")
    name, kind, where = inflow
    key = "NODE_CONCENTRATION\nNAME  NODE_NO" if kind == "node" else "RESERVOIR_CONCENTRATION\nNAME  RES_NAME"
    rows = "".join(f"{name}  {where}  {r.name}  last  ${{STUDYDIR}}/{RELEASE_DSS}  {release_path(r)}\n" for r in releases)
    (run_dir / f"{RELEASE_STEM}_conc.inp").write_text(f"{key}  VARIABLE  FILLIN  FILE  PATH\n{rows}END\n", encoding="utf-8")
    outs = "".join(f"{r.name}  {watch_channel}  0  {r.name}  1DAY  ave  ${{DSM2OUTPUTDIR}}/{RELEASE_STEM}.dss\n" for r in releases)
    (run_dir / f"{RELEASE_STEM}_out.inp").write_text(
        f"OUTPUT_CHANNEL\nNAME  CHAN_NO  DISTANCE  VARIABLE  INTERVAL  PERIOD_OP  FILE\n{outs}END\n", encoding="utf-8")
    (run_dir / f"{RELEASE_STEM}.inp").write_text(tracer.study_main(RELEASE_STEM), encoding="utf-8")
    return f"{RELEASE_STEM}.inp"


@dataclass(frozen=True)
class Section:
    """Where a share of the tracer is counted: through a DSM2 channel's end at
    `node`, positive toward that node (`channel`), or out of the Delta by
    the named external flows (`flows`: exports, diversions)."""

    name: str
    channel: int | None = None
    node: int | None = None
    flows: tuple[str, ...] = ()


class Fluxes:
    """Each section's tracer mass, summed over the records from the first,
    for each of several constituents, from the water's records (5-minute
    means of end flows and external flows) and each record's concentrations."""

    def __init__(self, sections: list[Section], channel_ids: list[int], up: np.ndarray, down: np.ndarray,
                 node_ids: list, qext_names: list[str], n_const: int, dt: float) -> None:
        self.sections, self.dt = sections, float(dt)
        self.ends: list[tuple[int, int, float]] = []  # (section, channel index, end 0 up / 1 down) for channels
        self.qx: list[tuple[int, int]] = []  # (section, qext column)
        self.missing: list[str] = []
        for k, s in enumerate(sections):
            if s.channel is not None:
                if s.channel not in channel_ids:
                    self.missing.append(f"{s.name}: channel {s.channel}")
                    continue
                c = channel_ids.index(s.channel)
                if node_ids[down[c]] == s.node:
                    self.ends.append((k, c, 1))
                elif node_ids[up[c]] == s.node:
                    self.ends.append((k, c, 0))
                else:
                    self.missing.append(f"{s.name}: channel {s.channel} has no end at node {s.node} "
                                        f"(its nodes are {node_ids[up[c]]} and {node_ids[down[c]]})")
            for name in s.flows:
                if name.lower() in qext_names:
                    self.qx.append((k, qext_names.index(name.lower())))
                else:
                    self.missing.append(f"{s.name}: external flow {name}")
        self.mass = np.zeros((len(sections), n_const))
        self.daily: dict[int, np.ndarray] = {}

    def add(self, t: int, end_flow: np.ndarray, end_conc: dict, qext_flow: np.ndarray, qext_conc: dict) -> None:
        """One record: `end_flow` (channels, 2) m3/s, positive downstream;
        `end_conc[(c, e)]` the constituents' concentrations at that end (the
        water crossing it); `qext_flow` m3/s, negative out; `qext_conc[j]` the
        constituents' concentrations of what leaves by flow j."""
        for k, c, e in self.ends:
            q = end_flow[c, e]
            toward = q if e == 1 else -q  # positive toward the section's node
            self.mass[k] += toward * end_conc[(c, e)] * self.dt
        for k, j in self.qx:
            q = qext_flow[j]
            if q < 0:
                self.mass[k] += -q * qext_conc[j] * self.dt
        day = (t - dss.PST) // DAY
        self.daily[day] = self.mass.copy()


def shares(mass: np.ndarray, released: np.ndarray) -> np.ndarray:
    """Percent of each constituent's released mass."""
    return 100.0 * mass / np.where(released > 0, released, np.nan)


def qual_fluxes(tidefile: Path, qual_h5: Path, sections: list[Section], inflow: str,
                releases: list[Release], first: int) -> tuple[dict, list[str]]:
    """Where QUAL carried each release: the sections' masses from the
    tidefile's flows (each record's interval mean) and QUAL's 15-minute
    concentrations at the channels' ends and in the pools, drawn linearly to
    each record's middle. Returns ({release: {section: percent}}, what was
    not found)."""
    import h5py

    from .fields import interval_s, tidefile_start

    with h5py.File(tidefile, "r") as f:
        inp, geo, data = f["hydro/input"], f["hydro/geometry"], f["hydro/data"]
        ch = inp["channel"][:]
        chans = [int(c) for c in ch["chan_no"]]
        nodes = sorted({int(x) for x in ch["upnode"]} | {int(x) for x in ch["downnode"]})
        up = np.array([nodes.index(int(u)) for u in ch["upnode"]])
        down = np.array([nodes.index(int(d)) for d in ch["downnode"]])
        q = geo["qext"][:]
        qnames = [_s(x["name"]).lower() for x in q]
        q_pool = [int(x["attached_obj_type"]) == 3 for x in q]
        q_at = [_s(x["attach_obj_name"]).lower() for x in q]
        ds = data["channel flow"]
        t0, dt = tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0])
        flow = ds[:].astype(np.float32)  # (records, channels, 2) cfs
        qext = data["qext flow"][:].astype(np.float32)
    with h5py.File(qual_h5, "r") as f:
        consts = [x.decode().strip() for x in f["output/constituent_names"][:]]
        cds = f["output/channel concentration"]
        tq0, dtq = tidefile_start(cds.attrs["start_time"][0]), interval_s(cds.attrs["interval"][0])
        qchans = [int(c) for c in f["output/channel_number"][:]]
        pools = [x.decode().strip().lower() for x in f["output/reservoir_names"][:]]
        idx = [consts.index(r.name) for r in releases]
        cconc = cds[:][:, idx].astype(np.float32)  # (times, releases, channels, 2)
        pconc = f["output/reservoir concentration"][:][:, idx].astype(np.float32)  # (times, releases, pools)
    fx = Fluxes(sections, chans, up, down, nodes, qnames, len(releases), dt)
    # A node's water, for a flow taken at a node: any channel end there (QUAL mixes a node fully).
    end_at = {}
    for c in range(len(chans)):
        end_at.setdefault(nodes[up[c]], (c, 0))
        end_at.setdefault(nodes[down[c]], (c, 1))
    qcol = {c: qchans.index(n) for c, n in enumerate(chans) if n in qchans}
    inflow_j = qnames.index(inflow.lower())
    released = np.zeros(len(releases))
    for r in range(first + 1, flow.shape[0]):
        t = t0 + r * dt
        x = ((t - dt / 2) - tq0) / dtq  # the record's middle on QUAL's steps
        i = int(np.clip(np.floor(x), 0, cconc.shape[0] - 2))
        w = float(np.clip(x - i, 0.0, 1.0))
        cc = (1 - w) * cconc[i] + w * cconc[i + 1]
        pc = (1 - w) * pconc[i] + w * pconc[i + 1]
        ends = {(c, e): cc[:, qcol[c], e] for _, c, e in fx.ends if c in qcol}
        qc = {}
        for _, j in fx.qx:
            if q_pool[j]:
                qc[j] = pc[:, pools.index(q_at[j])]
            else:
                c, e = end_at[int(q_at[j])]
                qc[j] = cc[:, qcol[c], e]
        fx.add(t, flow[r].astype(float) * CFS, ends, qext[r].astype(float) * CFS, qc)
        # What came in with the inflow: its flow times the inflow's concentration then.
        conc_in = np.array([CONC if rel.start < t - dt / 2 <= rel.start + int(rel.hours * HOUR) else 0.0 for rel in releases])
        released += max(float(qext[r, inflow_j]) * CFS, 0.0) * conc_in * dt
    pct = shares(fx.mass, released[None, :])
    return ({rel.name: {s.name: round(float(pct[k, i]), 2) for k, s in enumerate(sections)}
             for i, rel in enumerate(releases)}, fx.missing)


def ours_fluxes(water, g, qual_main: Path, tool: str, sections: list[Section], releases: list[Release],
                first: int, last: int, scheme: str | None = None) -> tuple[dict, list[str], dict]:
    """Where our own transport block (`qual_driver.run`) carried each release
    on the same water, one release at a time, with QUAL's release study's
    inflow concentrations. The mass through each channel end is the end's
    flow times the upwind water's concentration (the channel's end cell, or
    the node's mix when the flow comes in), each record. Returns
    ({release: {section: percent}}, what was not found, each release's mass check)."""
    from . import qual_driver

    times = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
    out, checks, missing = {}, {}, []
    for rel in releases:
        src = qual_driver.sources(qual_main, g, times, tool, variable=rel.name)
        fx = Fluxes(sections, g.channel_ids, g.net.up, g.net.down, g.node_ids, g.qext_names, 1, g.dt)
        missing = fx.missing

        def tally(r, tr, fl, qx, fx=fx):
            net = tr.net
            ends = {}
            for _, c, e in fx.ends:
                q = fl[c, e]
                cells = tr.channel_conc(c)
                if e == 1:
                    ends[(c, e)] = np.array([cells[-1] if q > 0 else tr.cn[net.down[c]]])
                else:
                    ends[(c, e)] = np.array([cells[0] if q < 0 else tr.cn[net.up[c]]])
            qc = {j: np.array([tr.cp[g.qext_at[j]] if g.qext_pool[j] else tr.cn[g.qext_at[j]]]) for _, j in fx.qx}
            fx.add(int(g.t0 + r * g.dt), fl, ends, qx, qc)

        more = {"scheme": scheme} if scheme else {}
        _, _, tr, check = qual_driver.run(water, src, g, first, last, [], 0.0, tally=tally, **more)
        pct = shares(fx.mass[:, 0], np.array(tr.inn))
        out[rel.name] = {s.name: round(float(pct[k]), 2) for k, s in enumerate(sections)}
        checks[rel.name] = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in check.items()}
    return out, missing, checks


# ---------------------------------------------------------------- water levels


def channel_levels(tidefile: Path, channel: int) -> tuple[int, int, np.ndarray] | None:
    """A channel's water level (m NAVD88, the mean of its ends: depth over each
    end's bed plus the bed) at each record of a tidefile: (first time, step, levels)."""
    import h5py

    from .fields import interval_s, tidefile_start

    with h5py.File(tidefile, "r") as f:
        nums = [int(c) for c in f["hydro/geometry/channel_number"][:]]
        if channel not in nums:
            return None
        k = nums.index(channel)
        ds = f["hydro/data/channel stage"]
        bed = np.asarray(f["hydro/geometry/channel_bottom"][:], dtype=float)[:, k]  # (2 ends, channels), as tidefile.write reads it
        z = (ds[:, k, :].astype(float) + bed[None, :]).mean(axis=1) * FT
        return tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0]), z


def daily_extremes(t0: int, step: int, z: np.ndarray, min_hours: float = 18.0) -> dict[str, dict[str, float]]:
    """Each PST day's highest and lowest level, where the day has `min_hours` of records."""
    days: dict[str, list[float]] = {}
    for i, v in enumerate(z):
        if np.isfinite(v):
            d = datetime.fromtimestamp(t0 + i * step - dss.PST, timezone.utc).strftime("%Y-%m-%d")
            days.setdefault(d, []).append(float(v))
    need = min_hours * HOUR / step
    return {d: {"high": round(max(v), 3), "low": round(min(v), 3)} for d, v in days.items() if len(v) >= need}


# ---------------------------------------------------------------- our solver over a long run


def segments(start: int, end: int, days: int, lead_days: int) -> list[tuple[int, int, int]]:
    """A long run cut into segments: (where the segment's solver starts, where
    its records start to be kept, where it ends). Each after the first starts
    `lead_days` early, from DWR's initial conditions, and those days are
    dropped: the water forgets where it started within a day or two."""
    out, a = [], start
    while a < end:
        b = min(a + days * DAY, end)
        out.append((max(start, a - lead_days * DAY), a, b))
        a = b
    return out


def tail(rec, skip: int):
    """A tidefile's records from record `skip` on (`tidefile.Records`)."""
    import dataclasses

    return type(rec)(*[getattr(rec, f.name)[skip:] for f in dataclasses.fields(rec)])


def ours_in_segments(settings, run_dir: Path, days: int = 60, lead_days: int = 3) -> dict:
    """Our solver's flows for a built run folder, as `ours.run` gives them,
    but segment by segment (`segments`), each segment's records appended to
    one tidefile (`tidefile.write` keeping the records before): our solver
    keeps every step of its window until the tidefile is written, about 18 MB
    a day of the Delta, so a run of months is cut into windows that fit.
    Returns what it took; marks the folder as `ours.run` does."""
    import json
    import os
    import time

    from . import driver, inp, layout, operate, ours, output, tidefile
    from .fields import interval_s

    config = run_dir / "config.inp"
    text = config.read_text(encoding="utf-8")
    env = inp.envvars(text)
    start = ours._when(inp.expand(env["START_DATE"], env), inp.expand(env.get("START_TIME", "0000"), env))
    end = ours._when(inp.expand(env["END_DATE"], env), inp.expand(env.get("END_TIME", "0000"), env))
    cuts = segments(start, end, days, lead_days)
    if len(cuts) == 1:
        return ours.run(settings, run_dir)
    tf = output.tidefile(run_dir)
    whole, nxt = tf.with_name("ours_whole.h5"), tf.with_name("ours_whole_next.h5")
    source = ("fdmr_math::saint_venant from DWR's inputs through the DSM2 driver (fdmr_plugins.dsm2.ours, #126), "
              f"in {len(cuts)} segments of {days} days, each started {lead_days} days early (history.ours_in_segments)")
    took, t_all = [], time.time()
    try:
        for k, (s0, a, b) in enumerate(cuts):
            t = time.time()
            seg = inp.set_envvars(text, dict(zip(("START_DATE", "START_TIME"), study.dsm2_date(s0)))
                                  | dict(zip(("END_DATE", "END_TIME"), study.dsm2_date(b))))
            config.write_text(seg, encoding="utf-8")
            inputs = driver.read(run_dir / "hydro.inp")
            dt = interval_s(inputs.scalar("hydro_time_step"))
            d = driver.drive(inputs, s0, (b - s0) // dt, settings.tool)
            lay = layout.Layout.from_inputs(inputs, s0)  # the tidefile's layout, no HYDRO run (#144)
            _, _, e, pts = driver.run(d, points=True)
            rec = tidefile.from_solver(lay, d.net_op, d.run_op, e, pts, operate.pool_sizes(d.net_op, d.specs))
            del pts, e, d
            rec = tail(rec, (a - s0) // dt)
            if k == 0:
                tidefile.write(lay, whole, 0, rec, source)
            else:
                tidefile.write(whole, nxt, (a - start) // dt, rec, source, keep_before=True)
                os.replace(nxt, whole)
            del rec
            took.append(round(time.time() - t))
            print(f"  our solver, segment {k + 1} of {len(cuts)}: {took[-1]} s", flush=True)
    finally:
        config.write_text(text, encoding="utf-8")
    os.replace(whole, tf)
    made = {"model": "fdmr_math::saint_venant", "inputs": "DWR's DSM2 inputs through fdmr_plugins.dsm2.driver",
            "segments": len(cuts), "segment_days": days, "lead_days": lead_days,
            "seconds": {"segments": took, "total": round(time.time() - t_all)}}
    (run_dir / ours.MARK).write_text(json.dumps(made, indent=1), encoding="utf-8")
    return made
