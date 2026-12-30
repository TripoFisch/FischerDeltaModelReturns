"""A common stage and a common net loss across both spatial halves, including area rates."""

import math
import numpy as np
from outlet_sources import emit, clocks
from shared_volume import DATES, threshold, bracket, q_range, observe, wet_range
from net_loss import critical_volume
from water_balance import area, volume, Storage, storage
from cell_owner import geometry
from area_receipt import footprint
from rebank_inputs import FIXED
from compare import pixel_area
from score_exchange import count


def joint(table, counts, dt, credit=0):
    groups = []
    for moment in range(3):
        half = [bracket(order, n[moment], credit) for order, n in zip(table, counts)]
        if None in half:
            return None, None
        lo = max(a for a, _ in half)
        hi = min(b for _, b in half)
        if hi < lo:
            return None, None
        groups.append((lo, hi))
    return groups, q_range(groups, dt)


def minimum(table, counts, dt, prescribed):
    def allows(n):
        _, rates = joint(table, counts, dt, n)
        return rates is not None and (
            prescribed is None or rates[0] <= prescribed <= rates[1]
        )

    if allows(0):
        return 0
    lo, hi = 0, max(map(len, table))
    assert allows(hi)
    while hi - lo > 1:
        k = (lo + hi) // 2
        if allows(k):
            hi = k
        else:
            lo = k
    assert not allows(hi - 1) and allows(hi)
    return hi


def profile(curve, masses, dt):
    assert masses[0] > masses[1] > masses[2] > 0.0
    times = [0.0, dt[0], sum(dt)]
    levels = [curve.level(z) for z in masses]
    wet = [area(curve, h) for h in levels]
    assert (
        abs((masses[0] - masses[1]) / dt[0] - (masses[1] - masses[2]) / dt[1]) < 1.0e-7
    )
    assert all(abs(volume(curve, h) - v) < 1.0e-4 for h, v in zip(levels, masses))
    heights = [levels[0] + (v - masses[0]) / wet[0] for v in masses]
    assert all(
        abs((h - heights[0]) * wet[0] - v + masses[0]) < 1.0e-4
        for h, v in zip(heights, masses)
    )
    ideal = [wet[0]] * 3
    linear = wet[0] + (wet[2] - wet[0]) * times[1] / times[2]
    return dict(
        stage_m=levels,
        wet_m2=wet,
        remaining_m3=masses,
        vertical_wall_area_m2=ideal,
        vertical_wall_stage_m=heights,
        linear_middle_m2=linear,
        above_straight_middle_m2=wet[1] - linear,
        apparent_retreat_m2_day=[
            (wet[i] - wet[i + 1]) * 86400.0 / s for i, s in enumerate(dt)
        ],
    )


def tests():
    walls = profile(Storage([0.0, 0.0], [], 1.0), [12.0, 8.0, 4.0], [4.0, 4.0])
    assert (
        walls["wet_m2"] == [2.0, 2.0, 2.0] and walls["above_straight_middle_m2"] == 0.0
    )
    shore = profile(Storage([0.0, 1.0, 2.0], [], 1.0), [7.0, 4.0, 1.0], [3.0, 3.0])
    assert (
        shore["wet_m2"] == [3.0, 3.0, 1.0] and shore["above_straight_middle_m2"] == 1.0
    )
    a = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
    counts = [[(4, 4), (3, 3), (2, 2)], [(6, 6), (5, 5), (4, 4)]]
    assert minimum([a, a], counts, [1.0, 1.0], None) == 1
    assert joint([a, a], counts, [1.0, 1.0], 1)[1]


def case(g, critical, frames, common, rule, dt, curve):
    masks = [common & (g["fold"] == k) for k in (0, 1)]
    order = [np.sort(critical[take]) for take in masks]
    counts = [[wet_range(labels, rule, take) for _, labels in frames] for take in masks]
    needed = minimum(order, counts, dt, None)
    fixed = minimum(order, counts, dt, FIXED)
    assert needed <= fixed
    groups, rates = joint(order, counts, dt, needed)
    assert rates is not None and math.isfinite(rates[1])
    q = 0.5 * sum(rates)
    times = (0.0, dt[0], sum(dt))
    bottom = max(v[0] + q * t for v, t in zip(groups, times))
    top = min(v[1] + q * t for v, t in zip(groups, times))
    assert bottom <= top + 1.0e-7
    masses = [0.5 * (bottom + top) - t * q for t in times]
    camera = []
    total = []
    for j, (v, (_, labels)) in enumerate(zip(masses, frames)):
        pred = v > critical
        for pair, mask in zip(counts, masks):
            low, high = pair[j]
            assert low - needed <= int((pred & mask).sum()) <= high + needed
        camera.append(int((pred & common).sum()))
        total.append(
            {
                k: dict(observed=int((common & y).sum()), **count(common, y, pred))
                for k, y in labels.items()
            }
        )

    def above(line):
        return line[1] - (line[0] + (line[2] - line[0]) * times[1] / times[2])

    observed = {k: [r[k]["observed"] for r in total] for k in total[0]}
    return dict(
        halves=[len(x) for x in order],
        minimum_extra_per_half_date=needed,
        fixed_extra=fixed,
        prior_rate_compatible=not fixed,
        rate_at_minimum_m3s=rates,
        unrelaxed_rate_m3s=rates if not needed else None,
        witness_m3s=q,
        terrain=profile(curve, masses, dt),
        predicted=camera,
        observed=total,
        middle_above_linear_count=dict(
            calculated=above(camera), **{k: above(y) for k, y in observed.items()}
        ),
    )


def run():
    tests()
    g = geometry()
    cells, w, _, _ = footprint(g)
    z = g["surface"][cells]
    model = Storage(z, [], pixel_area)
    curve = storage()
    assert np.array_equal(curve.elevations, model.elevations)
    viewed = [observe(g, d) for d in DATES]
    dt = [(clocks()[b] - clocks()[a]).total_seconds() for a, b in zip(DATES, DATES[1:])]
    trials = []
    for alpha in (0.5, 0.25, 0.75):
        h = threshold(w, z, alpha)
        critical = critical_volume(model, h).reshape(g["use"].shape)[g["use"]]
        for support in ("pair_clear", "pair_buffer"):
            frames = [item[support] for item in viewed]
            common = np.logical_and.reduce([item[0] for item in frames])
            for rule in ("any", "qa", "ledaps"):
                result = case(g, critical, frames, common, rule, dt, curve)
                trials.append(
                    dict(threshold=alpha, support=support, rule=rule, **result)
                )
                if rule == "any" or (alpha == 0.5 and support == "pair_clear"):
                    print(
                        alpha,
                        support,
                        rule,
                        result["minimum_extra_per_half_date"],
                        result["fixed_extra"],
                        result["unrelaxed_rate_m3s"],
                        {
                            k: round(v, 2)
                            for k, v in result["middle_above_linear_count"].items()
                        },
                    )
                if alpha == 0.5 and support == "pair_clear" and rule == "any":
                    print(result["terrain"], result["predicted"])
    emit(
        dict(
            dates=DATES,
            intervals_s=dt,
            tests=trials,
            meaning="One diagnostic trajectory common to both halves. Extra counts are a uniform allowance per half and date. A positive middle residual indicates a faster subsequent area loss than before.",
        ),
        "hypsometry",
    )


if __name__ == "__main__":
    run()
