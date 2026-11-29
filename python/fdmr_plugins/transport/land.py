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
  wetted back to field capacity does.

A region's land units and land types are in `regions/<id>/land.toml`, the
units' areas per node in `regions/<id>/land_units.json` (docs/contract.md,
"Land units and land types").
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

import numpy as np

WINDOW_S = 182.5 * 86_400  # six months, Rath et al.'s window (ref:rath2025salt, section 3.3)
LAWS = ("prescribed", "salt-balance", "soil-store")


class SaltBalance:
    """The `salt-balance` law for a set of land units, stepped with the network."""

    def __init__(self, units: int, dt: float) -> None:
        self.taken = np.zeros(units)  # salt taken in the window so far
        self.given = np.zeros(units)  # salt returned at the given salinity
        self.ratio = np.ones(units)  # the last whole window's ratio
        self.t = 0.0
        self.dt = dt
        self.ratios: list[np.ndarray] = []  # each window's, for the record

    def conc(self, given_conc: np.ndarray, taken_flow: np.ndarray, node_conc: np.ndarray,
             returned_flow: np.ndarray) -> np.ndarray:
        """This step's drain concentration per unit: flows in m3/s (taken and
        returned both positive), concentrations in the network's unit."""
        if self.t > 0 and int(self.t // WINDOW_S) != int((self.t - self.dt) // WINDOW_S):
            ok = (self.taken > 0) & (self.given > 0)
            self.ratio = np.where(ok, self.taken / np.where(ok, self.given, 1.0), 1.0)
            self.ratios.append(self.ratio.copy())
            self.taken[:] = 0.0
            self.given[:] = 0.0
        self.taken += np.maximum(taken_flow, 0.0) * node_conc * self.dt
        self.given += np.maximum(returned_flow, 0.0) * given_conc * self.dt
        self.t += self.dt
        return given_conc * self.ratio


class SoilStore:
    """The `soil-store` law: each land unit's root zone a well-mixed store of
    `store_m3` water, stepped with the network."""

    def __init__(self, store_m3: np.ndarray, dt: float) -> None:
        self.w = np.asarray(store_m3, dtype=float)
        self.s: np.ndarray | None = None  # salt held (store x concentration), set at the first step
        self.dt = dt
        self.taken = np.zeros(self.w.size)  # salt taken and returned over the run, for the record
        self.returned = np.zeros(self.w.size)

    def conc(self, given_conc: np.ndarray, taken_flow: np.ndarray, node_conc: np.ndarray,
             returned_flow: np.ndarray) -> np.ndarray:
        """This step's drain concentration per unit (as SaltBalance.conc): the
        store's, which then takes in the step's salt and gives up the drain's."""
        if self.s is None:
            self.s = self.w * np.asarray(given_conc, dtype=float)  # from the drain's given salinity
        r = np.maximum(returned_flow, 0.0) * self.dt
        c = self.s / np.maximum(self.w, r)  # a drain larger than its store in one step empties it, no more
        into = np.maximum(taken_flow, 0.0) * node_conc * self.dt
        self.s = np.maximum(self.s + into - r * c, 0.0)
        self.taken += into
        self.returned += r * c
        return c

    def holding_days(self, mean_returned_flow: np.ndarray) -> np.ndarray:
        """How long each unit holds its water: the store over its mean drain flow, in days."""
        q = np.asarray(mean_returned_flow, dtype=float)
        return np.where(q > 0, self.w / np.where(q > 0, q, 1.0) / 86_400.0, np.inf)


ACRE_M2 = 4046.8564224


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
