"""Separate a water-limited depletion time from a late observed endpoint."""

import math
from outlet_sources import HERE, FLOOD, clocks, read, emit, sha, DAY
from water_balance import storage, Storage, area, volume
from rebank_inputs import FIXED


def evolve(curve, v0, q, t, mode, terminal=0.0):
    """All sinks limited to physically available volume. No other source term."""
    if min(v0, q, t, terminal) < 0 or terminal > v0:
        raise ValueError("Invalid storage or withdrawal")
    if not v0:
        return 0.0
    if mode == "constant":
        return max(terminal, v0 - q * t)
    if terminal:
        raise ValueError(
            "A nonzero terminal floor is only a separate constant-sink diagnostic"
        )
    if mode == "proportional_volume":
        return v0 * math.exp(-t * q / v0)
    if mode == "proportional_area":
        # dV/dh = wet area, so dV/dt = -q*A(h)/A(h0) gives exact dh/dt.
        h = curve.level(v0)
        return volume(curve, h - t * q / area(curve, h))
    raise ValueError(mode)


def check():
    tank = Storage([0.0, 0.0], [], 5.0)
    assert math.isclose(evolve(tank, 12.0, 2.0, 4.0, "proportional_area"), 4.0)
    assert evolve(tank, 12.0, 2.0, 9.0, "proportional_area") == 0.0
    assert evolve(tank, 12.0, 2.0, 9.0, "constant", 1.0) == 1.0
    assert math.isclose(
        evolve(tank, 12.0, 2.0, 6.0, "proportional_volume"), 12.0 / math.e
    )
    inclined = Storage([0.0, 0.5, 1.0, 2.0], [], 2.0)
    p = evolve(inclined, 13.0, 1.0, 6.0, "proportional_area")
    midway = evolve(inclined, 13.0, 1.0, 3.0, "proportional_area")
    slowed = area(inclined, inclined.level(midway)) / area(
        inclined, inclined.level(13.0)
    )
    assert abs(evolve(inclined, midway, slowed, 3.0, "proportional_area") - p) < 1e-8
    try:
        evolve(tank, 1.0, 1.0, 1.0, "constant", 2.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid floor accepted")


def run():
    check()
    curve = storage()
    early = HERE / "area_states.json"
    late = HERE / "middle_states.json"
    endpoints = [
        r
        for r in read(late)["states"]
        if r["alpha"] == 0.5 and r["middle"] == FLOOD[3] and r["screen"] == "direct"
    ]
    records = []
    for r in read(early)["starts"]:
        if r["method"] != "direct_qa" or r["b"] != FLOOD[2]:
            continue
        phase = r["phase"]
        x = next(v for v in endpoints if v["training"] == phase)
        delta = [(clocks()[d] - clocks()[FLOOD[2]]).total_seconds() for d in FLOOD[3:]]
        q = r["net_loss_m3s"]
        v0 = r["end_m3"]
        last = x["final_m3"]
        assert delta[1] > delta[0] > 0.0 and q > 0.0 and v0 > last >= 0.0
        minimum = (v0 - last) / delta[1]

        def trial(initial, mode, scale, floor=0.0):
            volumes = [evolve(curve, initial, scale, t, mode, floor) for t in delta]
            assert initial >= volumes[0] >= volumes[1] >= floor
            removed = [initial - volumes[0], volumes[0] - volumes[1]]
            assert abs(math.fsum(removed) + volumes[-1] - initial) < 1e-6
            assert abs(volume(curve, curve.level(volumes[0])) - volumes[0]) < 1.0e-4
            return dict(volume_m3=volumes, loss_m3=removed)

        prior = dict(
            flat=trial(v0, "constant", q),
            fixed=trial(v0, "constant", FIXED),
            area=trial(v0, "proportional_area", q),
            proportional=trial(v0, "proportional_volume", q),
        )
        other = x["initial_m3"]
        hindsight = dict(
            straight=trial(v0, "constant", minimum, last),
            floor=trial(v0, "constant", q, last),
            old_straight=trial(other, "constant", (other - last) / delta[1], last),
            old_floor=trial(other, "constant", q, last),
        )
        assert (
            abs(hindsight["old_straight"]["volume_m3"][0] - x["middle_m3"]["volume"])
            < 1.0e-4
        )
        assert abs(hindsight["straight"]["volume_m3"][1] - last) < 1.0e-4
        records.append(
            dict(
                training=phase,
                prior=prior,
                hindsight=hindsight,
                issue_m3=v0,
                hypothetical_floor_m3=last,
                min_rate_to_floor_m3s=minimum,
                previous_m3s=q,
                days_to_floor_if_previous=(v0 - last) / (q * DAY),
                days_to_zero_if_previous=v0 / (q * DAY),
                interval_days=[d / DAY for d in delta],
            )
        )
    assert len(records) == 2
    emit(
        dict(
            prior_only_source=sha(early),
            endpoint_source=sha(late),
            training=records,
            definitions="Prior states use no target values. Hindsight uses the final May estimate as a hypothetical persistent lower storage. Old variants use both future-pair endpoint fits.",
        ),
        "depletion",
    )
    for r in records:
        print({k: v for k, v in r.items() if k not in ("prior", "hindsight")})


if __name__ == "__main__":
    run()
