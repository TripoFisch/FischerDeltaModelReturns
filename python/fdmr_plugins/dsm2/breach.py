"""A breached levee as DSM2 input tables (a what-if, #130).

An island whose levee fails fills through the breach, then exchanges water
with the channel on every tide. In DSM2's terms, as DWR itself represents
a restoration site's breached levees (Decker Island's and Tule Red's weirs
in DWR's historical inputs, `oprule_hist_restoration.inp`; ref:dwr2026dsm2input):

- the island is a reservoir (RESERVOIR, RESERVOIR_VOL: its area against
  level), starting nearly dry: a thin layer, START_DEPTH_M, over its floor
  (RESERVOIR_IC), since QUAL refuses a reservoir at zero depth;
- the breach is a gate from the reservoir to the channel's node with one
  weir device as wide as the breach, its crest at the breach's invert
  (GATE, GATE_WEIR_DEVICE), its flow coefficients nought until the breach;
- an operating rule sets them at the breach's time (OPERATING_RULE, a
  DATETIME trigger, both ways together, ramped over the given minutes),
  and they stay so;
- a breach that widens (#159) opens at its starting width, and the same
  rule ramps the weir's width (gate_width, a setting DSM2's rules may act
  on) to the full width over the given minutes, as the specification's
  breach "widens to that width over a few hours" (section 7.6);
- a breach that is shut (a hindcast's repaired levee, #158) gets a second
  rule at its closing time, setting both coefficients back to nought.

HYDRO and our own solver read these tables alike (fdmr_plugins.dsm2.driver
reads reservoirs, gates and rules as HYDRO does), so a breach runs on
either. The tables go in a file of their own in the run's folder, added to
the run's main files: the grid to every main (QUAL's grid must match the
tidefile's), the start and the rule to HYDRO's (the first main).

A breach is described in SI (m, m², UTC); DSM2's own units are written:
feet, acres, million square feet, DSM2's clock (Pacific Standard Time).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .network import ACRE, FT

PST = 8 * 3600  # s: DSM2's clock is Pacific Standard Time all year
FILE = "whatif_breach.inp"
TOP_M = 10.0  # m NAVD88: the basin's table is carried up to here, above any tide it meets (FDMR's choice)
# m: the water the island starts with. QUAL stops on a reservoir at its floor ("HAS NEGATIVE
# DEPTH", the first breach what-if, 30 Nov 2026); a layer this thin holds 0.15 m x its area,
# small beside what a breach lets in (FDMR's choice, listed with the run's assumptions).
START_DEPTH_M = 0.15


@dataclass(frozen=True)
class Breach:
    """One island's levee breached: the island's name in DSM2 (a new
    reservoir), its area against level (m NAVD88, m², rising; one row: a
    flat floor of that area), the node of the channel it opens to, the
    breach's width (m), invert (m NAVD88) and weir coefficient, when it
    opens (UTC s) and over how many minutes."""

    name: str
    levels: tuple[float, ...]
    areas: tuple[float, ...]
    node: int
    width_m: float
    invert_m: float
    coef: float
    at: int
    open_min: int = 60
    start_width_m: float | None = None  # m: the width it opens at, widening to width_m (#159); None: width_m at once
    widen_min: int = 0  # minutes over which it widens from start_width_m to width_m
    closes: int | None = None  # UTC s: when it is shut again (a repaired levee, #158); None: never

    def floor(self) -> float:
        return self.levels[0]

    def first_width(self) -> float:
        return self.width_m if self.start_width_m is None else self.start_width_m


def dsm2_time(t: int) -> str:
    """A UTC time on DSM2's clock, as its rules write it: 03JUN2004 12:00."""
    return datetime.fromtimestamp(t - PST, timezone.utc).strftime("%d%b%Y %H:%M").upper()


def tables(breaches: list[Breach]) -> tuple[str, str, str]:
    """The grid, the start and the rules, each as a DSM2 input file's text."""
    for b in breaches:
        if len(b.levels) != len(b.areas) or not b.levels:
            raise ValueError(f"{b.name}: its area against level needs as many areas as levels")
        if any(x >= y for x, y in zip(b.levels, b.levels[1:])):
            raise ValueError(f"{b.name}: its levels must rise")
        if b.invert_m < b.floor():
            raise ValueError(f"{b.name}: the breach's invert ({b.invert_m} m) is below the island's floor ({b.floor()} m)")
        if b.start_width_m is not None and not (0 < b.start_width_m <= b.width_m and b.widen_min > 0):
            raise ValueError(f"{b.name}: a widening breach starts narrower than its width ({b.start_width_m} of "
                             f"{b.width_m} m) and widens over some minutes ({b.widen_min})")
        if b.closes is not None and b.closes < b.at + 60 * max(b.open_min, b.widen_min):
            raise ValueError(f"{b.name}: it is shut before it has finished opening")
    head = "# A what-if's breached levees (fdmr_plugins.dsm2.breach, #130)\n"

    def vol_rows(b: Breach) -> list[tuple[float, float]]:
        rows = list(zip(b.levels, b.areas))
        if rows[-1][0] < TOP_M:
            rows.append((TOP_M, rows[-1][1]))  # walls above the table: the island's levees
        return rows

    grid = [head, "RESERVOIR", "NAME  AREA  BOT_ELEV"]
    grid += [f"{b.name}  {b.areas[-1] / FT**2 / 1e6:.6f}  {b.floor() / FT:.3f}" for b in breaches]
    grid += ["END", "", "RESERVOIR_VOL", "RES_NAME  ELEV  AREA"]
    grid += [f"{b.name}  {z / FT:.3f}  {a / ACRE:.3f}" for b in breaches for z, a in vol_rows(b)]
    grid += ["END", "", "GATE", "NAME  FROM_OBJ  FROM_IDENTIFIER  TO_NODE"]
    grid += [f"{b.name}_breach  reservoir  {b.name}  {b.node}" for b in breaches]
    grid += ["END", "", "GATE_WEIR_DEVICE",
             "GATE_NAME  DEVICE  NDUPLICATE  WIDTH  ELEV  HEIGHT  CF_FROM_NODE  CF_TO_NODE  DEFAULT_OP"]
    # Shut until the rule opens it: no coefficient either way.
    grid += [f"{b.name}_breach  breach  1.000  {b.first_width() / FT:.3f}  {b.invert_m / FT:.3f}  9999.000  0.0000  0.0000  gate_open"
             for b in breaches]
    grid += ["END", ""]
    start = [head, "RESERVOIR_IC", "RES_NAME  STAGE"]
    start += [f"{b.name}  {(b.floor() + START_DEPTH_M) / FT:.3f}" for b in breaches]  # nearly dry
    start += ["END", ""]
    rules = [head, "OPERATING_RULE", "NAME  ACTION  TRIGGER"]
    for b in breaches:
        # Both ways at once (WHILE): two rules on one device would wait for each other.
        acts = [f"SET gate_coef(gate={b.name}_breach,device=breach,direction={d}) TO {b.coef:g} RAMP {int(b.open_min)}MIN"
                for d in ("from_node", "to_node")]
        if b.start_width_m is not None:  # and widening, in the same rule (#159)
            acts.append(f"SET gate_width(gate={b.name}_breach,device=breach) TO {b.width_m / FT:.3f} RAMP {int(b.widen_min)}MIN")
        rules.append(f'{b.name}_breach_opens  "{" WHILE ".join(acts)}"  "DATETIME >= {dsm2_time(b.at)}"')
        if b.closes is not None:  # shut at once, as DWR's run of the 2004 flood shut it (#158)
            shut = " WHILE ".join(f"SET gate_coef(gate={b.name}_breach,device=breach,direction={d}) TO 0"
                                  for d in ("from_node", "to_node"))
            rules.append(f'{b.name}_breach_closes  "{shut}"  "DATETIME >= {dsm2_time(b.closes)}"')
    rules += ["END", ""]
    return "\n".join(grid), "\n".join(start), "\n".join(rules)


def _with_file(text: str, block: str, path: str, note: str = "a what-if's breached levees (#130)") -> str:
    """A main file's text with `path` added at the end of its `block` of
    included files (a later file outranks an earlier one), or a new block."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.split("#")[0].strip().upper() == block:
            j = next(k for k in range(i + 1, len(lines)) if lines[k].split("#")[0].strip().upper() == "END")
            return "\n".join(lines[:j] + [f"{path}    # {note}"] + lines[j:])
    return text.rstrip("\n") + f"\n\n{block}\n{path}    # {note}\nEND\n"


def add(run_dir: Path, mains: list[str], breaches: list[Breach]) -> list[dict]:
    """Add the breaches to a built run folder (fdmr_plugins.dsm2.study.build):
    the tables' files, and each main file including them. Returns what was
    added, for the run's assumptions."""
    if not breaches:
        return []
    grid, start, rules = tables(breaches)
    files = {k: run_dir / f"whatif_breach_{k}.inp" for k in ("grid", "ic", "oprule")}
    files["grid"].write_text(grid, encoding="utf-8")
    files["ic"].write_text(start, encoding="utf-8")
    files["oprule"].write_text(rules, encoding="utf-8")
    # HYDRO's main only: QUAL and GTM take the grid, the island and its gate
    # included, from HYDRO's tidefile, and refuse a GRID block of their own
    # ("Keyword/table not allowed in context ... GRID", the first breach
    # what-if, 30 Nov 2026). `mains` is kept for the callers; the rest are
    # left as they are.
    p = run_dir / mains[0]
    text = _with_file(p.read_text(encoding="utf-8"), "GRID", str(files["grid"]))
    text = _with_file(text, "INITIAL_CONDITION", str(files["ic"]))
    text = _with_file(text, "OPERATION", str(files["oprule"]))
    p.write_text(text, encoding="utf-8")
    def how(b: Breach) -> str:
        widen = (f", widening from {b.start_width_m:g} m over {b.widen_min} min" if b.start_width_m is not None else "")
        shut = (f"; shut at {datetime.fromtimestamp(b.closes, timezone.utc):%Y-%m-%dT%H:%MZ}" if b.closes is not None else "")
        return (f"from {datetime.fromtimestamp(b.at, timezone.utc):%Y-%m-%dT%H:%MZ}, opened over {b.open_min} min: "
                f"a breach {b.width_m:g} m wide to {b.invert_m:g} m NAVD88 at DSM2 node {b.node}{widen}, weir coefficient "
                f"{b.coef:g}{shut}; the island starts nearly dry, {START_DEPTH_M:g} m over its floor at {b.floor():g} m, "
                f"{b.areas[-1] / 1e6:.2f} km2")

    return [{"input": f"what-if: {b.name}'s levee breached", "how": how(b)} for b in breaches]


# Tidal pools missing from DWR's grid (#163): water that is open to the tide
# all year, such as a restored tract whose levee was opened, as DWR itself
# represents its restored sites (Decker Island, Yolo Flyway, Tule Red,
# Lindsey Slough in ref:dwr2026dsm2input): a reservoir, its area against
# level, joined to a channel's node through weirs that are always open
# (GATE_WEIR_DEVICE, DEFAULT_OP gate_open), with no rule. HYDRO and our own
# solver read them alike.
POOLS_FILE = "tidal_pools"


@dataclass(frozen=True)
class Opening:
    """A weir from a pool to a node: its width (m), crest (m NAVD88) and
    flow coefficient both ways."""

    node: int
    width_m: float
    crest_m: float
    coef: float


@dataclass(frozen=True)
class TidalPool:
    """A pool open to the tide: its name in DSM2 (a new reservoir), its area
    against level (m NAVD88, m², rising), its starting level (m NAVD88) and
    its openings."""

    name: str
    levels: tuple[float, ...]
    areas: tuple[float, ...]
    start_m: float
    openings: tuple[Opening, ...]


def pool_tables(pools: list[TidalPool]) -> tuple[str, str]:
    """The grid and the start of tidal pools, each as a DSM2 input file's text."""
    for p in pools:
        if len(p.levels) != len(p.areas) or len(p.levels) < 2:
            raise ValueError(f"{p.name}: its area against level needs two or more levels, each with an area")
        if any(x >= y for x, y in zip(p.levels, p.levels[1:])) or any(x > y for x, y in zip(p.areas, p.areas[1:])):
            raise ValueError(f"{p.name}: its levels must rise and its areas never shrink")
        if not p.openings:
            raise ValueError(f"{p.name}: a tidal pool needs an opening")
        if len(p.levels) + 1 > 50:
            raise ValueError(f"{p.name}: HYDRO takes at most 50 rows of area against level (maxreselevs)")
    head = "# Tidal pools missing from DWR's grid (fdmr_plugins.dsm2.breach, #163)\n"

    def vol_rows(p: TidalPool) -> list[tuple[float, float]]:
        rows = list(zip(p.levels, p.areas))
        if rows[-1][0] < TOP_M:
            rows.append((TOP_M, rows[-1][1]))  # walls above the table: its levees
        return rows

    grid = [head, "RESERVOIR", "NAME  AREA  BOT_ELEV"]
    grid += [f"{p.name}  {p.areas[-1] / FT**2 / 1e6:.6f}  {p.levels[0] / FT:.3f}" for p in pools]
    grid += ["END", "", "RESERVOIR_VOL", "RES_NAME  ELEV  AREA"]
    grid += [f"{p.name}  {z / FT:.3f}  {a / ACRE:.3f}" for p in pools for z, a in vol_rows(p)]
    grid += ["END", "", "GATE", "NAME  FROM_OBJ  FROM_IDENTIFIER  TO_NODE"]
    nodes = {p.name: sorted({o.node for o in p.openings}) for p in pools}
    grid += [f"{p.name}_{n}  reservoir  {p.name}  {n}" for p in pools for n in nodes[p.name]]
    grid += ["END", "", "GATE_WEIR_DEVICE",
             "GATE_NAME  DEVICE  NDUPLICATE  WIDTH  ELEV  HEIGHT  CF_FROM_NODE  CF_TO_NODE  DEFAULT_OP"]
    for p in pools:
        for k, o in enumerate(p.openings, 1):
            grid.append(f"{p.name}_{o.node}  opening{k}  1.000  {o.width_m / FT:.3f}  {o.crest_m / FT:.3f}  9999.000  "
                        f"{o.coef:.4f}  {o.coef:.4f}  gate_open")
    grid += ["END", ""]
    start = [head, "RESERVOIR_IC", "RES_NAME  STAGE"]
    start += [f"{p.name}  {max(p.start_m, p.levels[0] + START_DEPTH_M) / FT:.3f}" for p in pools]
    start += ["END", ""]
    return "\n".join(grid), "\n".join(start)


def add_pools(run_dir: Path, mains: list[str], pools: list[TidalPool]) -> list[dict]:
    """Add tidal pools to a built run folder (HYDRO's main only, as `add`
    explains). Returns what was added, for the run's assumptions."""
    if not pools:
        return []
    grid, start = pool_tables(pools)
    files = {k: run_dir / f"{POOLS_FILE}_{k}.inp" for k in ("grid", "ic")}
    files["grid"].write_text(grid, encoding="utf-8")
    files["ic"].write_text(start, encoding="utf-8")
    p = run_dir / mains[0]
    note = "tidal pools missing from DWR's grid (#163)"
    text = _with_file(p.read_text(encoding="utf-8"), "GRID", str(files["grid"]), note)
    text = _with_file(text, "INITIAL_CONDITION", str(files["ic"]), note)
    p.write_text(text, encoding="utf-8")
    return [{"input": f"tidal pool {p.name}",
             "how": f"added to DWR's grid (#163): {p.areas[-1] / 1e6:.2f} km2, floor {p.levels[0]:g} m NAVD88, open to "
                    + ", ".join(f"node {o.node} over {o.width_m:g} m at {o.crest_m:g} m" for o in p.openings)}
            for p in pools]
