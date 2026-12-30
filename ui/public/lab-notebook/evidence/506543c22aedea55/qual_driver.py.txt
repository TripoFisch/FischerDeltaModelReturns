"""DWR's QUAL inputs and a DSM2 tidefile, translated for our own transport
block (`fdmr_plugins.transport`, #124): a driver, as `driver` is for flow.

The water comes from a tidefile in DSM2's format, HYDRO's or one written
from our own solver (`tidefile.from_solver`), read as QUAL reads it
(ref:dsm2, hdf_tidefile/hdf5_read.f90; `tidefile` lists what each record
holds):

- each channel: its ends' flows over each 5-minute interval ("channel
  flow"), and its water at each record, its mean area ("channel avg area")
  times its length;
- each reservoir: its water from its level ("reservoir height") by DWR's
  area table, integrated as HYDRO integrates it (`study.table_volume`), and
  each connection's flow over the interval ("reservoir flow", positive out);
- every flow from outside over the interval ("qext flow"), at its node or
  reservoir.

What the water carries comes from QUAL's own study file (qual_ec.inp), read
with DWR's input system as the flow driver reads HYDRO's (`driver.read`):
NODE_CONCENTRATION and RESERVOIR_CONCENTRATION give the concentration of
each named inflow (a flow from outside with none carries none, as in QUAL),
and of the water entering at a level boundary; each series is taken at each
record's time as DSM2 takes it (`operate.series_on_steps`). The run starts at
QUAL's start (run_start_date) with QUAL's starting concentration
(init_conc). Feet become metres here.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.transport import CELL_LENGTH, Network, Transport, Water

from . import driver, operate, study
from .fields import interval_s, tidefile_start
from .network import ACRE, CFS, FT, _s

NODE, RESERVOIR = 2, 3  # geometry/qext attached_obj_type
CHUNK = 2016  # records read at a time (a week of 5-minute records)


@dataclass
class Grid:
    """A tidefile's network for the transport block, with the names to read it by."""

    net: Network
    node_ids: list  # DWR's node numbers, in the block's order
    channel_ids: list
    pool_names: list
    qext_names: list
    qext_at: np.ndarray  # per external flow, the node or pool index it joins
    qext_pool: np.ndarray  # per external flow, True where it joins a pool
    vol_tables: list  # per pool, its RESERVOIR_VOL rows (ft, acres)
    lengths_ft: np.ndarray
    t0: int  # UTC time of the tidefile's record 0
    dt: int


def grid(tidefile: Path, cell_length: float = CELL_LENGTH) -> Grid:
    import h5py

    with h5py.File(tidefile, "r") as f:
        inp, geo, data = f["hydro/input"], f["hydro/geometry"], f["hydro/data"]
        ch = inp["channel"][:]
        ids: list = []
        index: dict = {}

        def node(n: int) -> int:
            if n not in index:
                index[n] = len(ids)
                ids.append(n)
            return index[n]

        up = [node(int(u)) for u in ch["upnode"]]
        down = [node(int(d)) for d in ch["downnode"]]
        pools = [_s(x).lower() for x in geo["reservoir_names"][:]]
        openings = [(pools.index(_s(r["res_name"]).lower()), node(int(r["ext_node_no"]))) for r in geo["reservoir_node_connect"][:]]
        stage = [node(int(r["ext_node_no"])) for r in geo["stage_boundaries"][:]]
        q = geo["qext"][:]
        names = [_s(r["name"]).lower() for r in q]
        is_pool = np.array([int(r["attached_obj_type"]) == RESERVOIR for r in q], dtype=bool)
        at = np.array([pools.index(_s(r["attach_obj_name"]).lower()) if p else node(int(_s(r["attach_obj_name"])))
                       for r, p in zip(q, is_pool)], dtype=int)
        vol = inp["reservoir_vol"][:]
        tables = [sorted((float(r["elev"]), float(r["area"])) for r in vol if _s(r["res_name"]).lower() == p) for p in pools]
        ds = data["channel flow"]
        t0, dt = tidefile_start(ds.attrs["start_time"][0]), int(interval_s(ds.attrs["interval"][0]))
    net = Network(len(ids), up, down, ch["length"].astype(float) * FT, ch["dispersion"].astype(float) * FT, len(pools),
                  openings, stage, cell_length)
    return Grid(net, ids, [int(c) for c in ch["chan_no"]], pools, names, at, is_pool, tables,
                ch["length"].astype(float), t0, dt)


def solver_grid(net, run, dispersion_ft: dict, qext: list, cell_length: float = CELL_LENGTH,
                gates: list | None = None) -> Grid:
    """The grid of our solver's own network (`driver.drive`, or `network.read`
    with gates operated by `operate`), as `grid` gives a tidefile's, with no
    tidefile: `dispersion_ft`, each channel's dispersion length (ft) by DWR's
    channel number (`dispersion_of`); `qext`, every external flow in
    `run.qext`'s order as (name, node ID or pool name, True if into a
    pool) (`flows_of`). Nodes include a carried river's tuple ID. Gates' own nodes merge into their junctions
    (`fdmr_plugins.transport.state.network`): the links', and with gates
    operated the gates' (`specs["gates"]` of `operate.setup`)."""
    from fdmr_plugins.transport import state

    disp = np.array([dispersion_ft[c] for c in net.channel_ids], dtype=float) * FT
    bn = [n for n, _ in run.stage]
    tnet, node_of = state.network(net, disp, bn, cell_length, gates)
    ids: list = [None] * tnet.nodes
    for i, k in enumerate(node_of):
        if ids[k] is None or isinstance(ids[k], tuple):
            ids[k] = net.node_ids[i]
    where = {n: k for k, n in enumerate(ids)}
    pools = [p.lower() for p in net.pool_names]
    names = [q[0].lower() for q in qext]
    is_pool = np.array([bool(q[2]) for q in qext], dtype=bool)
    at = np.array([pools.index(str(obj).lower()) if pool else where[obj if isinstance(obj, tuple) else int(obj)]
                   for _, obj, pool in qext], dtype=int)
    lengths_ft = np.array([c[2] for c in net.channels]) / FT
    return Grid(tnet, ids, list(net.channel_ids), pools, names, at, is_pool, [], lengths_ft, int(run.t0), int(run.dt))


def dispersion_of(inputs) -> dict:
    """Each channel's dispersion length (ft) by its number, from a DSM2 study's
    CHANNEL table (`driver.read`)."""
    return {int(r["CHAN_NO"]): float(r["DISPERSION"]) for r in inputs.rows("CHANNEL")}


def flows_of(inputs) -> list:
    """Every external flow of a DSM2 study in HYDRO's order (boundary flows,
    sources at nodes, sources into reservoirs: `driver.Driven.flow_names`), as
    `solver_grid` takes them."""
    out = [(r["NAME"].lower(), int(r["NODE"]), False) for key in ("BOUNDARY_FLOW", "SOURCE_FLOW") for r in inputs.rows(key)]
    return out + [(r["NAME"].lower(), r["RES_NAME"].lower(), True) for r in inputs.rows("SOURCE_FLOW_RESERVOIR")]


def pool_volume(tables: list, levels_ft: np.ndarray) -> np.ndarray:
    """Each pool's water, m3, at its level, by its area table as HYDRO integrates it."""
    return np.array([study.table_volume(t, float(z)) * ACRE * FT for t, z in zip(tables, levels_ft)])


@dataclass
class Sources:
    """What the inflows carry, at each record's time."""

    conc: dict  # external flow name -> concentration at each record
    boundary: dict  # node index -> concentration at each record
    names: list  # the QUAL rows read, for the record


def sources(qual_main: Path, g: Grid, times: np.ndarray, tool, variable: str = "ec") -> Sources:
    """The concentrations QUAL's study gives its inflows and level boundaries."""
    inputs = driver.read(qual_main)
    conc, boundary, names = {}, {}, []
    for key in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
        for r in inputs.rows(key):
            if r["VARIABLE"].lower() != variable:
                continue
            v = operate.series_on_steps((r["NAME"].lower(), r["FILLIN"].lower(), inputs.path(r["FILE"]), r["PATH"]), times, tool)
            name = r["NAME"].lower()
            if name in g.qext_names:
                conc[name] = np.asarray(v, dtype=float)
            elif key == "NODE_CONCENTRATION" and int(r["NODE_NO"]) in g.node_ids:
                n = g.node_ids.index(int(r["NODE_NO"]))
                if n in g.net.boundary_nodes:
                    boundary[n] = np.asarray(v, dtype=float)
            names.append(name)
    return Sources(conc, boundary, names)


def qual_start(qual_main: Path) -> tuple[int, float]:
    """QUAL's start (UTC; DSM2's dates are Pacific Standard Time) and
    starting concentration, from its study file."""
    from datetime import datetime, timezone

    from .dss import PST

    inputs = driver.read(qual_main)
    day = datetime.strptime(inputs.scalar("run_start_date"), "%d%b%Y").replace(tzinfo=timezone.utc)
    hhmm = inputs.scalar("run_start_time", "0000")
    t = int(day.timestamp()) + PST + 3600 * int(hhmm[:2]) + 60 * int(hhmm[2:])
    return t, float(inputs.scalar("init_conc", "0"))


def land_units(g: Grid) -> list[tuple[int, int, list[int]]]:
    """DWR's land units at nodes (island water use, managed wetlands): per
    node with a drain, (node index, the drain's flow column, the columns of
    what the unit takes: its diversion and seepage). DWR names them
    dicu_drain_N, dicu_div_N and dicu_seep_N."""
    col = {n: j for j, n in enumerate(g.qext_names)}
    out = []
    for j, n in enumerate(g.qext_names):
        if n.startswith("dicu_drain_") and not g.qext_pool[j]:
            unit = n[len("dicu_drain_"):]
            takes = [col[k] for k in (f"dicu_div_{unit}", f"dicu_seep_{unit}") if k in col and not g.qext_pool[col[k]]]
            if takes:
                out.append((int(g.qext_at[j]), j, takes))
    return out


def drain_names(g: Grid) -> list[str]:
    """The land drains `run` records with `drains`, in its order."""
    return [n for n in g.qext_names if n.startswith("dicu_drain_")]


@dataclass
class Joined:
    """One water up to a record, another after it: HYDRO's tidefile up to the
    shadow's window, say, and our solver's own water through it
    (`fdmr_plugins.transport.state.State`, its record 0 at record `at` of
    the first). Both on the same grid, its channels, pools' openings and
    external flows in the same order (a tidefile's, `network.read`'s)."""

    before: object  # a tidefile, a State or a Joined
    after: object
    at: int


@contextmanager
def _records(water, g: Grid):
    """A reader of records k to b - 1 of the water, in SI: end flows (the
    step's means), channel volumes, pool volumes, opening flows into the
    pools, external flows, and per flooded area (#174) its cells' water and
    its faces' flows (none from a tidefile, which has no place for them)."""
    from fdmr_plugins.transport.state import State

    if isinstance(water, Joined):
        with _records(water.before, g) as first, _records(water.after, g) as then:
            def read(k: int, b: int):
                parts = []
                if k <= water.at:
                    parts.append(first(k, min(b, water.at + 1)))
                if b > water.at + 1:
                    parts.append(then(max(k, water.at + 1) - water.at, b - water.at))
                if len(parts) == 1:
                    return parts[0]
                if any(part[5] for part in parts):
                    raise ValueError("a flooded area's cells cannot be joined onto water without them (#174)")
                return (*(np.concatenate([part[i] for part in parts]) for i in range(5)), [])
            yield read
        return
    if isinstance(water, State):
        if water.dt != g.dt or water.flow.shape[1] != len(g.channel_ids):
            raise ValueError("the water is not on this grid")
        yield lambda k, b: (water.flow[k:b], water.volume[k:b], water.pool_volume[k:b], water.opening_flow[k:b],
                            water.qext[k:b], [(v[k:b], f[k:b]) for v, f in zip(water.basin_volume, water.basin_flow)])
        return
    import h5py

    with h5py.File(water, "r") as f:
        d = f["hydro/data"]
        flow, area, height, rflow, qext = (d["channel flow"], d["channel avg area"], d["reservoir height"],
                                           d["reservoir flow"], d["qext flow"])

        def read(k: int, b: int):
            hp = height[k:b].astype(float)
            return (flow[k:b].astype(float) * CFS, area[k:b].astype(float) * (g.lengths_ft * FT ** 3)[None, :],
                    np.array([pool_volume(g.vol_tables, h) for h in hp]).reshape(b - k, -1),
                    -rflow[k:b].astype(float) * CFS,  # into the reservoir
                    qext[k:b].astype(float) * CFS, [])
        yield read


def _frozen(value):
    """Immutable, value-comparable metadata (including carried river tuple IDs)."""
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, (tuple, list)):
        return tuple(_frozen(v) for v in value)
    return value.item() if isinstance(value, np.generic) else value


def _network_configuration(net: Network) -> tuple:
    return (tuple((name, _frozen(getattr(net, name))) for name in
                  ("nodes", "pools", "up", "down", "length", "dispersion", "n", "first", "dx", "channel_of",
                   "openings", "boundary_nodes")),
            tuple((b.cells, *(_frozen(getattr(b, name)) for name in
                             ("face_a", "face_b", "bank_cell", "bank_node"))) for b in net.basins))


def _land_configuration(g: Grid, land: str, own: tuple, units: list, law,
                        scheme: str, variance: bool, concentration_unit: str, exchange: str) -> tuple:
    from fdmr_plugins.transport.land import SaltBalance, SoilStore

    return (("law", (land, tuple(sorted(set(own))))), ("concentration_unit", concentration_unit),
            ("exchange", exchange),
            ("timestep", float(g.dt)), ("scheme", scheme), ("variance", variance),
            ("grid", (_network_configuration(g.net),
                      tuple((name, _frozen(getattr(g, name))) for name in
                            ("node_ids", "channel_ids", "pool_names", "qext_names", "qext_at", "qext_pool")))),
            ("land units", _frozen(units)),
            ("window seconds", law.window_s if isinstance(law, SaltBalance) else None),
            ("store volumes", _frozen(law.w) if isinstance(law, SoilStore) else ()),
            ("source rates", _frozen(law.source) if isinstance(law, SoilStore) else ()))


def _restore_land(start: Transport, configuration: tuple, g: Grid, first: int, expected):
    from fdmr_plugins.transport.land import Restart, SaltBalance, SoilStore

    saved = getattr(start, "_land_restart", None)
    if saved is None:
        raise ValueError("a legacy transport snapshot supports only prescribed land; "
                         "stateful land needs a complete land restart from qual_driver.run")
    if not isinstance(saved, Restart) or saved.version != 2:
        raise ValueError("unsupported land restart version or payload")
    if saved.configuration != configuration:
        old = dict(saved.configuration)
        changed = [name for name, value in configuration if old.get(name) != value]
        raise ValueError(f"incompatible land restart configuration: {', '.join(changed) or 'schema'}")
    if saved.at != g.t0 + first * g.dt or not np.isfinite(saved.origin) or saved.origin > saved.at:
        raise ValueError("incompatible land restart time: start must be at the first water record")
    if _network_configuration(start.net) != _network_configuration(g.net):
        raise ValueError("incompatible land restart transport grid; remapping needs an explicit state transfer")
    if start.scheme != dict(configuration)["scheme"] or start.variance != dict(configuration)["variance"]:
        raise ValueError("incompatible land restart transport scheme/variance")
    # Python transport snapshots include channel, node, pool and flooded-cell arrays.
    # Check their support too: equal-sized but reordered physical IDs were checked above.
    arrays = [(start.v, g.net.cells), (start.c, g.net.cells), (start.cn, g.net.nodes),
              (start.vp, g.net.pools), (start.cp, g.net.pools)]
    if len(start.vb) != len(g.net.basins) or len(start.cb) != len(g.net.basins):
        raise ValueError("invalid land restart flooded-cell support")
    arrays.extend((a, b.cells) for values in (start.vb, start.cb) for a, b in zip(values, g.net.basins))
    if any(np.shape(a) != (n,) or not np.isfinite(a).all() or (np.asarray(a) < 0).any() for a, n in arrays):
        raise ValueError("invalid land restart transport inventory")
    if not np.isfinite([start.inn, start.out, start.added]).all():
        raise ValueError("invalid land restart transport counters")
    if type(saved.model) is not type(expected):
        raise ValueError("incompatible land restart model")
    if isinstance(saved.model, SaltBalance):
        saved.model.validate(len(expected.taken), float(g.dt), saved.at - saved.origin)
    elif isinstance(saved.model, SoilStore):
        saved.model.validate(expected)
        if saved.model.s is None and saved.at != saved.origin:
            raise ValueError("invalid land restart: missing soil salt inventory after advancing")
    return saved


def run(water, src: Sources, g: Grid, first: int, last: int, stations: list, conc0: float = 0.0,
        scheme: str = "tvd-van-leer", every: int = 3, progress=None, land: str = "prescribed",
        stores: dict[int, float] | None = None, drains: list | None = None,
        sources: dict[int, float] | None = None, store_start: dict[int, float] | None = None,
        fields: list | None = None, variance: bool = False, tally=None, start: Transport | None = None,
        assimilate=None, concentration_unit: str = "uS/cm", land_exchange: str = "integrated-ports"):
    """Carry the substance from record `first` to `last` of `water`, a
    tidefile (HYDRO's or our solver's) or our solver's own water
    (`fdmr_plugins.transport.state.State`, with `solver_grid`), sampling each
    station every `every` records (15 minutes) at the record's time.
    Stations: (name, channel index, distance m) or (name, "pool", pool index).
    An optional fourth item explicitly selects "legacy", "channel_cell" or
    endpoint-only "junction" for channels, or "pool_mean" for pools. Existing
    three-tuples retain their original interpolation and pool sampling.
    `land`: what the land's drains return (fdmr_plugins.transport.land):
    "prescribed", DWR's series, "salt-balance", or "soil-store" with `stores`,
    each land unit's root-zone store in m3 by the DSM2 node it drains to
    (`fdmr_plugins.transport.land.load_units`; a unit with none keeps its
    given series), and with "+" the land's own salt sources (#191,
    `fdmr_plugins.transport.land.parse_law`), whose rates by node are
    `sources` (`load_sources`, in concentration x m3/s); `store_start`, a
    soil store's concentration to start from by node (a pass before's
    `land_store_end`; the given drain's salinity where none). `drains`, a
    list: each sample's concentration in every land drain (`drain_names`),
    appended as the stations' are. `fields`, a list: each sample's (each
    channel's mean concentration, its salt over its water; each pool's), for
    `write_output`. `variance`: keep the block's variance budget
    (`Transport.channel_mixing`; its totals go in the mass check). `tally`:
    called after each record's step as tally(record, block, end flows m3/s
    (channels, 2), external flows m3/s), to count where the substance went
    (`history.Fluxes`, #169). `start`: a block to carry on from at record
    `first` in place of a new one (`fdmr_plugins.transport.assimilate.snapshot`
    of a run before, say: a forecast from a past moment). Stateful land
    requires the attached land restart made by this driver: its law, units,
    geometry, timestep, source rates, scheme and concentration unit must match,
    and its time must be record `first`. Legacy blocks remain supported for
    "prescribed" land. `store_start` initializes a new run only; it cannot
    replace a checkpoint's inventory. `concentration_unit` names the unit of
    all concentrations and land source rates (unit x m3/s); default "uS/cm"
    for QUAL EC. Callers transporting another quantity must name it explicitly.
    `land_exchange`: "integrated-ports" exchanges the actual substep-integrated
    channel withdrawals with each land store, treating all its node ports by
    their signs. "legacy-lagged" is an explicit research comparator preserving
    the former pre-step node concentration, diversion/seepage netting and
    drain-only return rule. It is not a production configuration switch.
    `assimilate`: called after each record's step, and its tally, as
    assimilate(record, block), before the record is sampled
    (`fdmr_plugins.transport.assimilate.Assimilation`, #192); what its
    analyses add is counted apart in the mass check (`assimilated`). Returns
    (record numbers sampled, (samples, stations) concentrations, the block, a
    mass check)."""
    from fdmr_plugins.transport.land import EXCHANGES, Restart, SaltBalance, SoilStore, parse_law
    from fdmr_plugins.transport.observation import sample, station

    stations = [station(point, g.net) for point in stations]
    land, own = parse_law(land)
    if land_exchange not in EXCHANGES:
        raise ValueError(f"unknown land exchange {land_exchange!r}")
    if own and sources is None:
        raise ValueError("the land's own salt needs each land unit's sources (fdmr_plugins.transport.land.load_sources)")
    if start is not None and land != "prescribed" and store_start is not None:
        raise ValueError("store_start cannot replace a land restart's saved inventory")
    if start is not None and land == "prescribed" and getattr(start, "_land_restart", None) is not None:
        raise ValueError("incompatible land restart law: cannot discard stateful land for prescribed drains")
    if land == "soil-store" and not stores:
        raise ValueError("the soil-store law needs each land unit's store (the region's land.toml and land_units.json)")
    net = g.net
    units = land_units(g) if land != "prescribed" else []
    if land == "soil-store":
        number = {j: g.qext_names[j][len("dicu_drain_"):] for _, j, _ in units}
        units = [u for u in units if number[u[1]].isdigit() and stores.get(int(number[u[1]]), 0.0) > 0]
        add = np.array([(sources or {}).get(int(number[u[1]]), 0.0) for u in units]) if own else None
        c0 = (np.array([(store_start or {}).get(int(number[u[1]]), np.nan) for u in units])
              if store_start else None)
        law = SoilStore(np.array([stores[int(number[u[1]])] for u in units]), float(g.dt), add, c0) if units else None
    else:
        law = SaltBalance(len(units), float(g.dt)) if units else None
    restart = None
    if land != "prescribed":
        if first < 0 or last < first:
            raise ValueError("stateful land needs an ordered nonnegative water-record interval")
        if not isinstance(concentration_unit, str) or not concentration_unit.strip() or not np.isfinite(g.dt) or g.dt <= 0:
            raise ValueError("stateful land needs a named concentration unit and a positive finite timestep")
        configuration = _land_configuration(g, land, own, units, law, scheme, variance, concentration_unit, land_exchange)
        if start is not None:
            restart = _restore_land(start, configuration, g, first, law)
            law = restart.model
        else:
            if isinstance(law, SoilStore):
                law.validate(law)
            restart = Restart(2, g.t0 + first * g.dt, g.t0 + first * g.dt, configuration, law)
    land_start = float(law.s.sum()) if isinstance(law, SoilStore) and law.s is not None else None
    land_counts = (np.array([law.taken.sum(), law.returned.sum(), law.added.sum()])
                   if isinstance(law, SoilStore) else None)
    u_node = np.array([u[0] for u in units], dtype=int)
    u_drain = np.array([u[1] for u in units], dtype=int)
    nq = len(g.qext_names)
    take = np.zeros((len(units), nq))  # each unit's diversion and seepage columns
    for k_u, (_, _, t) in enumerate(units):
        take[k_u, t] = 1.0
    # Each DICU-named unit owns its drain, diversion and seepage node ports.
    # Their signs, rather than names, decide direction. The actual attachment
    # node supplies concentration, even when it differs from the drain's node.
    ports = [([j] + takes) for _, j, takes in units]
    port_col = np.array([j for group in ports for j in group], dtype=int)
    port_unit = np.repeat(np.arange(len(units)), [len(group) for group in ports])
    port_node = g.qext_at[port_col]
    if len(set(port_col)) != len(port_col):
        raise ValueError("land units cannot count an external-flow port more than once")
    network_taken = network_returned = 0.0
    all_drains = np.array([j for j, n in enumerate(g.qext_names) if n.startswith("dicu_drain_")], dtype=int)
    node_q = g.qext_at[~g.qext_pool]
    pool_q = g.qext_at[g.qext_pool]
    conc = np.zeros((last + 1, nq))
    for j, name in enumerate(g.qext_names):
        if name in src.conc:
            conc[:, j] = src.conc[name][: last + 1]
    bound = np.zeros((last + 1, net.nodes))
    for n, s in src.boundary.items():
        bound[:, n] = s[: last + 1]
    with _records(water, g) as read:
        if start is None:
            _, v0, pv0, _, _, bas0 = read(first, first + 1)
            if len(bas0) != len(net.basins):
                raise ValueError("the network's flooded areas need their water cell by cell (our solver's State, #174)")
            tr = Transport(net, v0[0], pv0[0], conc0, scheme, variance=variance,
                           basin_volume=[bv[0] for bv, _ in bas0])
        else:
            tr = start
            if restart is not None:
                from fdmr_plugins.transport.state import State

                if isinstance(water, State) and water.t0 != g.t0:
                    raise ValueError("incompatible land restart water time origin")
                _, v0, pv0, _, _, bas0 = read(first, first + 1)
                cv = np.bincount(net.channel_of, tr.v, len(net.n))
                volumes = [(cv, v0[0]), (tr.vp, pv0[0])]
                if len(bas0) != len(tr.vb):
                    raise ValueError("incompatible land restart flooded water support")
                volumes.extend((v, bv[0]) for v, (bv, _) in zip(tr.vb, bas0))
                if any(np.shape(a) != np.shape(b) or not np.allclose(a, b, rtol=1e-12, atol=1e-8)
                       for a, b in volumes):
                    raise ValueError("incompatible land restart water inventory at first record")
        if restart is not None:
            tr._land_restart = restart
        m_start, inn0, out0, added0 = tr.mass(), tr.inn, tr.out, tr.added
        rec, out = [], []
        k = first + 1
        while k <= last:
            b = min(k + CHUNK, last + 1)
            fl, vol, pv, rf, qx, bas = read(k, b)
            for i in range(b - k):
                r = k + i
                cr = conc[r]
                if law is not None:
                    cr = cr.copy()
                    if isinstance(law, SoilStore) and land_start is None:
                        law.initialize(cr[u_drain])
                        land_start = float(law.s.sum())
                    if land_exchange == "legacy-lagged":
                        cr[u_drain] = law.conc(cr[u_drain], -(take @ qx[i]), tr.cn[u_node], qx[i, u_drain])
                    elif isinstance(law, SoilStore):
                        returning = np.bincount(port_unit, np.maximum(qx[i, port_col], 0.), len(units))
                        cr[port_col] = law.return_conc(cr[u_drain], returning)[port_unit]
                    else:
                        cr[port_col] *= law.begin()[port_unit]
                qn, qp = qx[i, ~g.qext_pool], qx[i, g.qext_pool]
                cn, cp = cr[~g.qext_pool], cr[g.qext_pool]
                # Inflows and outflows from outside apart, not netted at their node (#128).
                # By name: Water's fields grew (#128), and given by position the boundary's
                # concentrations went in as the nodes' outflows.
                w = Water(float(g.dt), vol[i], fl[i],
                          pool_volume=pv[i], opening_flow=rf[i],
                          node_inflow=np.bincount(node_q, np.maximum(qn, 0.0), net.nodes),
                          node_load=np.bincount(node_q, np.maximum(qn, 0.0) * cn, net.nodes),
                          pool_inflow=np.bincount(pool_q, np.maximum(qp, 0.0), net.pools),
                          pool_load=np.bincount(pool_q, np.maximum(qp, 0.0) * cp, net.pools),
                          node_outflow=np.bincount(node_q, np.maximum(-qn, 0.0), net.nodes),
                          pool_outflow=np.bincount(pool_q, np.maximum(-qp, 0.0), net.pools),
                          boundary_conc=bound[r],
                          basin_volume=[bv[i] for bv, _ in bas] or None,
                          basin_flow=[bf[i] for _, bf in bas] or None)
                tr.step(w)
                if law is not None:
                    # Same mixture and substep integration as Transport.out;
                    # never substitute the old or final node concentration.
                    taken_mass = np.bincount(port_unit,
                        np.maximum(-qx[i, port_col], 0.) * tr.node_concentration_time[port_node], len(units))
                    returned_mass = np.bincount(port_unit,
                        np.maximum(qx[i, port_col], 0.) * cr[port_col] * g.dt, len(units))
                    network_taken += float(taken_mass.sum())
                    network_returned += float(returned_mass.sum())
                    if land_exchange == "integrated-ports":
                        if isinstance(law, SoilStore):
                            law.accept(taken_mass, returned_mass)
                        else:
                            given_mass = np.bincount(port_unit,
                                np.maximum(qx[i, port_col], 0.) * conc[r, port_col] * g.dt, len(units))
                            law.accept(taken_mass, given_mass)
                if restart is not None:
                    restart.at = g.t0 + r * g.dt  # snapshot callbacks see channel and land at the same instant
                if tally is not None:
                    tally(r, tr, fl[i], qx[i])
                if assimilate is not None:
                    assimilate(r, tr)
                if (r - first) % every == 0:
                    rec.append(r)
                    out.append([sample(tr, s) for s in stations])
                    if drains is not None:
                        drains.append(cr[all_drains].copy())
                    if fields is not None:
                        salt = np.bincount(net.channel_of, tr.c * tr.v, len(net.n))
                        held = np.bincount(net.channel_of, tr.v, len(net.n))
                        fields.append((salt / np.maximum(held, 1e-9), tr.cp.copy()))
            if progress is not None:
                progress(b - 1)
            k = b
    inn, out_, added = tr.inn - inn0, tr.out - out0, tr.added - added0
    check = {"mass_start": m_start, "mass_end": tr.mass(), "in": inn, "out": out_,
             "unaccounted": tr.mass() - m_start - inn + out_ - added, "substeps_most": tr.substeps}
    if assimilate is not None or added:
        check["assimilated"] = added
    if variance:
        check.update({"mixing_scheme": float(tr.mix_scheme.sum()), "mixing_dispersion": float(tr.mix_dispersion.sum()),
                      "mixing_junctions": float(tr.mix_junction.sum())})
    if isinstance(law, SoilStore):
        taken, returned, own_added = np.array([law.taken.sum(), law.returned.sum(), law.added.sum()]) - land_counts
        held = float(law.s.sum()) if law.s is not None else None
        check.update({"land_units": len(units), "land_salt_taken": float(taken),
                      "land_salt_returned": float(returned), "land_salt_held_start": land_start,
                      "land_salt_held_end": held, "land_salt_added": float(own_added),
                      "land_salt_unaccounted": None if held is None else float(held - land_start - taken + returned - own_added),
                      # each store's concentration at the end, by node: a next pass's start (#191)
                      "land_store_end": {} if law.s is None else
                      {int(number[j]): float(s / w) for (_, j, _), s, w in zip(units, law.s, law.w)}})
        # Network in/out include these internal land transfers. Remove each
        # direction separately to form the combined channel+land control volume.
        # Analysis increments and the land's own source are independent terms.
        check.update({"land_exchange": land_exchange, "concentration_unit": concentration_unit,
                      "land_network_taken": network_taken, "land_network_returned": network_returned,
                      "land_exchange_mismatch": float(taken - network_taken + network_returned - returned),
                      "external_in_excluding_land": inn - network_returned,
                      "external_out_excluding_land": out_ - network_taken,
                      "combined_unaccounted": None if held is None else
                      float(tr.mass() + held - m_start - land_start - (inn - network_returned)
                            + (out_ - network_taken) - added - own_added)})
    return np.array(rec), np.array(out), tr, check


def stations_from(qual_main: Path, g: Grid, names: list[str] | None = None, variable: str = "ec") -> list:
    """QUAL's output stations (OUTPUT_CHANNEL, OUTPUT_RESERVOIR) as the block's:
    (name, channel index, distance m) or (name, "pool", pool index)."""
    inputs = driver.read(qual_main)
    want = None if names is None else {n.upper() for n in names}
    out = []
    for r in inputs.rows("OUTPUT_CHANNEL"):
        if r["VARIABLE"].lower() != variable or (want is not None and r["NAME"].upper() not in want):
            continue
        c = g.channel_ids.index(int(r["CHAN_NO"]))
        dist = g.lengths_ft[c] if r["DISTANCE"].lower() == "length" else float(r["DISTANCE"])
        out.append((r["NAME"].upper(), c, dist * FT))
    for r in inputs.rows("OUTPUT_RESERVOIR"):
        if r["VARIABLE"].lower() != variable or (want is not None and r["NAME"].upper() not in want):
            continue
        out.append((r["NAME"].upper(), "pool", g.pool_names.index(r["RES_NAME"].lower())))
    return out


def record_of(g: Grid, t: int) -> int:
    return (int(t) - g.t0) // g.dt


def qext_pools(g: Grid) -> np.ndarray:
    """Per external flow, the pool it goes straight into, or -1 (at a node):
    `fdmr_plugins.transport.state.from_solver`'s `qext_pool`."""
    return np.where(g.qext_pool, g.qext_at, -1)


def write_output(path: Path, t_first: int, step: int, fields: list, variable: str = "ec") -> None:
    """The block's channels and pools as QUAL writes its HDF5 output
    (study.with_hdf5_output): "output/channel avg concentration" (records,
    constituents, channels) and "output/reservoir concentration" (records,
    constituents, pools), 32-bit, with "output/constituent_names", each
    dataset's `start_time` (Pacific Standard Time, as DSM2 writes it) and
    `interval`. So whatever reads QUAL's output reads ours the same way
    (`fields.write_days`'s `qual_file`: the published `ec` and `salinity`).
    `fields`: `run`'s, one sample every `step` s from UTC time `t_first`."""
    import h5py

    from .dss import PST

    ch = np.stack([f[0] for f in fields])[:, None, :].astype(np.float32)
    pl = np.stack([f[1] for f in fields])[:, None, :].astype(np.float32)
    when = datetime.fromtimestamp(t_first - PST, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    interval = f"{step // 3600}hour" if step % 3600 == 0 else f"{step // 60}min"
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(path, "w") as f:
        out = f.create_group("output")
        out["constituent_names"] = np.array([variable.encode()], dtype="S32")
        for name, data in (("channel avg concentration", ch), ("reservoir concentration", pl)):
            ds = out.create_dataset(name, data=data)
            ds.attrs["start_time"] = np.array([when.encode()])
            ds.attrs["interval"] = np.array([interval.encode()])
        f.attrs["Data source"] = np.bytes_("fdmr_plugins.transport on the run's water (fdmr_plugins.dsm2.qual_driver)")


def on_shadow(tidefile: Path, first: int, net, run_, e: np.ndarray, points, pool_sizes: list[int] | None,
              qual_main: Path, out: Path, tool, step: int = 900, cell_length: float = CELL_LENGTH,
              scheme: str = "tvd-van-leer", assimilate=None) -> dict:
    """Our block's EC for a shadow run (fdmr_runner.shadow, #120, #172): on
    HYDRO's water in `tidefile` up to its record `first`, then on our solver's
    own (the shadow's network and run from `network.read(tidefile, first, ...)`
    with gates operated, and `operate.simulate`'s elements and points), with
    no tidefile of ours; from QUAL's start with QUAL's own inputs
    (`qual_main`, the run's qual_ec.inp). Written to `out` every `step` s as
    QUAL writes its output (`write_output`), for the published `ec` and
    `salinity` in place of QUAL's on our flows. `assimilate`: the forecast
    started from the gauges (`run`'s, #192; `fdmr_runner.assimilation.for_run`
    builds it on this grid, `grid(tidefile, cell_length)`). Returns the mass
    check, with `records` and `start` (UTC) of what was written, and each
    analysis's gauges (`assimilation`)."""
    from fdmr_plugins.transport import state

    g = grid(tidefile, cell_length)
    water = state.from_solver(net, run_, e, points, pool_sizes, qext_pools(g))
    last = first + run_.steps
    times = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
    src = sources(qual_main, g, times, tool)
    t_q, c0 = qual_start(qual_main)
    got: list = []
    rec, _, _, check = run(Joined(tidefile, water, first), src, g, record_of(g, t_q), last, [], c0,
                           scheme=scheme, every=step // g.dt, fields=got, assimilate=assimilate)
    write_output(out, g.t0 + int(rec[0]) * g.dt, step, got)
    more = {"assimilation": assimilate.log} if assimilate is not None else {}
    return {**check, "records": len(got), "start": g.t0 + int(rec[0]) * g.dt, **more}
