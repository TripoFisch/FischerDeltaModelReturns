"""Estimate initial storage from earlier observed footprint counts only."""

import numpy as np
from outlet_sources import HERE, emit, read, FLOOD, clocks
from shared_volume import volume_map, observe, bracket, wet_range
from cell_owner import geometry
from water_balance import storage
from outlet_laws import advance, forcing, FIXED
from dynamic_balance import calibrate


def invert(ordered, count):
    if not len(ordered) or np.any(ordered[1:] < ordered[:-1]):
        raise ValueError("Expected a sorted nonempty transition table")
    # For a tie use the smallest symmetric enlargement of the count interval.
    margin = 0
    while True:
        span = bracket(ordered, count, margin)
        if span:
            break
        margin += 1
        if margin > len(ordered):
            raise ValueError("No attainable count")
    low, high = span
    if not np.isfinite(high):
        raise ValueError("No finite upper bound")
    v = 0.5 * (low + high)
    n = int(np.searchsorted(ordered, v))
    assert count[0] - margin <= n <= count[1] + margin
    return dict(
        observed=count,
        predicted=n,
        lower_m3=low,
        upper_m3=high,
        middle_m3=v,
        extra_counts=margin,
    )


def configurations(views):
    yield "direct", "qa"
    if all("pair_clear" in v for v in views):
        for screen in ("pair_clear", "pair_buffer"):
            for rule in ("qa", "ledaps", "any"):
                yield screen, rule


def initialization(previous, limit, fold, first, last, training, curve):
    views = [previous[d] for d in (first, last)]
    seconds = (clocks()[last] - clocks()[first]).total_seconds()
    for screen, rule in configurations(views):
        frames = [v[screen] for v in views]
        select = (fold == training) & frames[0][0] & frames[1][0]
        sorted_v = np.sort(limit[select])
        fits = [invert(sorted_v, wet_range(flags, rule, select)) for _, flags in frames]
        v0, v1 = [k["middle_m3"] for k in fits]
        yield dict(
            a=first,
            b=last,
            phase=training,
            seconds=seconds,
            method=screen + "_" + rule,
            cells=int(select.sum()),
            fits=fits,
            begin_m3=v0,
            end_m3=v1,
            begin_m=curve.level(v0),
            end_m=curve.level(v1),
            loss_m3=v0 - v1,
            net_loss_m3s=(v0 - v1) / seconds,
        )


def test():
    tab = np.array([1.0, 1.0, 2.0, 4.0, 4.0, 5.0, np.inf])
    assert invert(tab, (1, 1))["extra_counts"] == 1
    assert invert(tab, (2, 2))["predicted"] == 2
    assert invert(tab, (2, 5))["extra_counts"] == 0
    try:
        invert(tab, (6, 6))
    except ValueError:
        pass
    else:
        raise AssertionError("Full saturation treated as constrained")


def run():
    test()
    curve = storage()
    full = read(HERE / "budget.json")["full_area_m2"]
    g = geometry()
    limit = volume_map(g, 0.5)
    starts = []
    forecasts = []
    for a, b, c in zip(FLOOD, FLOOD[1:], FLOOD[2:]):
        prior = {day: observe(g, day) for day in (a, b)}
        seconds = (clocks()[c] - clocks()[b]).total_seconds()
        conditions = None
        if c != FLOOD[-1]:
            conditions = [
                forcing(x, y, "airport", "primary", full) for x, y in [(a, b), (b, c)]
            ]
        for phase in (0, 1):
            for r in initialization(prior, limit, g["fold"], a, b, phase, curve):
                starts.append(r)
                for mode in ("previous", "fixed", "gross", "curve"):
                    if mode in ("gross", "curve") and conditions is None:
                        continue
                    record = dict(
                        target=c, training=phase, method=r["method"], law=mode
                    )
                    if mode in ("previous", "fixed"):
                        rate = (
                            max(0.0, r["net_loss_m3s"]) if mode == "previous" else FIXED
                        )
                        amount = min(r["end_m3"], rate * seconds)
                        # A single net term, no additional weather adjustments.
                        v = r["end_m3"] - amount
                        result = dict(
                            end_m3=v,
                            end_m=curve.level(v),
                            residual_m3=v + amount - r["end_m3"],
                            removed_m3=amount,
                            rain_m3=0.0,
                            scale=rate,
                        )
                    else:
                        old, new = conditions
                        if mode == "gross":
                            rate = max(
                                0.0,
                                r["net_loss_m3s"]
                                + float(np.average(old[2], weights=old[0])),
                            )
                            gap = (
                                rate * r["seconds"]
                                - r["loss_m3"]
                                - float(np.sum(old[2] * old[0]))
                            )
                            flags = []
                        else:
                            rate, gap, flags = calibrate(old, r, curve, mode, FIXED)
                        result = advance(
                            curve, r["end_m3"], r["begin_m"], new, mode, rate, 1800.0
                        )
                        result.update(scale=rate, training_error_m3=gap, limiting=flags)
                    assert (
                        result["end_m3"] >= 0.0 and abs(result["residual_m3"]) < 1.0e-4
                    )
                    forecasts.append(dict(**record, **result))
    emit(
        dict(
            starts=starts,
            states=forecasts,
            excluded="No paired LEDAPS for 14 March. No trained rain response evaluated in May. No future image selects an initial volume.",
        ),
        "area_states",
    )
    print(
        len(starts),
        len(forecasts),
        "maximum residual m3",
        max(abs(s["residual_m3"]) for s in forecasts),
    )
    print("tie allowances and mean rates by start")
    for r in starts:
        print(
            r["b"],
            r["phase"],
            r["method"],
            *[w["extra_counts"] for w in r["fits"]],
            round(r["net_loss_m3s"], 4),
        )


if __name__ == "__main__":
    run()
