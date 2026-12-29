"""The river-routing model kind: a flow field along a river from its gauges
(specification section 7.1).

The river is split into elements about 1 km long. For each element and time
step it gives flow, cross-section area, mean water velocity (flow over area,
the speed water and anything in it travel at) and volume.

Between two main gauges, flow is a blend of the two gauges' records, each
shifted by the wave's travel time to the element, so a change at the upstream
gauge moves downstream at wave speed and both gauges are matched exactly.
Past now, the gauges' records are carried on by river forecasts (the model
runner does this before calling build).

Wave speed starts as 1.5 x water velocity, the wide-channel estimate. The
nightly calibration (calibration.py) gives each segment two corrections: a
wave scale on that travel time, and a water factor on the water velocity.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass

from .channel import ChannelShape, between

WAVE_TO_WATER = 1.5  # a flood wave's speed over the water's, 3/2 in a wide channel with Chezy friction (kinematic wave, c = dQ/dA; e.g. Chow 1959, ref:chow1959); refitted nightly per segment
# m3/s: the least flow a wave is timed at. A dry gauge (Cache Creek at Yolo in autumn) has no flow, so
# no velocity and no area, and timing the wave by it divided by zero once the reach ran on past that
# gauge (#187, 30 Nov 2026). At this flow the wave is merely slow; the water itself is still the
# gauges' (FDMR's choice).
MIN_WAVE_FLOW = 0.01


@dataclass(frozen=True)
class Element:
    start: float  # chainage, m
    end: float

    @property
    def length(self) -> float:
        return self.end - self.start

    @property
    def mid(self) -> float:
        return (self.start + self.end) / 2


@dataclass(frozen=True)
class GaugeRecord:
    chainage: float  # m
    shape: ChannelShape
    flow: Sequence[float | None]  # on the model's time grid, m3/s


@dataclass
class FlowField:
    elements: list[Element]
    t0: int
    step: int
    flow: list[list[float]]  # [step][element], m3/s
    area: list[list[float]]  # m2
    velocity: list[list[float]]  # m/s

    @property
    def steps(self) -> int:
        return len(self.flow)

    def volume(self, i: int, e: int) -> float:
        return self.area[i][e] * self.elements[e].length


def elements_for(length: float, target: float = 1000.0) -> list[Element]:
    n = max(1, round(length / target))
    dx = length / n
    return [Element(k * dx, (k + 1) * dx) for k in range(n)]


def filled(series: Sequence[float | None]) -> list[float]:
    """Fill gaps by holding the last value (and the first value backwards)."""
    out: list[float | None] = list(series)
    first = next((v for v in out if v is not None), None)
    if first is None:
        raise ValueError("a gauge has no values in the period")
    last = first
    for i, v in enumerate(out):
        if v is None:
            out[i] = last
        else:
            last = v
    return out  # type: ignore[return-value]


def at(series: Sequence[float], x: float) -> float:
    """Value at fractional index x, linear between samples, held beyond the ends."""
    if x <= 0:
        return series[0]
    if x >= len(series) - 1:
        return series[-1]
    i = int(x)
    f = x - i
    return series[i] * (1 - f) + series[i + 1] * f


@dataclass(frozen=True)
class WaveClock:
    """Time coordinate in seconds, integrated along the river from its first gauge."""

    positions: list[float]
    seconds: list[float]

    def __call__(self, x: float) -> float:
        # Boundaries include every gauge, even a gauge beyond the drawn mouth.
        j = max(0, min(bisect_right(self.positions, x) - 1, len(self.positions) - 2))
        a, b = self.positions[j], self.positions[j + 1]
        return self.seconds[j] + (self.seconds[j + 1] - self.seconds[j]) * ((x - a) / (b - a))


def _wave_geometry(els: list[Element], gs: Sequence[GaugeRecord], flows: list[list[float]], ws: list[float], wf: list[float]):
    """Use the same signed time coordinate for routing, scenarios and ensemble coverage."""
    stations = [g.chainage for g in gs]
    typical = [sorted(q)[len(q) // 2] for q in flows]

    def section(x: float):
        k = max(0, min(len(gs) - 2, bisect_right(stations, x) - 1))
        up, down = gs[k], gs[min(k + 1, len(gs) - 1)]
        span = down.chainage - up.chainage
        f = 0.0 if span <= 0 else min(1.0, max(0.0, (x - up.chainage) / span))
        return k, f, between(up.shape, down.shape, f)

    # Integrate inverse celerity over cells split at gauge positions. A short
    # segment can fit entirely inside a single cell and still contributes time.
    edges = sorted({els[0].start, *(el.end for el in els), *stations})
    elapsed = [0.0]
    for a, b in zip(edges[:-1], edges[1:], strict=True):
        k, f, shape = section((a + b) / 2)
        q = max(MIN_WAVE_FLOW, typical[k] * (1 - f) + typical[min(k + 1, len(gs) - 1)] * f)
        c = WAVE_TO_WATER * shape.velocity(q) * wf[k]
        elapsed.append(elapsed[-1] + (b - a) * ws[k] / c)
    origin = elapsed[edges.index(stations[0])]
    clock = WaveClock(edges, [t - origin for t in elapsed])
    place = [section(e.mid) for e in els]
    travel = [clock(e.mid) - clock(stations[k]) for e, (k, _, _) in zip(els, place, strict=True)]
    # Past the last gauge travel exceeds the gauge-to-gauge time. The
    # downstream record then contributes its *earlier*, delayed value.
    total = {k: clock(x) - clock(stations[k]) for k, x in enumerate(stations[1:])}
    return place, travel, total or {0: 0.0}, clock


def _waves(els: list[Element], gs: Sequence[GaugeRecord], flows: list[list[float]], ws: list[float], wf: list[float]):
    """Legacy diagnostics interpolate the fourth result at cell ends from chainage zero."""
    place, travel, total, clock = _wave_geometry(els, gs, flows, ws, wf)
    start = clock(0.0)
    return place, travel, total, [clock(el.end) - start for el in els]


def wave_clock(
    length: float,
    gauges: Sequence[GaugeRecord],
    element_m: float = 1000.0,
    wave_scale: Sequence[float] | None = None,
    water_factor: Sequence[float] | None = None,
) -> WaveClock:
    """The time coordinate used by build, including partial cells and tributary joins."""
    gs = sorted(gauges, key=lambda g: g.chainage)
    ws = list(wave_scale) if wave_scale else [1.0] * max(1, len(gs) - 1)
    wf = list(water_factor) if water_factor else [1.0] * max(1, len(gs) - 1)
    return _wave_geometry(elements_for(length, element_m), gs, [filled(g.flow) for g in gs], ws, wf)[3]


def travel_times(
    length: float,
    gauges: Sequence[GaugeRecord],
    element_m: float = 1000.0,
    wave_scale: Sequence[float] | None = None,
    water_factor: Sequence[float] | None = None,
) -> list[float]:
    """Travel time from the first gauge to each station in the original input order."""
    clock = wave_clock(length, gauges, element_m, wave_scale, water_factor)
    return [clock(g.chainage) for g in gauges]


def build(
    length: float,
    gauges: Sequence[GaugeRecord],
    t0: int,
    step: int,
    element_m: float = 1000.0,
    wave_scale: Sequence[float] | None = None,
    water_factor: Sequence[float] | None = None,
    inflows: Sequence[tuple[float, Sequence[float]]] = (),
) -> FlowField:
    """Flow field for elements from chainage 0 to `length`, between gauges
    ordered upstream to downstream. Elements above the first gauge or below the
    last take that gauge's record. `wave_scale` and `water_factor` hold one
    calibrated correction per segment between consecutive gauges (default 1).
    `inflows` are (chainage, flow on the model's grid): water joining below
    the last gauge, such as a virtual gauge's estimate (#116), added from where
    it joins and carried down at the wave's speed. Above the last gauge a gauge
    below already holds it, so an inflow there is refused."""
    gs = sorted(gauges, key=lambda g: g.chainage)
    for x, _ in inflows:
        if x < gs[-1].chainage:
            raise ValueError(f"an inflow at {x:.0f} m joins above the last gauge ({gs[-1].chainage:.0f} m), which already holds it")
    ws = list(wave_scale) if wave_scale else [1.0] * max(1, len(gs) - 1)
    wf = list(water_factor) if water_factor else [1.0] * max(1, len(gs) - 1)
    flows = [filled(g.flow) for g in gs]
    n = len(flows[0])
    els = elements_for(length, element_m)

    place, travel_to, seg_total, clock = _wave_geometry(els, gs, flows, ws, wf)

    # Time a tributary from its actual join, including the first partial cell.
    joined = []
    for x, series in inflows:
        ej = next((e for e, el in enumerate(els) if el.mid >= x), None)
        if ej is not None:
            joined.append((ej, clock(x), filled(series)))

    flow = [[0.0] * len(els) for _ in range(n)]
    area = [[0.0] * len(els) for _ in range(n)]
    vel = [[0.0] * len(els) for _ in range(n)]
    for e, (k, f, shape) in enumerate(place):
        up, down = flows[k], flows[min(k + 1, len(gs) - 1)]
        t_up = travel_to[e] / step
        t_down = (seg_total.get(k, 0.0) - travel_to[e]) / step
        here = [(s, (clock(els[e].mid) - start) / step) for ej, start, s in joined if e >= ej]
        for i in range(n):
            q = (1 - f) * at(up, i - t_up) + f * at(down, i + t_down) + sum(at(s, i - lag) for s, lag in here)
            q = max(q, 1e-3)
            a = shape.area(q) / wf[k]  # faster water through the same flow: a smaller effective area
            flow[i][e], area[i][e], vel[i][e] = q, a, q / a
    return FlowField(els, t0, step, flow, area, vel)
