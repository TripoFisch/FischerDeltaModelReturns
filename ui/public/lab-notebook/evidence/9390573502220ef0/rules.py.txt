"""Gate rules for the open-data network driver (#23): each gate's devices and
how they are set before each step, from its published operating rule.

A gate's settings, as the solver takes them (fdmr_math::saint_venant::Gate):
whether the structure stands (1) or is taken out (0, its two sides one
water), then eight numbers per device: width, crest (or sill) level, opening
height, count, the flow coefficients from -> to and to -> from, and the
operating fractions from -> to and to -> from. A gate's `from` is the side it
holds water on (the river's or the basin's), `to` the sea's.

Rules, each named by a gate's `rule` in the network's file:

- **lph84-kier** (a discharge sluice run by a river's discharge): an ebb
  device passing water only out (from -> to), its opening area the
  programme's curve at the river's discharge over a lagged window
  (`discharge`, `lag_h`: the mean between those hours before), and a flood
  device passing water only in (to -> from), its opening the flood table's
  (`flood_area`, rows of [the discharge from which, area]). The area is set as
  an opening under the gate, over the gate's whole width, from its sill:
  height = area / width. The devices only pass water when the head is their
  way, so the "only while the sea is lower" of a discharge programme is the
  device law itself. With a `salt_limit` (#195): the flood table's areas are
  maxima, and the flood device is shut while the carried substance at any
  of the limit's points (`at`, places) is at or above its `chloride`; the
  driver sets `observed`, the highest there a step before. Without salt
  carried (a run of levels alone), the table's areas are taken whole.
- **close-at-level** (a storm-surge barrier): taken out (open, no structure)
  until the water at any of its stations reaches its closing level
  (`close_at`); then standing and shut until the sea side falls below the
  river side.
"""

from __future__ import annotations

import numpy as np

WEIR = 0  # rectangular weir or submerged-orifice device shape in fdmr_math::saint_venant::Gate (FDMR's choice)
PIPE = 1  # circular pipe culvert device shape in fdmr_math::saint_venant::Gate (FDMR's choice)


def make(cfg: dict, series, times: np.ndarray):
    kind = cfg["rule"]
    if kind == "lph84-kier":
        return DischargeSluice(cfg, series, times)
    if kind == "close-at-level":
        return SurgeBarrier(cfg)
    if kind == "target-level-sluice":
        return TargetLevelSluice(cfg)
    if kind == "one-way-culvert":
        return OneWayCulvert(cfg)
    if kind == "dated-culvert":
        return DatedCulvert(cfg)
    raise ValueError(f"gate {cfg['id']}: no rule {kind!r}")


def _device(width: float, sill: float, height: float, coef: float, op_to: float, op_from: float) -> list[float]:
    return [width, sill, height, 1.0, coef, coef, op_to, op_from]


def _device_n(width: float, sill: float, height: float, count: float, coef: float, op_to: float, op_from: float) -> list[float]:
    return [width, sill, height, count, coef, coef, op_to, op_from]


class DischargeSluice:
    def __init__(self, cfg: dict, series, times: np.ndarray):
        self.cfg = cfg
        src = cfg["discharge"]
        lag0, lag1 = (h * 3600 for h in src.get("lag_h", [0, 0]))
        rows = series(src["source"], src["site"], "discharge", int(times[0]) - int(lag1) - 86_400, int(times[-1]) + 3600)
        if not rows:
            raise ValueError(f"gate {cfg['id']}: no discharge at {src['site']}")
        if rows[-1][0] < times[-1]:  # past the last reading (a forecast run), the last reading held
            rows = [*rows, (int(times[-1]), rows[-1][1])]
        t = np.array([r[0] for r in rows], dtype=float)
        q = np.array([r[1] for r in rows], dtype=float)
        # The mean discharge between lag1 and lag0 before each step's time.
        cum = np.concatenate([[0.0], np.cumsum(0.5 * (q[1:] + q[:-1]) * np.diff(t))])
        a, b = times - lag1, times - lag0
        span = np.maximum(b - a, 1.0)
        mean = (np.interp(b, t, cum) - np.interp(a, t, cum)) / span if lag1 > lag0 else np.interp(times, t, q)
        self.times, self.q = times, mean
        self.ebb = np.array(cfg["ebb_area"], dtype=float)
        self.flood = sorted(cfg.get("flood_area", []))
        self.limit = float(cfg["salt_limit"]["chloride"]) if "salt_limit" in cfg else None
        self.observed: float | None = None  # the substance at the limit's points a step before, set by the driver
        self.flood_steps = 0  # steps the flood device was set open
        self.held_steps = 0  # steps it was shut by the salt limit

    def areas(self, t: float) -> tuple[float, float, float]:
        """The river's discharge that sets the openings, and the ebb and flood areas, m2."""
        q = float(np.interp(t, self.times, self.q))
        ebb = 0.0 if q < self.ebb[0, 0] else float(np.interp(q, self.ebb[:, 0], self.ebb[:, 1]))
        flood = 0.0
        for q_from, area in self.flood:
            if q >= q_from:
                flood = float(area)
        return q, ebb, flood

    def devices(self) -> list[tuple]:
        c = self.cfg
        return [(WEIR, c["width_m"], c["sill"], 0.0, 1.0, c["coef"], c["coef"], 1.0, 0.0),
                (WEIR, c["width_m"], c["sill"], 0.0, 1.0, c["coef"], c["coef"], 0.0, 1.0)]

    def settings(self, t: float, node_z, levels: dict, gate) -> list[float]:
        _, ebb, flood = self.areas(t)
        if flood > 0 and self.limit is not None and self.observed is not None and self.observed >= self.limit:
            flood = 0.0
            self.held_steps += 1
        elif flood > 0:
            self.flood_steps += 1
        c = self.cfg
        w = c["width_m"]
        return [1.0, *_device(w, c["sill"], ebb / w, c["coef"], 1.0 if ebb > 0 else 0.0, 0.0),
                *_device(w, c["sill"], flood / w, c["coef"], 0.0, 1.0 if flood > 0 else 0.0)]


class SurgeBarrier:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.shut = False
        self.closings = 0
        self.sink_duration_s = max(0.0, float(cfg.get("sink_duration_s", 0.0)))
        self.sink_start_level_m = float(cfg.get("sink_start_level_m", 2.5))
        self.min_shut_s = max(0.0, float(cfg.get("min_shut_s", 0.0)))
        self.reopen_margin_m = float(cfg.get("reopen_margin_m", 0.0))
        self.open_standing = bool(cfg.get("open_standing", False))
        self.open_coef = float(cfg.get("open_coef", cfg["coef"]))
        self.open_height_m = float(cfg.get("open_height_m", 100.0))
        self.shut_since_t: float | None = None
        # Optional issued peak notices, in UTC seconds. A notice is usable
        # only after issue, within the configured lead, and through its peak.
        self.warnings = []
        for w in cfg.get("peak_warnings", []):
            issued, peak, level = (float(w[k]) for k in ("issued_s","peak_s","level_m"))
            lead, threshold = float(cfg["warning_lead_s"]), float(cfg["warning_level_m"])
            if not np.isfinite([issued,peak,level,lead,threshold]).all() or issued > peak or lead < 0:
                raise ValueError("invalid peak warning")
            if level >= threshold:
                self.warnings.append((max(issued, peak-lead), peak))

    def devices(self) -> list[tuple]:
        c = self.cfg
        return [(WEIR, c["width_m"], c["sill"], 100.0, 1.0, c["coef"], c["coef"], 1.0, 1.0)]

    def settings(self, t: float, node_z, levels: dict, gate) -> list[float]:
        c = self.cfg
        warned = any(start <= t <= peak for start, peak in self.warnings)
        if not self.shut and (warned or any(levels.get(x["station"], -1e9) >= x["level"] for x in c["close_at"])):
            self.shut = True
            self.closings += 1
            self.shut_since_t = float(t)
        elif self.shut and not warned:
            held_s = 0.0 if self.shut_since_t is None else max(0.0, float(t) - self.shut_since_t)
            if held_s >= self.min_shut_s and node_z[gate.to_node] < node_z[gate.from_node] - self.reopen_margin_m:
                self.shut = False
                self.shut_since_t = None
        if not self.shut:
            if self.open_standing:
                return [1.0, *_device(c["width_m"], c["sill"], self.open_height_m, self.open_coef, 1.0, 1.0)]
            return [0.0, *_device(c["width_m"], c["sill"], 100.0, c["coef"], 1.0, 1.0)]
        if self.sink_duration_s > 0.0 and self.shut_since_t is not None:
            elapsed = max(0.0, float(t) - self.shut_since_t)
            if elapsed < self.sink_duration_s:
                frac_open = max(0.0, 1.0 - elapsed / self.sink_duration_s)
                full_h = max(0.5, self.sink_start_level_m - float(c["sill"]))
                h_open = frac_open * full_h
                op = 1.0 if h_open > 1e-4 else 0.0
                return [1.0, *_device(c["width_m"], c["sill"], h_open, c["coef"], op, op)]
        return [1.0, *_device(c["width_m"], c["sill"], 100.0, c["coef"], 0.0, 0.0)]


class TargetLevelSluice:
    """A gravity discharge sluice maintaining a basin's target water level.

    Opens its one-way ebb device (`from -> to`) smoothly over `band_m` whenever
    the basin side (`from`) stands above its target level (`target_level`, or
    seasonal `winter_level` Oct-Mar / `summer_level` Apr-Sep). Because `op_from`
    is zero on the ebb device, the device law itself passes water only while the
    receiving water (`to`) stands lower than the basin (`from`), locking out
    automatically during high tides and storm surges. An optional list of
    `fault_windows` (`start_s`, `end_s`, `flood_area_m2`) opens the reverse flood
    device during a historical gate malfunction or lock-outage test.
    """

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.band_m = max(float(cfg.get("band_m", 0.08)), 0.01)
        self.max_height_m = float(cfg.get("max_height_m", max(0.5, -float(cfg["sill"]) + 1.0)))
        self.faults = [
            (float(w["start_s"]), float(w["end_s"]), float(w["flood_area_m2"]))
            for w in cfg.get("fault_windows", [])
        ]

    def target_at(self, t: float) -> float:
        c = self.cfg
        if "target_level" in c:
            return float(c["target_level"])
        import time as _time

        month = _time.gmtime(t).tm_mon
        if 4 <= month <= 9:
            return float(c["summer_level"])
        return float(c["winter_level"])

    def devices(self) -> list[tuple]:
        c = self.cfg
        return [
            (WEIR, c["width_m"], c["sill"], 0.0, 1.0, c["coef"], c["coef"], 1.0, 0.0),
            (WEIR, c["width_m"], c["sill"], 0.0, 1.0, c["coef"], c["coef"], 0.0, 1.0),
        ]

    def settings(self, t: float, node_z, levels: dict, gate) -> list[float]:
        c = self.cfg
        w = float(c["width_m"])
        z_in = float(node_z[gate.from_node])
        target = self.target_at(t)
        frac = min(1.0, max(0.0, (z_in - target) / self.band_m))
        h_ebb = frac * self.max_height_m
        flood_area = 0.0
        for t0, t1, area_m2 in self.faults:
            if t0 <= t <= t1:
                flood_area = max(flood_area, area_m2)
        h_flood = flood_area / w if w > 0 else 0.0
        return [
            1.0,
            *_device(w, c["sill"], h_ebb, c["coef"], 1.0 if h_ebb > 1e-4 else 0.0, 0.0),
            *_device(w, c["sill"], h_flood, c["coef"], 0.0, 1.0 if h_flood > 1e-4 else 0.0),
        ]


class OneWayCulvert:
    """A passive flap-gated or tide-gated culvert passing water only `from -> to`."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.height = float(cfg.get("height_m", max(0.5, -float(cfg["sill"]) + 1.0)))

    def devices(self) -> list[tuple]:
        c = self.cfg
        return [(WEIR, c["width_m"], c["sill"], self.height, 1.0, c["coef"], c["coef"], 1.0, 0.0)]

    def settings(self, t: float, node_z, levels: dict, gate) -> list[float]:
        c = self.cfg
        open_now = float(node_z[gate.from_node]) > float(node_z[gate.to_node])
        return [1.0, *_device(float(c["width_m"]), float(c["sill"]), self.height, float(c["coef"]), 1.0 if open_now else 0.0, 0.0)]


class DatedCulvert:
    """A two-way culvert/bridge crossing with dated eras, closure windows, and optional road overtopping.

    Stands in the channel (`1.0`) whenever open or closed so its hydraulic opening
    (`WEIR` bridge/box throat or `PIPE` circular culvert barrels, plus an optional
    roadway embankment overtopping `WEIR` above `overtop_sill`) meters the flow
    rather than removing the structure.
    """

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.shape = PIPE if str(cfg.get("shape", "weir")).lower() == "pipe" else WEIR
        self.count = float(cfg.get("count", 1.0))
        self.height = 0.0 if self.shape == PIPE else float(cfg.get("height_m", max(1.0, -float(cfg["sill"]) + 2.0)))
        self.closed = [(float(w["start_s"]), float(w["end_s"])) for w in cfg.get("closed_windows", [])]
        # An explicit opening calendar denotes a normally closed structure.
        # An empty calendar is deliberately different from an absent calendar.
        self.openings = None
        if "open_windows" in cfg:
            self.openings = sorted((float(w["start_s"]), float(w["end_s"]), float(w.get("fraction", 1)))
                                   for w in cfg["open_windows"])
            last = -np.inf
            for a, b, fraction in self.openings:
                if not (np.isfinite([a, b, fraction]).all() and last <= a < b and 0 < fraction <= 1):
                    raise ValueError("expected disjoint finite open_windows with fractions in (0, 1]")
                last = b
        self.has_pre_pipe = float(cfg.get("pipe_count", 0.0)) > 0.0 and "pipe_until_s" in cfg
        self.pipe_until_s = float(cfg.get("pipe_until_s", -1e18))
        self.pipe_radius_m = float(cfg.get("pipe_radius_m", 0.9144))
        self.pipe_sill = float(cfg.get("pipe_sill", cfg["sill"]))
        self.pipe_count = float(cfg.get("pipe_count", 0.0))
        self.pipe_coef = float(cfg.get("pipe_coef", 0.62))
        self.has_overtop = float(cfg.get("overtop_width_m", 0.0)) > 0.0 and "overtop_sill" in cfg
        self.overtop_width_m = float(cfg.get("overtop_width_m", 0.0))
        self.overtop_sill = float(cfg.get("overtop_sill", 10.0))
        self.overtop_height_m = float(cfg.get("overtop_height_m", 5.0))
        self.overtop_coef = float(cfg.get("overtop_coef", 0.55))
        self.overtop_when_closed = bool(cfg.get("overtop_when_closed", False))

    def devices(self) -> list[tuple]:
        c = self.cfg
        devs = [(self.shape, float(c["width_m"]), float(c["sill"]), self.height, self.count, float(c["coef"]), float(c["coef"]), 1.0, 1.0)]
        if self.has_pre_pipe:
            devs.append((PIPE, self.pipe_radius_m, self.pipe_sill, 0.0, self.pipe_count, self.pipe_coef, self.pipe_coef, 0.0, 0.0))
        if self.has_overtop:
            devs.append((WEIR, self.overtop_width_m, self.overtop_sill, self.overtop_height_m, 1.0, self.overtop_coef, self.overtop_coef, 0.0, 0.0))
        return devs

    def settings(self, t: float, node_z, levels: dict, gate) -> list[float]:
        c = self.cfg
        is_closed = any(t0 <= t <= t1 for t0, t1 in self.closed)
        fraction = 1.0
        if self.openings is not None:
            fraction = next((v for a, b, v in self.openings if a <= t < b), 0.0)
            is_closed = is_closed or fraction == 0
        use_pre_pipe = (not is_closed) and self.has_pre_pipe and (float(t) < self.pipe_until_s)
        main_op = 0.0 if (is_closed or use_pre_pipe) else fraction
        out = [1.0, *_device_n(float(c["width_m"]), float(c["sill"]), self.height, self.count, float(c["coef"]), main_op, main_op)]
        if self.has_pre_pipe:
            pipe_op = fraction if use_pre_pipe else 0.0
            out.extend(_device_n(self.pipe_radius_m, self.pipe_sill, 0.0, self.pipe_count, self.pipe_coef, pipe_op, pipe_op))
        if self.has_overtop:
            ot_op = 1.0 if ((not is_closed) or self.overtop_when_closed) else 0.0
            out.extend(_device_n(self.overtop_width_m, self.overtop_sill, self.overtop_height_m, 1.0, self.overtop_coef, ot_op, ot_op))
        return out
