"""Geometry challenge using endpoint images alone on each side of the withheld date."""

import numpy as np
from outlet_sources import DRY, FLOOD, emit, clocks
from rebank_inputs import pixels, geometry_only, scene
from shared_volume import volume_map, observe, wet_range
from area_start import invert
from area_receipt import footprint
from compare import inside, z
from water_balance import Storage, volume


def support():
    """Build the observation surface using only surveyed elevations and prior dry masks."""
    district, profiles, curves = geometry_only()
    u, v, use, fold, _ = pixels(district)
    dry = use.copy()
    for day in DRY:
        clear, wet = scene(day)
        dry &= clear & ~wet
    outside = profiles["mapped"]
    assert not np.any(np.isfinite(outside) & inside)
    surface = np.where(inside, z, outside)
    curve = curves["mapped"]
    assert np.array_equal(np.sort(surface[np.isfinite(surface)]), curve.elevations)
    return dict(u=u, v=v, use=use, fold=fold, dry=dry, surface=surface), curve


def nearest(ordered, goal, left, right):
    """Select an admissible stage between the endpoints for a possibly fractional count."""
    start, finish = sorted([left, right])
    if start == finish:
        return start
    a, b = np.searchsorted(ordered, [start, finish])
    edges = np.unique(np.r_[start, ordered[a:b], finish])
    probes = np.r_[start, (edges[1:] + edges[:-1]) * 0.5]
    values = a + np.searchsorted(ordered[a:b], probes)
    # Lowest tied attainable count first. Use the midpoint before any isolated
    # boundary when both represent the same count.
    index = int(np.argmin(np.abs(values - goal)))
    if index == 0 and values[0] == values[1]:
        index = 1
    selected = float(probes[index])
    assert start <= selected <= finish
    assert int(np.searchsorted(ordered, selected)) == values[index]
    return selected


def states(curve, ordered, first, last, t):
    if not 0 <= t <= 1:
        raise ValueError("Interpolation requires bracketing images")

    def lerp(a, b):
        return a * (1.0 - t) + b * t

    def change(tab):
        if t == 0.0 or not first and not last:
            return first
        if t == 1.0:
            return last
        counts = np.searchsorted(tab, [first, last])
        return nearest(tab, lerp(*counts), first, last)

    stage = lerp(curve.level(first), curve.level(last))
    return dict(
        volume=lerp(first, last),
        elevation=volume(curve, stage),
        terrain_area=change(curve.capacity),
        pixel_count=change(ordered),
    )


def tests():
    tank = Storage([0.0, 0.0], [], 5.0)
    tab = np.array([0.0, 0.0])
    assert all(
        abs(v - 7.0) < 1.0e-10 for v in states(tank, tab, 7.0, 7.0, 0.3).values()
    )
    assert all(
        abs(v - 8.0) < 1.0e-8 for v in states(tank, tab, 4.0, 12.0, 0.5).values()
    )
    for f in [0.0, 0.25, 0.6, 1.0]:
        slope = Storage([0.0, 1.0, 2.0, 2.0, 3.0], [], 2.0)
        arr = np.array([0.0, 0.0, 4.0, 11.0, np.inf])
        a = states(slope, arr, 8.0, 0.0, f)
        b = states(slope, arr, 0.0, 8.0, 1.0 - f)
        assert all(abs(v - b[k]) < 1.0e-8 for k, v in a.items())
        assert all(-1e-12 <= v <= 8.0 + 1e-12 for v in a.values())
        assert abs(a["volume"] - 8.0 * (1.0 - f)) < 1e-12
    assert nearest(np.array([0.0, 1.0, 1.0, 2.0]), 2.0, 0.0, 2.0) == 0.5


def interpolate(g, curve, v, left, right, t):
    # These are the only two overpass arguments available to this routine.
    endpoint = [observe(g, x) for x in (left, right)]
    modes = [("direct", "qa")]
    if all("pair_clear" in item for item in endpoint):
        modes.extend([("pair_clear", "any"), ("pair_buffer", "any")])
    for screen, method in modes:
        a, b = [item[screen] for item in endpoint]
        for phase in (0, 1):
            use = a[0] & b[0] & (g["fold"] == phase)
            ordered = np.sort(v[use])
            limits = [
                invert(ordered, wet_range(frame[1], method, use)) for frame in (a, b)
            ]
            initial, end = [item["middle_m3"] for item in limits]
            result = states(curve, ordered, initial, end, t)
            assert min(result.values()) >= 0.0 and all(
                min(initial, end) - 1e-4 <= x <= max(initial, end) + 1e-4
                for x in result.values()
            )
            yield dict(
                training=phase,
                screen=screen,
                cells=int(use.sum()),
                initial_m3=initial,
                final_m3=end,
                tie_credit=[row["extra_counts"] for row in limits],
                middle_m3=result,
            )


def run():
    tests()
    g, curve = support()
    projection = footprint(g)
    rows = []
    for alpha in (0.5, 0.25, 0.75):
        v = volume_map(g, alpha, projection)
        for a, b, c in zip(FLOOD, FLOOD[1:], FLOOD[2:]):
            times = clocks()
            t = (times[b] - times[a]) / (times[c] - times[a])
            for r in interpolate(g, curve, v, a, c, t):
                rows.append(
                    dict(alpha=alpha, first=a, middle=b, last=c, fraction=t, **r)
                )
    assert len(rows) == 30
    emit(
        dict(
            states=rows,
            meaning="Temporal interpolation between past and future endpoint images. The middle date only sets the elapsed fraction.",
        ),
        "middle_states",
    )
    print("stored", len(rows), "endpoint fits and", len(rows) * 4, "middle states")


if __name__ == "__main__":
    run()
