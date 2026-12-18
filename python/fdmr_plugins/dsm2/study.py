"""A DSM2 run on live inputs, built from one of DWR's studies (specification 7.2).

DWR's input files are used unchanged. The run gets its own config.inp, with
the run's dates, and with each replaced DSS file (BNDRYINPUT and the like)
pointing at a fresh file in the run folder. That file holds:

- our live series, written under DWR's paths with our own version as F part;
- every other series DWR's inputs read from it, copied from DWR's file for the
  same calendar days of a reference year (DWR's average-year practice for
  inputs nobody measures live, such as island water use).

Island water use can follow a live daily total (`Depletion`): the reference
year's per-node series keep their pattern, and each day the difference
between their net depletion (uses less returns) and the live total is added
to the returns where the live day is wetter, or to the uses where it is
drier. The day's total is then the live one exactly. Where it is wetter, the
extra is rain running off, so it goes to each node in proportion to that
node's returns in the reference year's rain season (the region's
`rain_months`, with their source: required only where a region follows the
wetter days, #93), when returns are runoff; in the irrigation season they
are drainage from the farms, gathered in a few places. Where it is drier,
the extra use goes to each node in proportion to its uses over the run,
among the nodes that use water net: none to a node that returns all it
takes (#170). A source on another footing than DWR's series can give each
day's change from the reference day instead of a total (`relative`).

A run may also change how its flooded islands' openings pass water
(`reservoir_out_ratio`): for each named reservoir, every connection's outflow
coefficient becomes that ratio times its inflow coefficient. Only the run's
own copy of DWR's reservoir grid file is changed, and the main file includes
that copy instead (`with_reservoir_ratio`). In the same way a run may take
surveyed reservoirs' area against level below the tide from their surveys
(`reservoir_surveys`, `with_reservoir_tables`, #123).
"""

from __future__ import annotations

import re
import subprocess
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from . import dss, inp

DAY = 86_400


@dataclass(frozen=True)
class LiveSeries:
    path: str  # A to E parts, as "/A/B/C//E/" (F is the run's version)
    units: str  # DSS units, such as CFS or FEET
    start: int  # UTC time of the first value: one day before the run starts
    values: Sequence[float]  # every interval of the path's E part to a day after the run, in `units`


@dataclass(frozen=True)
class LiveSetting:
    """A live setting that changes now and then, such as a gate's position,
    written as an irregular series under DWR's path."""

    path: str  # A to E parts
    units: str
    points: Sequence[tuple[int, float]]  # (UTC time, value), from at or before the run's padded start


@dataclass(frozen=True)
class Depletion:
    """A live daily total of island water use (net channel depletion: water
    taken from the channels less water returned to them) for the series in
    one replaced file."""

    file: str  # the replaced setting holding the per-node series, such as DICUFILE
    use: Sequence[str]  # C parts of water taken from the channels, such as DIV-FLOW
    returns: Sequence[str]  # C parts of water returned to them, such as DRAIN-FLOW
    days: dict[int, float]  # day's start (UTC s, a midnight PST) -> net depletion, in the series' units
    add_use: str = ""  # which `use` part takes added use (default the first)
    wetter: bool = True  # follow the live total where it is below the reference (rain); False keeps the reference there
    # Months whose island returns are rain running off (the region's
    # `rain_months`, sourced there): needed only where `wetter` is True (#93).
    rain_months: Sequence[int] = ()
    # `days` hold each day's change from the reference year's same day, not a
    # total (#170): a source whose totals are on another footing than DWR's
    # series (Dayflow's channel depletion, 4,345 cfs in July 2015 against
    # DWR's 2,902) still says how much drier or wetter a day was.
    relative: bool = False

    def __post_init__(self) -> None:
        if self.wetter and not self.rain_months:
            raise ValueError("following wetter days needs the region's rain_months in [depletion] (#93)")


def adjust_depletion(series: dict[str, list[float | None]], kinds: dict[str, str], use: Sequence[str],
                     returns: Sequence[str], targets: list[float | None], add_use: str = "",
                     return_shares: dict[str, float] | None = None, wetter: bool = True,
                     relative: bool = False) -> tuple[dict[str, list[float | None]], list[float]]:
    """Per-node daily series made to total `targets` (see the module's note).
    `series`: path -> values, all the same days; `kinds`: path -> its C part.
    `return_shares`: how added returns are shared (path -> weight; by default
    each return's mean over `series`). `wetter` False: a day whose target is
    below the reference's net (wetter) is left as the reference. `relative`:
    each target is a change to the reference day's own net, not a total.
    A None target leaves the day as it is; a missing value is left missing and
    takes no share. Returns the new series and each day's change to the net
    depletion (target less reference; 0 where kept)."""
    import numpy as np

    paths = list(series)
    n = len(targets)
    arr = {p: np.array([np.nan if v is None else v for v in series[p]], dtype=float) for p in paths}
    sign = {p: (1.0 if kinds[p] in use else -1.0 if kinds[p] in returns else 0.0) for p in paths}
    ref = np.zeros(n)
    for p in paths:
        ref += sign[p] * np.nan_to_num(arr[p][:n])
    ret = [p for p in paths if kinds[p] in returns]
    tak = [p for p in paths if kinds[p] == (add_use or use[0])]

    def shares(ps: list[str]) -> dict[str, float]:
        m = {p: float(np.nanmean(arr[p])) if np.isfinite(arr[p]).any() else 0.0 for p in ps}
        m = {p: max(v, 0.0) for p, v in m.items()}
        s = sum(m.values())
        return {p: (v / s if s > 0 else 1.0 / len(ps)) for p, v in m.items()} if ps else {}

    def node(p: str) -> str:  # a path's B part, the node its island water is taken from or returned to
        parts = p.split("/")
        return parts[2] if len(parts) > 2 else p

    def net_shares(ps: list[str]) -> dict[str, float]:
        # Added use goes by each node's uses, but only to nodes that use water
        # net (their mean uses above their mean returns), as the net channel
        # depletion counts it (#170). A node that returns all it takes gets
        # none: DWR's series at Paradise Cut's braids (nodes 800-815) are 3 cfs
        # taken and 3 returned every day, and a share of 1977's added use there
        # drained those dead-end channels dry. With no node using water net, by
        # each node's uses.
        mean = {p: float(np.nanmean(arr[p])) if np.isfinite(arr[p]).any() else 0.0 for p in paths}
        net: dict[str, float] = {}
        for p in paths:
            net[node(p)] = net.get(node(p), 0.0) + sign[p] * mean[p]
        m = {p: max(mean[p], 0.0) if net[node(p)] > 0 else 0.0 for p in ps}
        s = sum(m.values())
        return {p: v / s for p, v in m.items()} if s > 0 else shares(ps)

    w_ret, w_tak = shares(ret), net_shares(tak)
    if return_shares is not None:
        s = sum(max(return_shares.get(p, 0.0), 0.0) for p in ret)
        if s > 0:
            w_ret = {p: max(return_shares.get(p, 0.0), 0.0) / s for p in ret}
    change = [0.0] * n
    for i, tgt in enumerate(targets):
        if tgt is None:
            continue
        if relative:
            tgt = ref[i] + tgt
        d = ref[i] - tgt  # > 0: the live day used less (or ran off more) than the reference
        if d > 0 and not wetter:
            continue
        live_w = {p: w for p, w in (w_ret if d > 0 else w_tak).items() if np.isfinite(arr[p][i])}
        s = sum(live_w.values())
        if s <= 0:
            continue
        for p, w in live_w.items():
            arr[p][i] += abs(d) * w / s
        change[i] = float(tgt - ref[i])
    out = {p: [None if not np.isfinite(v) else float(v) for v in arr[p]] for p in paths}
    return out, change


@dataclass(frozen=True)
class RunSettings:
    study: Path  # DWR's study folder, holding config.inp and hydro.inp
    replace: Sequence[str]  # config settings whose DSS files are written afresh
    version: str  # F part of the live series
    version_settings: Sequence[str]  # settings that hold the F part of DWR's live-type series
    reference_year: int
    tool: str  # dsstool
    hydro: str  # the hydro program
    qual: str = ""  # the qual program
    mains: Sequence[str] = ("hydro.inp",)  # the study's main files, run in order
    depletion: Depletion | None = None  # island water use following a live daily total
    # Where DSM2's programs keep their temporary files. Short: QUAL fails to
    # read a long temp_dir (27 Nov 2026). On a machine whose /tmp is memory,
    # a folder on disk (#36).
    temp_dir: str = "/tmp"
    # For each named reservoir, its connections' outflow coefficient as a
    # ratio of the inflow one (DSM2's COEF_OUT / COEF_IN); none: DWR's as given.
    reservoir_out_ratio: Mapping[str, float] = field(default_factory=dict)
    # For each named reservoir, a survey's area against level, (m NAVD88, m²),
    # rising: its RESERVOIR_VOL rows below 0 m come from it (#123); none: DWR's.
    reservoir_surveys: Mapping[str, Sequence[tuple[float, float]]] = field(default_factory=dict)
    # A forebay whose intake gates open when it runs low (`ForebayGuard`, #184); none: DWR's rules only.
    forebay_guard: ForebayGuard | None = None


@dataclass(frozen=True)
class ForebayGuard:
    """A forebay's intake gates, opened when it runs low (#184).

    DSM2 takes the water pumped out of Clifton Court Forebay from the
    measured exports and the water let in from the recorded gate
    operations, so the two need not balance: DWR names the forebay drying
    as an error of its own runs (ref:munger2025). DWR's operators set the
    intake to keep the forebay in its operating range, and DWR's newer gate
    rules size the opening from the head across the gates for the gates'
    design flow (ref:munger2025). The guard does that: when the forebay
    falls below the level at which `open_wet` of its largest area is under
    water, all of the device's gates open and their height follows the one
    that passes `design_cfs` at coefficient `coef` and the head across them;
    above the level at which `back_wet` is, DWR's own rules for the gates'
    height and count act again. The coefficient is left as DWR's rule set
    it: DSM2 sets a coefficient once, when its rule acts, so a rule issued
    again would read it at another time and change it in every run. With
    `coef` the lowest DWR's rule gives, the gates pass at least the design
    flow. Height and count follow their series, so DWR's rules on them,
    issued again, give the same values. The levels come from the run's own
    volume table: with the surveyed one (#123), the forebay's surveyed bed.
    The exports are unchanged."""

    reservoir: str
    gate: str
    device: str
    outside: tuple[int, float]  # DWR's channel and distance (ft) just outside the gates
    open_wet: float
    back_wet: float
    design_cfs: float
    coef: float  # the coefficient the opening is sized with


def forebay_guard(cfg: Mapping | None) -> ForebayGuard | None:
    """A `ForebayGuard` from its table in dsm2.toml, or none."""
    if not cfg:
        return None
    return ForebayGuard(cfg["reservoir"], cfg["gate"], cfg["device"], (int(cfg["outside"][0]), float(cfg["outside"][1])),
                        float(cfg["open_wet"]), float(cfg["back_wet"]), float(cfg["design_cfs"]), float(cfg["coef"]))


def level_at_share(rows: Sequence[tuple[float, float]], share: float) -> float:
    """The level (ft) at which a RESERVOIR_VOL table's area first reaches
    `share` of its largest, linear between rows."""
    target = share * max(a for _, a in rows)
    for (z0, a0), (z1, a1) in zip(rows, rows[1:]):
        if a1 >= target > a0:
            return z0 + (z1 - z0) * (target - a0) / (a1 - a0)
    return rows[0][0]


def guard_rules(g: ForebayGuard, z_open: float, z_back: float, count: float, width: float, sill: float,
                dwr: Sequence[tuple[str, str, str]]) -> str:
    """The guard's OPERATING_RULE table: the gates opened below z_open, and
    DWR's own rules on those settings (`dwr`: name, action, trigger) again above z_back.

    DSM2's gate flow is C n w h sqrt(2 g H) for an opening h below the
    water (n gates of width w, head H): the opening that passes Q is
    Q / (C n w sqrt(2 g H)), at most the depth over the sill outside (the
    gates then stand clear of the water). The head is held at 0.1 ft or more."""
    out = f"chan_stage(channel={g.outside[0]},dist={g.outside[1]:g})"
    res = f"res_stage(res={g.reservoir})"
    h = f"MIN2({g.design_cfs:g}/({g.coef * count * width:g}*SQRT(64.348*MAX2({out}-{res},0.1))),{out}{-sill:+g})"
    target = f"gate={g.gate},device={g.device}"
    opened = [("height", f"SET gate_height({target}) TO {h}"),
              ("count", f"SET gate_nduplicate({target}) TO {count:g}")]
    lines = ["# The forebay's intake gates opened when it runs low (fdmr, #184; fdmr_plugins.dsm2.study.ForebayGuard).",
             f"# Opened below {z_open:.3f} ft ({g.open_wet:g} of its largest area under water); DWR's own rules",
             f"# again above {z_back:.3f} ft ({g.back_wet:g}).",
             "OPERATING_RULE", "NAME ACTION TRIGGER"]
    lines += [f'fdmr_guard_open_{n} "{act}" "{res} < {z_open:.3f}"' for n, act in opened]
    lines += [f'fdmr_guard_back_{k_}  "{act}" "{res} > {z_back:.3f}"' for k_, (_, act, _) in enumerate(dwr)]
    return "\n".join(lines + ["END"]) + "\n"


GUARDED = ("gate_height", "gate_nduplicate")  # settings that follow their series (not gate_coef: set once)


def _forebay_guard(settings: RunSettings, run_dir: Path, env_dwr: dict[str, str]) -> dict:
    """The run's guard (`ForebayGuard`): its rules written to the run folder
    and added to the main file's OPERATION block; returns what it set."""
    import re

    g = settings.forebay_guard
    for main in settings.mains:
        path = run_dir / main
        text = path.read_text(encoding="utf-8")
        if not any(key == "OPERATION" for key, _, _ in inp.blocks(text)):
            continue
        rows, device, dwr = [], None, []
        targets = re.compile(rf"\b({'|'.join(GUARDED)})\s*\(\s*gate\s*=\s*{re.escape(g.gate)}\s*,\s*device\s*=\s*{re.escape(g.device)}\b",
                             re.IGNORECASE)
        for f in inp.included(path, env_dwr):
            for key, header, table in inp.blocks(f.read_text(encoding="utf-8", errors="replace")):
                up = [x.upper() for x in header]
                if key == "RESERVOIR_VOL":
                    rows += [(float(r[1]), float(r[2])) for r in table if len(r) == 3 and r[0].lower() == g.reservoir.lower()]
                elif key == "GATE_WEIR_DEVICE":
                    for r in table:
                        if len(r) == len(up) and r[0].lower() == g.gate.lower() and r[1].lower() == g.device.lower():
                            device = {c: r[up.index(c)] for c in ("NDUPLICATE", "WIDTH", "ELEV")}
                elif key == "OPERATING_RULE":
                    dwr += [tuple(r[:3]) for r in table if len(r) >= 3 and targets.search(r[1])]
        if not rows:
            raise ValueError(f"forebay guard: no RESERVOIR_VOL rows for {g.reservoir}")
        if device is None:
            raise ValueError(f"forebay guard: no GATE_WEIR_DEVICE {g.device} on gate {g.gate}")
        rows.sort()
        z_open, z_back = level_at_share(rows, g.open_wet), level_at_share(rows, g.back_wet)
        count, width, sill = float(device["NDUPLICATE"]), float(device["WIDTH"]), float(device["ELEV"])
        rules = run_dir / "forebay_guard.inp"
        rules.write_text(guard_rules(g, z_open, z_back, count, width, sill, dwr), encoding="utf-8")
        out, inside, added = [], False, False
        for line in text.splitlines():
            s = inp.strip_comment(line).strip().upper()
            if s == "OPERATION":
                inside = True
            elif inside and s == "END" and not added:
                out.append(f"{rules}    # the forebay guard (fdmr, #184)")
                inside, added = False, True
            out.append(line)
        path.write_text("\n".join(out) + "\n", encoding="utf-8")
        return {"reservoir": g.reservoir, "gate": g.gate, "open_below_ft": round(z_open, 3), "back_above_ft": round(z_back, 3),
                "open_wet": g.open_wet, "back_wet": g.back_wet, "design_cfs": g.design_cfs, "gates": count,
                "width_ft": width, "sill_ft": sill, "dwr_rules_again": [r[0] for r in dwr]}
    raise ValueError("forebay guard: no main file has an OPERATION block")


def forebay_report(tidefile: Path, guard: Mapping) -> dict:
    """How low the guarded forebay went in a run, from its tidefile: the
    lowest level (ft) and the hours below the level that opens the gates."""
    import h5py

    from .fields import interval_s

    with h5py.File(tidefile, "r") as f:
        names = [(x.decode() if isinstance(x, bytes) else str(x)).strip().lower() for x in f["hydro/geometry/reservoir_names"][:]]
        ds = f["hydro/data/reservoir height"]
        z = ds[:, names.index(guard["reservoir"].lower())].astype(float)
        dt = interval_s(ds.attrs["interval"][0])
    return {"lowest_ft": round(float(z.min()), 3),
            "hours_below_open": round(float((z < guard["open_below_ft"]).sum()) * dt / 3600, 2)}


def with_reservoir_ratio(text: str, out_ratio: Mapping[str, float]) -> tuple[str, list[dict]]:
    """A reservoir grid file with each named reservoir's connections' COEF_OUT
    set to its ratio times COEF_IN, and the rows changed. DSM2 takes the
    flow out of a reservoir as COEF_OUT sqrt(2 g dz) and the flow in as
    COEF_IN sqrt(2 g dz) (hydrolib/reservoirs.f90), so the ratio is the share
    of the inflow conductance the outflow keeps."""
    out, inside, changed = [], False, []
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        if s.upper() == "RESERVOIR_CONNECTION":
            inside = True
        elif s.upper() == "END":
            inside = False
        parts = s.split()
        if inside and len(parts) == 4 and parts[0] in out_ratio:
            name, node, cin, cout = parts
            new = round(float(cin) * out_ratio[name], 3)
            changed.append({"reservoir": name, "node": int(node), "coef_in": float(cin),
                            "coef_out_dwr": float(cout), "coef_out": new})
            line = f"{name:<22} {node:>5} {cin:>10} {new:>10g}    # COEF_OUT was {cout}: {out_ratio[name]} x COEF_IN (fdmr)"
        out.append(line)
    missing = set(out_ratio) - {c["reservoir"] for c in changed}
    if missing:
        raise ValueError(f"no connections found for reservoirs {sorted(missing)}")
    return "\n".join(out) + "\n", changed


def with_channel_values(text: str, values: Mapping[str, Mapping[str, float]]) -> tuple[str, list[dict]]:
    """A grid file with the named channels' own values (#178, fdmr_plugins.carve):
    `manning` sets MANNING, `dispersion_factor` multiplies DISPERSION (DWR's
    dispersion length, which QUAL and our transport block take per channel).
    Columns found by the table's header. Returns the text and each row changed."""
    out, cols, changed = [], None, []
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        parts = s.split()
        if s.upper() == "CHANNEL":
            cols = []
        elif cols is not None and s.upper() == "END":
            cols = None
        elif cols == [] and parts:
            cols = [p.upper() for p in parts]
        elif cols and parts and len(parts) == len(cols) and parts[cols.index("CHAN_NO")] in values:
            v = values[parts[cols.index("CHAN_NO")]]
            was = {k: parts[cols.index(c)] for k, c in (("manning", "MANNING"), ("dispersion", "DISPERSION")) if c in cols}
            if "manning" in v and "MANNING" in cols:
                parts[cols.index("MANNING")] = f"{v['manning']:g}"
            if "dispersion_factor" in v and "DISPERSION" in cols:
                parts[cols.index("DISPERSION")] = f"{float(parts[cols.index('DISPERSION')]) * v['dispersion_factor']:.6g}"
            changed.append({"channel": parts[cols.index("CHAN_NO")], "was": was,
                            "now": {k: parts[cols.index(c)] for k, c in (("manning", "MANNING"), ("dispersion", "DISPERSION")) if c in cols}})
            line = "  ".join(parts) + "    # a part's own values (#178, fdmr)"
        out.append(line)
    return "\n".join(out) + "\n", changed


def own_channel_values(settings: RunSettings, run_dir: Path, env_dwr: Mapping[str, str],
                       values: Mapping[str, Mapping[str, float]]) -> list[dict]:
    """The run's own copy of the grid file holding DWR's CHANNEL table, with
    the channels' own values (`with_channel_values`), included by HYDRO's main
    in place of DWR's (QUAL and GTM take the grid from HYDRO's tidefile; our
    solver reads HYDRO's main). A file the run has its own copy of already is
    changed in place. Returns each row changed; raises if a channel named is
    in no table."""
    changed: list[dict] = []
    p = run_dir / settings.mains[0]
    text = p.read_text(encoding="utf-8")
    for key, _, rows in inp.blocks(text):
        if key != "GRID":
            continue
        for (token,) in (r for r in rows if len(r) == 1):
            src = Path(inp.expand(token, dict(env_dwr)))
            src = src if src.is_absolute() else (settings.study / src).resolve()
            grid = src.read_text(encoding="utf-8", errors="replace")
            if not re.search(r"(?mi)^\s*CHANNEL\s*$", grid):
                continue
            new, rows_changed = with_channel_values(grid, values)
            if not rows_changed:
                continue
            changed += rows_changed
            own = src if src.parent == run_dir.resolve() else run_dir / f"own_{src.name}"
            own.write_text(new, encoding="utf-8")
            if own != src:
                text = text.replace(token, str(own), 1)
    p.write_text(text, encoding="utf-8")
    missing = sorted(set(values) - {c["channel"] for c in changed})
    if missing:
        raise ValueError(f"no CHANNEL row for channels {missing} in HYDRO's grid files")
    return changed


US_FT = 1200 / 3937  # m per US survey foot
ACRE_M2 = 4046.8726  # m² per acre (US survey)


def surveyed_table(dwr_rows: Sequence[tuple[float, float]], survey: Sequence[tuple[float, float]],
                   top_m: float = 0.0) -> list[tuple[float, float]]:
    """A reservoir's RESERVOIR_VOL rows (ft, acres) with a survey's area against
    level (m, m²) below `top_m`: DWR's own rows at and above it, where the tide
    moves; below it the survey's levels, their areas scaled to meet DWR's area
    at `top_m` (the survey misses the shallow edge a boat can't reach, taken
    to lie as the sounded water does). HYDRO integrates the rows
    trapezoidally (hydrolib/reservoir_geometry.f90), so the volume below the
    tide is then the survey's."""
    top_ft = top_m / US_FT
    zs, areas = [r[0] for r in dwr_rows], [r[1] for r in dwr_rows]
    dwr_top = _interp(top_ft, zs, areas)
    s_top = _interp(top_m, [r[0] for r in survey], [r[1] for r in survey]) if top_m < survey[-1][0] else survey[-1][1]
    scale = dwr_top / (s_top / ACRE_M2)
    rows = [(round(z / US_FT, 3), round(a / ACRE_M2 * scale, 3)) for z, a in survey if z < top_m - 0.01]
    if not any(abs(z - top_ft) < 1e-3 for z in zs):
        rows.append((round(top_ft, 3), round(dwr_top, 3)))
    rows += [(z, a) for z, a in dwr_rows if z >= top_ft - 1e-3]
    out: list[tuple[float, float]] = []
    for z, a in rows:  # HYDRO wants rising levels and areas that never shrink
        if out and z <= out[-1][0] + 1e-3:
            continue
        out.append((z, max(a, out[-1][1]) if out else a))
    if len(out) > 50:
        raise ValueError(f"{len(out)} rows: HYDRO takes at most 50 (maxreselevs)")
    return out


def _interp(x: float, xs: Sequence[float], ys: Sequence[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    for k in range(1, len(xs)):
        if x <= xs[k]:
            return ys[k - 1] + (ys[k] - ys[k - 1]) * (x - xs[k - 1]) / (xs[k] - xs[k - 1])
    return ys[-1]


def table_volume(rows: Sequence[tuple[float, float]], z_ft: float) -> float:
    """Volume, acre-ft, below a level in RESERVOIR_VOL rows, as HYDRO integrates them."""
    v = 0.0
    for (z0, a0), (z1, a1) in zip(rows, rows[1:]):
        if z_ft <= z0:
            break
        h = min(z_ft, z1) - z0
        a = a0 + (a1 - a0) * h / (z1 - z0)
        v += 0.5 * (a0 + a) * h
    return v


def with_reservoir_tables(text: str, surveys: Mapping[str, Sequence[tuple[float, float]]]) -> tuple[str, list[dict]]:
    """A reservoir grid file with each named reservoir's RESERVOIR_VOL rows
    taken from its survey (`surveyed_table`), and what changed: the volume
    below 0 and +1 m NAVD88, DWR's and the new."""
    dwr: dict[str, list[tuple[float, float]]] = {}
    inside = False
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        if s.upper() == "RESERVOIR_VOL":
            inside = True
        elif s.upper() == "END":
            inside = False
        parts = s.split()
        if inside and len(parts) == 3 and parts[0] in surveys:
            dwr.setdefault(parts[0], []).append((float(parts[1]), float(parts[2])))
    missing = set(surveys) - set(dwr)
    if missing:
        raise ValueError(f"no RESERVOIR_VOL rows found for reservoirs {sorted(missing)}")
    new = {name: surveyed_table(dwr[name], surveys[name]) for name in surveys}
    out, inside, done = [], False, set()
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        if s.upper() == "RESERVOIR_VOL":
            inside = True
        elif s.upper() == "END":
            inside = False
        parts = s.split()
        if inside and len(parts) == 3 and parts[0] in surveys:
            name = parts[0]
            if name not in done:
                done.add(name)
                out.append(f"# {name}: below 0 m NAVD88 from its survey (fdmr, #123); DWR's rows above")
                out += [f"{name:<20} {z:>10.3f} {a:>10.3f}" for z, a in new[name]]
            continue
        out.append(line)
    changed = [{"reservoir": n, "rows_dwr": len(dwr[n]), "rows": len(new[n]),
                **{f"acre_ft_below_{m}m_{w}": round(table_volume(rows, m / US_FT))
                   for m in (0, 1) for w, rows in (("dwr", dwr[n]), ("new", new[n]))}}
               for n in surveys]
    return "\n".join(out) + "\n", changed


def same_day_in(year: int, t: int) -> int:
    """The same calendar time (in Pacific Standard Time) in another year; 29 Feb maps to 28 Feb."""
    d = datetime.fromtimestamp(t - dss.PST, timezone.utc)
    day = 28 if (d.month, d.day) == (2, 29) else d.day
    return int(d.replace(year=year, day=day).timestamp()) + dss.PST


def reference_days(points: Sequence[tuple[int, float]], year: int, t0: int, days: int) -> list[tuple[int, float]]:
    """An irregular series for `days` days from t0 (a midnight, PST), copied from
    the same calendar days of `year`: the value in force at the start, then each
    reference day's changes at the same times of day."""
    out: list[tuple[int, float]] = []
    first = same_day_in(year, t0)
    before = [v for t, v in points if t <= first]
    if before:
        out.append((t0, before[-1]))
    for k in range(days):
        day = t0 + k * DAY
        ref = same_day_in(year, day)
        for t, v in points:
            if ref < t < ref + DAY or (k > 0 and t == ref):
                if not out or out[-1][1] != v:
                    out.append((day + (t - ref), v))
    return out


def replaced_name(file_token: str, env: dict[str, str], replace: Sequence[str]) -> str | None:
    """The replaced setting a FILE column names, following settings that are
    only another name for one (DWR's QUALBNDINP is just ${BNDRYINPUT})."""
    seen = set()
    while (m := inp.VAR.fullmatch(file_token.strip())) and m.group(1) not in seen:
        name = m.group(1)
        if name in replace:
            return name
        seen.add(name)
        file_token = env.get(name, "")
    return None


def monthly(points: Sequence[tuple[int, float]], end: int) -> list[tuple[int, float]]:
    """An irregular series with the value in force repeated at the start of
    every month (PST) to `end`. DSM2 reads irregular series in blocks, a month
    for most settings, and looks only at the current and previous block: a
    value set further back is not found (seen on a 120-day run, 25 Nov 2026)."""
    pts = sorted(points)
    if not pts:
        return pts
    out, i = [], 0
    d = datetime.fromtimestamp(pts[0][0] - dss.PST, timezone.utc)
    m = datetime(d.year + (d.month == 12), d.month % 12 + 1, 1, tzinfo=timezone.utc)
    while True:
        tm = int(m.timestamp()) + dss.PST
        if tm > end:
            break
        while i < len(pts) and pts[i][0] < tm:
            out.append(pts[i])
            i += 1
        if not (i < len(pts) and pts[i][0] == tm):
            out.append((tm, out[-1][1]))
        m = datetime(m.year + (m.month == 12), m.month % 12 + 1, 1, tzinfo=timezone.utc)
    out.extend(pts[i:])
    return out


def ae(path: str) -> str:
    """A path's A to E parts, without D (the block date) or F."""
    p = dss.parts(path)
    return f"/{p[0]}/{p[1]}/{p[2]}//{p[4]}/".upper()


def dsm2_date(t: int) -> tuple[str, str]:
    d = datetime.fromtimestamp(t - dss.PST, timezone.utc)
    return d.strftime("%d%b%Y").upper(), d.strftime("%H%M")


@dataclass(frozen=True)
class RunConfig:
    """A run folder's settings (`rewrite_config`)."""

    env_dwr: dict[str, str]  # DWR's settings, its input folders made absolute
    env_run: dict[str, str]  # with the run's own written over them
    files: dict[str, str]  # each replaced setting -> the run's own DSS file for it
    reservoirs: list[dict]  # reservoirs changed (`with_reservoir_ratio`, `with_reservoir_tables`)
    forebay_guard: dict | None = None  # the guard's levels and rules (`ForebayGuard`), if set


@dataclass(frozen=True)
class SeriesRef:
    """A series the run reads from a replaced file."""

    setting: str  # the replaced setting naming the file, such as BNDRYINPUT
    dwr_path: str  # its path under DWR's settings (DWR's version as F part)
    run_path: str  # under the run's (the run's version)


@dataclass(frozen=True)
class Regular:
    """A regular series from DWR's file for the reference year."""

    values: list[float | None]
    units: str
    kind: str
    t0: int  # UTC time of values[0]: the end of the year's first step
    step: int  # s


@dataclass(frozen=True)
class Irregular:
    """An irregular series from DWR's file: the reference year, and back to
    the value in force before it."""

    points: list[tuple[int, float]]
    units: str
    kind: str


@dataclass(frozen=True)
class HeldSeries:
    """An island water-use series, written once moved to the live daily totals (`apply_depletion`)."""

    out_file: str
    part: str  # its C part, such as DIV-FLOW
    values: list[float | None]  # the reference year's, on the run's days
    units: str
    kind: str
    rain_mean: float  # its mean over the reference year's rain season


def _year_start(year: int) -> int:
    """The UTC time of 1 January's midnight, PST."""
    return int(datetime(year, 1, 1, tzinfo=timezone.utc).timestamp()) + dss.PST


class ReferenceYear:
    """DWR's series for the reference year, each read once from DWR's file."""

    def __init__(self, d: dss.Dss, year: int) -> None:
        self.d, self.year = d, year
        self._irregular: dict[tuple[str, str], Irregular] = {}
        self._regular: dict[tuple[str, str], Regular] = {}

    def irregular(self, src: str, path: str) -> Irregular:
        """A setting that changes now and then: from the year before the
        reference year, or from 1980 for one changed more rarely than that."""
        key = (src, path)
        if key not in self._irregular:
            y1 = int(datetime(self.year, 12, 31, tzinfo=timezone.utc).timestamp()) + dss.PST
            y0 = _year_start(self.year - 1)
            pts, units, kind = self.d.read_irregular(src, path, y0, y1)
            if not pts or pts[0][0] > y0 + 366 * DAY:  # a rarely changed setting: look further back
                pts, units, kind = self.d.read_irregular(src, path, int(datetime(1980, 1, 1, tzinfo=timezone.utc).timestamp()), y1)
            self._irregular[key] = Irregular(pts, units, kind)
        return self._irregular[key]

    def regular(self, src: str, path: str, step: int) -> Regular:
        """A regular series over the whole reference year."""
        key = (src, path)
        if key not in self._regular:
            t0 = _year_start(self.year) + step
            vals, units, kind = self.d.read(src, path, t0, (366 * DAY) // step)
            self._regular[key] = Regular(vals, units, kind, t0, step)
        return self._regular[key]

    def same_days(self, s: Regular, t0: int, n: int) -> list[float | None]:
        """`n` steps from t0, copied from the same calendar intervals in the reference year.
        Each DSS regular value is stamped at the end of its interval `[t - step, t]`,
        so mapping the interval start `t - step` keeps `31DEC 2400` (`01JAN 00:00` PST)
        on `31DEC` of `self.year` instead of wrapping to `j = -1`."""
        out = []
        for i in range(n):
            ref_end = same_day_in(self.year, t0 + i * s.step - s.step) + s.step
            j = (ref_end - s.t0) // s.step
            out.append(s.values[j] if 0 <= j < len(s.values) else None)
        return out


def rewrite_config(settings: RunSettings, run_dir: Path, start: int, end: int) -> RunConfig:
    """The run folder's config.inp (the run's dates, folders and version, and
    a fresh file for each replaced setting) and its copies of the study's main
    files: QUAL's with HDF5 output for every channel and, with
    `reservoir_out_ratio` or `reservoir_surveys`, including the run's own
    reservoir grid file."""
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "output").mkdir(exist_ok=True)
    config_text = (settings.study / "config.inp").read_text(encoding="utf-8", errors="replace")
    env_dwr = inp.envvars(config_text)
    env_dwr = {k: str((settings.study / inp.expand(v, env_dwr)).resolve()) if k in ("DSM2INPUTDIR", "TSINPUTDIR", "STUDYDIR") else v
               for k, v in env_dwr.items()}
    sd, st = dsm2_date(start)
    ed, et = dsm2_date(end)
    files = {name: str(run_dir / f"{name.lower()}.dss") for name in settings.replace}
    new = {
        "START_DATE": sd, "START_TIME": st, "END_DATE": ed, "END_TIME": et,
        "QUAL_START_DATE": dsm2_date(start + DAY)[0], "GTM_START_DATE": dsm2_date(start + DAY)[0], "GTM_END_DATE": ed,
        "DSM2INPUTDIR": env_dwr["DSM2INPUTDIR"], "TSINPUTDIR": env_dwr["TSINPUTDIR"],
        "STUDYDIR": str(run_dir), "TEMPDIR": settings.temp_dir,
        **files,
        **{name: settings.version for name in settings.version_settings},
    }
    (run_dir / "config.inp").write_text(inp.set_envvars(config_text, new), encoding="utf-8")
    for main in settings.mains:
        text = (settings.study / main).read_text(encoding="utf-8", errors="replace")
        if main.startswith("qual"):
            text = with_hdf5_output(text, f"${{DSM2OUTPUTDIR}}/{Path(main).stem}.h5")
        (run_dir / main).write_text(text, encoding="utf-8")
    reservoirs = (_own_reservoir_grid(settings, run_dir, env_dwr)
                  if settings.reservoir_out_ratio or settings.reservoir_surveys else [])
    guard = _forebay_guard(settings, run_dir, env_dwr) if settings.forebay_guard else None
    env_run = {**env_dwr, **inp.envvars((run_dir / "config.inp").read_text(encoding="utf-8"))}
    return RunConfig(env_dwr, env_run, files, reservoirs, guard)


def _own_reservoir_grid(settings: RunSettings, run_dir: Path, env_dwr: dict[str, str]) -> list[dict]:
    """The run's own copy of the grid file holding the reservoir connections,
    with `reservoir_out_ratio` and `reservoir_surveys` applied, included by
    the run's main files in place of DWR's; returns what changed."""
    reservoirs: list[dict] = []
    copies: dict[Path, Path] = {}  # each grid file changed once, whichever main files include it
    for main in settings.mains:
        text = (run_dir / main).read_text(encoding="utf-8")
        for key, _, rows in inp.blocks(text):
            if key != "GRID":
                continue
            for (token,) in (r for r in rows if len(r) == 1):
                src = Path(inp.expand(token, env_dwr))
                src = src if src.is_absolute() else (settings.study / src).resolve()
                if src not in copies:
                    new_text = src.read_text(encoding="utf-8", errors="replace")
                    if "RESERVOIR_CONNECTION" not in new_text.upper():
                        continue
                    if settings.reservoir_out_ratio:
                        new_text, changed = with_reservoir_ratio(new_text, settings.reservoir_out_ratio)
                        reservoirs += changed
                    if settings.reservoir_surveys:
                        new_text, changed = with_reservoir_tables(new_text, settings.reservoir_surveys)
                        reservoirs += changed
                    copies[src] = run_dir / src.name
                    copies[src].write_text(new_text, encoding="utf-8")
                text = text.replace(token, str(copies[src]), 1)
        (run_dir / main).write_text(text, encoding="utf-8")
    if not reservoirs:
        raise ValueError("reservoir changes are set but no main file includes a reservoir grid file")
    return reservoirs


def series_refs(settings: RunSettings, run_dir: Path, cfg: RunConfig) -> list[SeriesRef]:
    """Every series the run's main files (and the files they include) read
    from a replaced file, each once."""
    refs, seen = [], set()
    included = [f for main in settings.mains for f in inp.included(run_dir / main, cfg.env_dwr)]
    for f in dict.fromkeys(included):
        for file_token, path in inp.series(f.read_text(encoding="utf-8", errors="replace")):
            name = replaced_name(file_token, cfg.env_dwr, settings.replace)
            if not name:
                continue
            ref = SeriesRef(name, inp.expand(path, cfg.env_dwr), inp.expand(path, cfg.env_run))
            if (cfg.files[name], ref.run_path) not in seen:
                seen.add((cfg.files[name], ref.run_path))
                refs.append(ref)
    return refs


def write_live(d: dss.Dss, out_file: str, run_path: str, live: LiveSeries | LiveSetting | None, t0: int, t1: int) -> bool:
    """Write our live series for `run_path` over [t0, t1], where we have one;
    whether it was written. A live setting is written as an irregular series
    whatever DWR's path; a live series only in place of a regular one."""
    if isinstance(live, LiveSetting):
        d.write_irregular(out_file, run_path, monthly(list(live.points), t1), live.units, "INST-VAL")
        return True
    if isinstance(live, LiveSeries) and not dss.is_irregular(run_path):
        n = (t1 - t0) // dss.interval(run_path) + 1
        if live.start != t0 or len(live.values) < n:
            raise ValueError(f"live series {live.path} does not cover the run")
        d.write(out_file, run_path, t0, list(live.values[:n]), live.units, "INST-VAL")
        return True
    return False


def fill_reference(d: dss.Dss, year: ReferenceYear, ref: SeriesRef, src: str, out_file: str, t0: int, t1: int,
                   dep: Depletion | None) -> HeldSeries | None:
    """Write `ref` over [t0, t1] from the same calendar days of the reference
    year in DWR's file `src`. An island water-use series that is to follow a
    live total is returned instead, for `apply_depletion` to write."""
    if dss.is_irregular(ref.run_path):
        # Settings that change now and then, such as gates, some many times a
        # day with the tide: each run day gets the matching reference day's
        # changes at the same times of day, after the value in force at the
        # run's start.
        s = year.irregular(src, ref.dwr_path)
        pts = reference_days(s.points, year.year, t0, (t1 - t0) // DAY + 1)
        if not pts:
            raise ValueError(f"{ref.dwr_path} in {src} has no value in force in {year.year}")
        d.write_irregular(out_file, ref.run_path, monthly(pts, t1), s.units or "UNDEF", s.kind or "INST-VAL")
        return None
    step = dss.interval(ref.run_path)
    s = year.regular(src, ref.dwr_path, step)
    out = year.same_days(s, t0, (t1 - t0) // step + 1)
    part = dss.parts(ref.run_path)[2].upper()
    if dep and ref.setting == dep.file and step == DAY and part in (*dep.use, *dep.returns):
        # The reference year's rain-season mean (value j is the day ending s.t0 + (j - 1) steps).
        wet = [v for j, v in enumerate(s.values) if v is not None
               and datetime.fromtimestamp(s.t0 + (j - 1) * step - dss.PST, timezone.utc).month in dep.rain_months]
        return HeldSeries(out_file, part, out, s.units or "UNDEF", s.kind or "INST-VAL", sum(wet) / len(wet) if wet else 0.0)
    d.write(out_file, ref.run_path, t0, out, s.units or "UNDEF", s.kind or "INST-VAL")
    return None


def apply_depletion(d: dss.Dss, dep: Depletion | None, held: dict[str, HeldSeries], t0: int) -> list[float]:
    """Write the island water-use series moved to the live daily totals
    (`adjust_depletion`); returns each day's change to the net depletion."""
    if not held or dep is None:
        return []
    # A daily value is stamped at its day's end: value i is the day from t0 + (i - 1) days.
    n_days = len(next(iter(held.values())).values)
    targets = [dep.days.get(t0 + (i - 1) * DAY) for i in range(n_days)]
    new_vals, change = adjust_depletion({p: h.values for p, h in held.items()}, {p: h.part for p, h in held.items()},
                                        dep.use, dep.returns, targets, dep.add_use,
                                        {p: h.rain_mean for p, h in held.items()}, dep.wetter, dep.relative)
    for p, h in held.items():
        d.write(h.out_file, p, t0, new_vals[p], h.units, h.kind)
    return change


def build(settings: RunSettings, run_dir: Path, start: int, end: int, live: Sequence[LiveSeries | LiveSetting]) -> dict:
    """Write a run folder for [start, end] (UTC, whole days in PST) and return a
    summary of what each replaced file holds. Every series covers a day
    either side of the run: our live one where we have it, otherwise DWR's
    for the same days of the reference year."""
    cfg = rewrite_config(settings, run_dir, start, end)
    d = dss.Dss(settings.tool)
    year = ReferenceYear(d, settings.reference_year)
    by_ae = {ae(s.path): s for s in live}
    t0, t1 = start - DAY, end + DAY
    used, filled, held = set(), [], {}
    for ref in series_refs(settings, run_dir, cfg):
        out_file = cfg.files[ref.setting]
        if write_live(d, out_file, ref.run_path, by_ae.get(ae(ref.run_path)), t0, t1):
            used.add(ae(ref.run_path))
            continue
        src = inp.expand(f"${{{ref.setting}}}", cfg.env_dwr)
        h = fill_reference(d, year, ref, src, out_file, t0, t1, settings.depletion)
        if h is not None:
            held[ref.run_path] = h
        filled.append(ref.run_path)
    change = apply_depletion(d, settings.depletion, held, t0)
    missing = sorted(set(by_ae) - used)
    if missing:
        raise ValueError(f"live series not used by the study: {missing}")
    return {"live": sorted(used), "reference_year": len(filled), "filled": filled, "files": cfg.files, "env": cfg.env_dwr,
            "reservoirs": cfg.reservoirs, "forebay_guard": cfg.forebay_guard,
            "depletion": {"series": len(held), "days": sum(1 for c in change if c != 0.0),
                          "change": change, "start": t0 - DAY}}


def with_hdf5_output(text: str, path: str, interval: str = "15min") -> str:
    """A QUAL main file that also writes every channel's concentrations to HDF5.
    DWR's salinity study writes only station output; the map needs every
    channel. Only the run's own copy is changed."""
    out, inside, done = [], False, False
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        if s.upper() == "IO_FILE":
            inside = True
        elif inside and s.split()[:2] == ["qual", "hdf5"]:
            done = True
        elif inside and s.upper() == "END":
            if not done:
                out.append(f"qual       hdf5     out              {interval}    {path}")
            inside = False
        out.append(line)
    return "\n".join(out) + "\n"


def with_tidefiles(text: str, rows: Sequence[tuple[str, str, str]]) -> str:
    """A QUAL main file reading the tidefiles `rows`, each (start, end,
    file): a start is "runtime" (the file's own) or a date such as
    01AUG2023, an end a date or "length" (the file's own end;
    fixed/process_tidefile.f90). QUAL keys the table by start and sorts it
    as text, so rows are taken in that order, not as written. Only the run's
    own copy is changed."""
    out, inside = [], False
    for line in text.splitlines():
        s = inp.strip_comment(line).strip()
        if s.upper() == "TIDEFILE":
            inside = True
            out += [line, "START_DATE    END_DATE    FILE"] + [f"{a:<13} {b:<11} {f}" for a, b, f in rows]
            continue
        if inside:
            if s.upper() == "END":
                inside = False
                out.append(line)
            continue
        out.append(line)
    if not any(inp.strip_comment(x).strip().upper() == "TIDEFILE" for x in text.splitlines()):
        raise ValueError("no TIDEFILE block to replace")
    return "\n".join(out) + "\n"


def qual_copy(run_dir: Path, folder: Path, main: str, rows: Sequence[tuple[str, str, str]], temp_dir: Path,
              end: int | None = None) -> None:
    """A copy of a finished run's QUAL setup in `folder`, to run QUAL again
    there on other tidefiles (`rows`, as `with_tidefiles` takes them), its
    output in `folder`/output (#120): the run's config.inp with STUDYDIR at
    the folder (its inputs keep their own paths), `end` (UTC) for its end if
    given, and `temp_dir` for QUAL's temporary files (kept short: QUAL fails
    on a long one), and the run's copy of `main`."""
    import re
    import shutil

    shutil.rmtree(folder, ignore_errors=True)
    (folder / "output").mkdir(parents=True)
    Path(temp_dir).mkdir(parents=True, exist_ok=True)
    new = {"STUDYDIR": str(folder), "TEMPDIR": str(temp_dir)}
    if end is not None:
        new["END_DATE"], new["END_TIME"] = dsm2_date(end)
    cfg = inp.set_envvars((run_dir / "config.inp").read_text(encoding="utf-8"), new)
    (folder / "config.inp").write_text(cfg, encoding="utf-8", newline="")
    text = with_tidefiles((run_dir / main).read_text(encoding="utf-8"), rows)
    text = re.sub(r"(?m)^(\s*temp_dir\s+)\S+", lambda m: m.group(1) + str(temp_dir), text)
    (folder / main).write_text(text, encoding="utf-8", newline="")


def _unlimited_stack() -> None:
    import resource

    resource.setrlimit(resource.RLIMIT_STACK, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))


def run(program: str, main: str, run_dir: Path, unlimited_stack: bool = False) -> float:
    """Run a DSM2 program on one of the run's main files; returns the seconds it
    took. Its screen output goes to <main>.log. Raises on failure.
    `unlimited_stack`: GTM keeps large arrays on the stack and crashes reading
    HYDRO's cross-section tables under the usual 8 MB limit (checked 26 Nov
    2026, a segmentation fault in hdf_util read_xsect_tbl)."""
    t = time.time()
    log = run_dir / f"{Path(main).stem}.log"
    with open(log, "w", encoding="utf-8") as out:
        r = subprocess.run([program, main], cwd=run_dir, stdout=out, stderr=subprocess.STDOUT,
                           preexec_fn=_unlimited_stack if unlimited_stack else None)
    if r.returncode != 0:
        raise RuntimeError(f"{Path(program).name} failed with status {r.returncode}; see {log}")
    return time.time() - t


def side_by_side(jobs: Sequence[tuple[str, str, bool]], run_dir: Path, temp_root: str) -> dict[str, float | Exception]:
    """Run DSM2 programs at once, each on its own main file: (program, main,
    unlimited_stack). Each run's temp_dir becomes a folder of its own under
    `temp_root` (kept short: QUAL fails on a long one), since they would
    otherwise share one. Returns each main's seconds, or the error it raised.
    For runs that only read what came before them (HYDRO's tidefile) and
    write files of their own (#37)."""
    import re
    from concurrent.futures import ThreadPoolExecutor

    for k, (_, main, _) in enumerate(jobs):
        t = Path(temp_root) / f"r{k}"
        t.mkdir(parents=True, exist_ok=True)
        p = run_dir / main
        p.write_text(re.sub(r"(?m)^(\s*temp_dir\s+)\S+", lambda m: m.group(1) + str(t), p.read_text(encoding="utf-8")),
                     encoding="utf-8")

    def one(job):
        program, main, big_stack = job
        try:
            return main, run(program, main, run_dir, unlimited_stack=big_stack)
        except Exception as e:  # noqa: BLE001  returned, for the caller to judge
            return main, e

    with ThreadPoolExecutor(max(1, len(jobs))) as ex:
        return dict(ex.map(one, jobs))


def run_hydro(settings: RunSettings, run_dir: Path) -> float:
    return run(settings.hydro, "hydro.inp", run_dir)


def run_qual(settings: RunSettings, run_dir: Path, main: str) -> float:
    return run(settings.qual, main, run_dir)
