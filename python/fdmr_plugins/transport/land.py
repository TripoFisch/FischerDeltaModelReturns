"""Water the land takes from the channels and returns to them (#43, #124):
what the returned water carries, as blocks of their own.

A land unit (an island's farms, a managed wetland) joins the network at a
node. It takes water there (diversions, seepage), at the node's
concentration, and returns water there (drainage). Two laws for what the
returned water carries:

- `prescribed`: a given series, whatever the unit took in. DWR's Delta
  inputs give each drain a fixed seasonal cycle (ref:dwr2026dsm2input), as
  QUAL takes it. A managed wetland that diverts slough water at 10 mS/cm
  then returns it at about 1 (#43).
- `salt-balance`: the land returns the salt it takes. Rath, Hutton and Roy
  (2025, section 3.3, ref:rath2025salt) scale each drain's given salinity so
  that, over each six-month window, the salt returned equals the salt taken,
  by passes of the whole run. Here it is one pass, the run cut into
  six-month windows from its start: in each window a drain's given salinity
  is scaled by the ratio its unit reached in the window before (the salt it
  took over the salt its drain returned at the given salinity), and by 1 in
  the first. Scaling within the window itself feeds back at once (a drain
  saltier than its node makes the node saltier, which makes the drain
  saltier: seen to run away within days at the dead-end nodes, 29 Nov 2026),
  which their passes avoid by holding each pass's salinities fixed. Each
  node's unit is balanced on its own (they grouped five subregions). Both
  differences are assumptions, listed with the block.
- `soil-store` (#128): the land unit is a block of its own, carrying its
  water's salt from step to step. Its root zone holds a store of water, the
  unit's area times its land type's soil water (DETAW's available water
  times its root depth, ref:dwr_deltacd), well mixed: what the unit takes
  brings in salt at the node's concentration, what it drains carries the
  store's, and what the land evaporates leaves the salt behind. So salt
  taken in a dry summer is held and leached in the winter's drainage, over
  the store's own time (the store over the drain's flow, months on the
  Delta's islands), not a fixed window, and the salt returned equals the
  salt taken over any span the store starts and ends alike. It starts at
  the drain's given salinity. The unit's water (evapotranspiration, rain,
  leaching water, groundwater) is in the flows the region's inputs give it
  (DWR's DCD, ref:dwr_deltacd); the store holds its size, as a root zone
  wetted back to field capacity does. Optionally (#191) the land adds salt of
  its own, per land type and soil per area per year (`load_sources`:
  groundwater the land draws up, fertilizer, peat), named with the law as
  "soil-store+groundwater"; and a store can start where a run before ended.

A region's land units and land types are in `regions/<id>/land.toml`, the
units' areas per node in `regions/<id>/land_units.json` (docs/contract.md,
"Land units and land types").
"""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

WINDOW_S = 182.5 * 86_400  # six months, Rath et al.'s window (ref:rath2025salt, section 3.3)
LAWS = ("prescribed", "salt-balance", "soil-store")
EXCHANGES = ("integrated-ports", "legacy-lagged")


def _vector(value, size: int, name: str, *, positive: bool = False) -> None:
    """Reject incomplete/corrupt restart arrays before advancing either block."""
    a = np.asarray(value)
    if a.shape != (size,) or not np.isfinite(a).all() or (a <= 0 if positive else a < 0).any():
        raise ValueError(f"invalid land restart {name}: expected {size} finite {'positive' if positive else 'nonnegative'} values")


@dataclass
class Restart:
    """Driver-owned land state attached to a Transport snapshot.

    Geometry/unit/configuration metadata are immutable tuples. The law's arrays
    remain mutable while running; `assimilate.snapshot` must call `copy` so a
    forecast branch never shares them. This is in-memory restart state, like the
    Python transport snapshot, not a new persistent file format.
    """

    version: int
    at: int  # UTC seconds of the transport state
    origin: int  # original land-law start, including SaltBalance's window clock
    configuration: tuple
    model: SaltBalance | SoilStore | None

    def copy(self) -> Restart:
        import copy

        return Restart(self.version, self.at, self.origin, self.configuration, copy.deepcopy(self.model))


class SaltBalance:
    """The `salt-balance` law for a set of land units, stepped with the network."""

    def __init__(self, units: int, dt: float) -> None:
        self.taken = np.zeros(units)  # salt taken in the window so far
        self.given = np.zeros(units)  # salt returned at the given salinity
        self.ratio = np.ones(units)  # the last whole window's ratio
        self.t = 0.0
        self.dt = dt
        self.window_s = WINDOW_S
        self.ratios: list[np.ndarray] = []  # each window's, for the record

    def validate(self, units: int, dt: float, elapsed: float) -> None:
        if self.dt != dt or self.window_s != WINDOW_S or not np.isfinite(self.t) or self.t != elapsed:
            raise ValueError("incompatible land restart salt-balance timestep/window clock")
        for name in ("taken", "given", "ratio"):
            _vector(getattr(self, name), units, name)
        for ratio in self.ratios:
            _vector(ratio, units, "window ratio")

    def conc(self, given_conc: np.ndarray, taken_flow: np.ndarray, node_conc: np.ndarray,
             returned_flow: np.ndarray) -> np.ndarray:
        """This step's drain concentration per unit: flows in m3/s (taken and
        returned both positive), concentrations in the network's unit.

        Legacy convenience interface. A coupled driver uses `begin` then
        `accept` with the actual mass removed by its transport substeps.
        """
        ratio = self.begin()
        self.accept(np.maximum(taken_flow, 0.0) * node_conc * self.dt,
                    np.maximum(returned_flow, 0.0) * given_conc * self.dt)
        return given_conc * ratio

    def begin(self) -> np.ndarray:
        """Hold this interval's ratio fixed, rolling its completed window first."""
        if self.t > 0 and int(self.t // self.window_s) != int((self.t - self.dt) // self.window_s):
            ok = (self.taken > 0) & (self.given > 0)
            self.ratio = np.where(ok, self.taken / np.where(ok, self.given, 1.0), 1.0)
            self.ratios.append(self.ratio.copy())
            self.taken[:] = 0.0
            self.given[:] = 0.0
        return self.ratio

    def accept(self, taken_mass: np.ndarray, given_return_mass: np.ndarray) -> None:
        """Actual channel withdrawal; return mass at the unscaled given concentration."""
        self.taken += taken_mass
        self.given += given_return_mass
        self.t += self.dt


class SoilStore:
    """The `soil-store` law: each land unit's root zone a well-mixed store of
    `store_m3` water, stepped with the network."""

    def __init__(self, store_m3: np.ndarray, dt: float, source: np.ndarray | None = None,
                 start: np.ndarray | None = None) -> None:
        self.w = np.asarray(store_m3, dtype=float)
        self.s: np.ndarray | None = None  # salt held (store x concentration), set at the first step
        # Where each store starts: the drain's given salinity at the first step, or a concentration per
        # unit, such as where a pass before ended (#191: the Delta's stores hold their water four to
        # thirteen months, so a year's run from the given salinity has not reached its own level). NaN: given.
        self.start = None if start is None else np.asarray(start, dtype=float)
        self.dt = dt
        # The salt the land adds itself (#191), per unit, in concentration x m3 per second: its
        # land types' sources (`load_sources`) over its area. None adds nothing.
        self.source = np.zeros(self.w.size) if source is None else np.asarray(source, dtype=float)
        self.taken = np.zeros(self.w.size)  # salt taken and returned over the run, for the record
        self.returned = np.zeros(self.w.size)
        self.added = np.zeros(self.w.size)  # the land's own salt, for the record

    def validate(self, expected: SoilStore) -> None:
        if self.dt != expected.dt or not np.array_equal(self.w, expected.w) or not np.array_equal(self.source, expected.source):
            raise ValueError("incompatible land restart soil-store volume, source rate or timestep")
        n = expected.w.size
        _vector(self.w, n, "water volume", positive=True)
        for name in ("source", "taken", "returned", "added"):
            _vector(getattr(self, name), n, name)
        if self.s is not None:
            _vector(self.s, n, "salt inventory")
        elif any(np.any(getattr(self, name)) for name in ("taken", "returned", "added")):
            raise ValueError("invalid land restart: missing soil salt inventory after transfers")
        if self.start is not None:
            if self.start.shape != (n,) or np.isinf(self.start).any() or (self.start < 0).any():
                raise ValueError("invalid land restart initial soil concentration")

    def initialize(self, given_conc: np.ndarray) -> None:
        """Establish the initial inventory only at the first actual transfer.

        A zero-step checkpoint leaves this deferred, preserving the original
        first-step boundary concentration when it is eventually continued.
        """
        if self.s is None:
            c0 = np.asarray(given_conc, dtype=float)
            if self.start is not None:
                c0 = np.where(np.isnan(self.start), c0, self.start)
            self.s = self.w * c0

    def conc(self, given_conc: np.ndarray, taken_flow: np.ndarray, node_conc: np.ndarray,
             returned_flow: np.ndarray) -> np.ndarray:
        """This step's drain concentration per unit (as SaltBalance.conc): the
        store's, which then takes in the step's salt and the land's own, and
        gives up the drain's."""
        c = self.return_conc(given_conc, returned_flow)
        into = np.maximum(taken_flow, 0.0) * node_conc * self.dt
        self.accept(into, np.maximum(returned_flow, 0.0) * self.dt * c)
        return c

    def return_conc(self, given_conc: np.ndarray, returned_flow: np.ndarray) -> np.ndarray:
        """Prescribe this interval's returns from the existing inventory.

        Sum all outward ports before limiting; their combined return cannot
        remove more than the initial store. Newly received salt is available
        next interval, as in the original explicit soil-store law.
        """
        self.initialize(given_conc)
        r = np.maximum(returned_flow, 0.0) * self.dt
        return self.s / np.maximum(self.w, r)

    def accept(self, taken_mass: np.ndarray, returned_mass: np.ndarray) -> None:
        """Complete the interval with the same transfers used by the channel block."""
        into = np.asarray(taken_mass, dtype=float)
        returned = np.asarray(returned_mass, dtype=float)
        own = self.source * self.dt
        self.s = np.maximum(self.s + into + own - returned, 0.0)
        self.taken += into
        self.added += own
        self.returned += returned

    def holding_days(self, mean_returned_flow: np.ndarray) -> np.ndarray:
        """How long each unit holds its water: the store over its mean drain flow, in days."""
        q = np.asarray(mean_returned_flow, dtype=float)
        return np.where(q > 0, self.w / np.where(q > 0, q, 1.0) / 86_400.0, np.inf)


ACRE_M2 = 4046.8564224
YEAR_S = 365.25 * 86_400.0


def parse_law(spec: str) -> tuple[str, tuple[str, ...]]:
    """A land law as the experiments name it: the law, and for `soil-store`
    the land's own salt sources joined with "+" (#191), such as
    "soil-store+groundwater+peat"; "soil-store+all" takes every source the
    region's types give."""
    law, *names = spec.split("+")
    if law not in LAWS:
        raise ValueError(f"no land-return law {law!r}")
    if names and law != "soil-store":
        raise ValueError(f"only the soil-store law takes the land's own salt ({spec!r})")
    return law, tuple(names)


def _rate(src: dict, soil: str, tds_per_ec: float | None) -> float:
    """One salt source's rate on one soil, in concentration x m of water per
    second (uS/cm x m3 per m2 per s): a `rate` per area per year, or the
    `water` that brings it (m per year) times its `conc`."""
    def ec(v: dict) -> float:
        if v["unit"] in ("uS/cm", "uS/cm m/yr"):
            return v["value"]
        if v["unit"] in ("mg/L", "g/m2/yr"):  # dissolved salt by mass, as conductance
            if not tds_per_ec:
                raise ValueError("a salt source by mass needs the region's [salt] tds_per_ec")
            return v["value"] / tds_per_ec
        raise ValueError(f"a salt source in {v['unit']!r}")

    if "rate" in src:
        v = src["rate"].get(soil)
        return 0.0 if v is None else ec(v) / YEAR_S
    w, c = src["water"].get(soil), src["conc"].get(soil)
    if w is None or c is None:
        return 0.0
    if w["unit"] != "m/yr":
        raise ValueError(f"a source's water in {w['unit']!r}, not m/yr")
    return w["value"] * ec(c) / YEAR_S


def source_rates(region_dir: Path) -> dict[str, dict[str, dict[str, float]]]:
    """The salt each land type adds itself (`land.toml`, its `salt_source`
    tables, #191): {type: {source: {soil: uS/cm x m3 per m2 per s}}}."""
    p = Path(region_dir) / "land.toml"
    if not p.exists():
        return {}
    doc = tomllib.loads(p.read_text(encoding="utf-8"))
    k = doc.get("salt", {}).get("tds_per_ec")
    tds_per_ec = k["value"] if k else None
    out: dict = {}
    for t in doc.get("land_type", []):
        soils = set(t["available_water"]) & set(t["root_depth"])
        out[t["type"]] = {name: {soil: _rate(src, soil, tds_per_ec) for soil in soils}
                          for name, src in t.get("salt_source", {}).items()}
    return out


def load_sources(region_dir: Path, names: tuple[str, ...] | list[str]) -> dict[int, float]:
    """Each land unit's own salt, in concentration x m3 per second, by the node
    it drains to: its area of each land type and soil times the type's
    sources named (all of them for "all"). A source a type does not give adds
    nothing there; a name no type gives is an error."""
    rates = source_rates(region_dir)
    given = {n for by in rates.values() for n in by}
    want = given if "all" in names else set(names)
    if want - given:
        raise ValueError(f"no land type gives the salt source(s) {sorted(want - given)}")
    p = Path(region_dir) / "land_units.json"
    if not want or not p.exists():
        return {}
    out: dict[int, float] = {}
    for node, by_type in json.loads(p.read_text(encoding="utf-8"))["units"].items():
        out[int(node)] = sum(m2 * rates.get(t, {}).get(n, {}).get(soil, 0.0)
                             for t, soils in by_type.items() for soil, m2 in soils.items() for n in want)
    return out


def load_types(region_dir: Path) -> dict[str, dict]:
    """The region's land types (`land.toml`), by name, each with its soil
    water store depth in m per soil ("lowland", "upland"): available water
    times root depth."""
    p = Path(region_dir) / "land.toml"
    if not p.exists():
        return {}
    out = {}
    for t in tomllib.loads(p.read_text(encoding="utf-8")).get("land_type", []):
        aw, rd = t["available_water"], t["root_depth"]
        out[t["type"]] = {soil: aw[soil]["value"] * rd[soil]["value"] for soil in aw if soil in rd}
    return out


def load_units(region_dir: Path) -> dict[int, float]:
    """Each land unit's store in m3, by the node it drains to: its area of
    each land type and soil (`land_units.json`) times that type's store depth."""
    types = load_types(region_dir)
    p = Path(region_dir) / "land_units.json"
    if not types or not p.exists():
        return {}
    out: dict[int, float] = {}
    for node, by_type in json.loads(p.read_text(encoding="utf-8"))["units"].items():
        out[int(node)] = sum(m2 * types[t][soil] for t, soils in by_type.items() for soil, m2 in soils.items())
    return out
