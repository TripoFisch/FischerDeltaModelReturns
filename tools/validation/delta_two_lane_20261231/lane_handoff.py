"""Tests of supply contrast and hypothetical conservative lane handoff at a junction."""

from dataclasses import replace

import numpy as np

from lane_forcing import TRACERS, force, run
from lane_profiles import curves


def lag(donor, through, direction, back):
    """Use the latest suitable donor at the same end at least one quarter ago.

    At the start of the series use the first suitable value seen at that end.
    """
    out = donor.copy()
    for sign in (-1, 1):
        idx = np.flatnonzero((direction == sign) & (through > 0))
        if idx.size:
            pos = np.maximum(0, np.searchsorted(idx, idx - back, side="right") - 1)
            out[:, idx] = donor[:, idx[pos]]
    return out


def supply_checks(j, net, profile, data, traces):
    f = force(net, j, data, 60)
    parent = (f.tracers[:, 1:] + f.tracers[:, :-1]) / 2
    original = traces["exchange", 0.0, 60]
    scaled = {"full": original}
    for label, factor in [
        ("up", f.direction > 0),
        ("down", f.direction < 0),
        ("half", 0.5),
        ("zero", 0.0),
        ("lag", None),
    ]:
        donor = (
            lag(f.incoming, f.supply, f.direction, 15)
            if label == "lag"
            else parent + factor * (f.incoming - parent)
        )
        _, scaled[label] = run(replace(f, incoming=donor), profile, "exchange")
    base = f.tracers[:, ::15].T[:, :, None]
    zero = float(np.max(abs(scaled["zero"] - base)))
    half = float(np.max(abs(2 * scaled["half"] - original - base)))
    add = float(np.max(abs(scaled["up"] + scaled["down"] - original - base)))
    if max(zero, half, add) > 1e-8:
        raise ValueError("Supply decomposition failed")
    rows = []
    for name, case in scaled.items():
        loc = {"channel": j, "donor": name}
        for i, tag in enumerate(TRACERS):
            gaps = abs(case[::4, i, 0] - case[::4, i, 1])
            loc[tag + "_median_gap"] = round(float(np.median(gaps)), 9)
            loc[tag + "_max_gap"] = round(float(gaps.max()), 9)
            loc[tag + "_max_gap_quarters"] = round(
                float(abs(case[:, i, 0] - case[:, i, 1]).max()), 9
            )
        rows.append(loc)
    return rows, scaled, {"zero": zero, "half": half, "additivity": add}


def route(flow, share, gap, qa, qb, orientation):
    """One projected face perturbation, two capacities, no change to total load.

    flow is incoming supported volume rate. qa and qb are outgoing volume rates.
    Left and right remain defined in the channel's own coordinate frame.
    """
    if orientation not in ("mixed", "left_to_a", "right_to_a"):
        raise ValueError("Unknown routing")
    if min(flow, qa, qb) <= 0 or orientation == "mixed":
        return 0.0, 0.0, 0.0
    if not 0 < share < 1:
        raise ValueError("Invalid split")
    if orientation == "right_to_a":
        share, gap = 1 - share, -gap
    scale = min(flow, qa / share, qb / (1 - share))
    load = scale * share * (1 - share) * gap
    return load / qa, -load / qb, scale


def handoff(net, profile, data, traces, scaled):
    """Only the registered 121 direction and outlets. No propagation to a monitor."""
    expected = {144: (121, 122), 145: (123, 121), 258: (121, 213), 259: (213, 86)}
    for j, ends in expected.items():
        if (net.elem[j]["up"], net.elem[j]["down"]) != ends:
            raise ValueError("Unexpected handoff topology")
    if sorted(net.joins[213]) != [258, 259]:
        raise ValueError("Unresolved donor")
    qa = data["flow_up"][:, net.slots[144]]
    qb = -data["flow_down"][:, net.slots[145]]
    arriving = -data["flow_up"][:, net.slots[258]]
    through = np.minimum(arriving, -data["flow_down"][:, net.slots[258]])
    supplied = np.minimum(through, -data["flow_up"][:, net.slots[259]])
    use = (supplied > 0) & (qa > 0) & (qb > 0)
    level = data["level"][:, net.slots[258]]
    records = []
    for mode, shift, case in (
        ("base", 0.0, scaled["full"]),
        ("lower", -0.25, traces["exchange", -0.25, 60]),
        ("higher", 0.25, traces["exchange", 0.25, 60]),
        ("half", 0.0, scaled["half"]),
        ("lag", 0.0, scaled["lag"]),
    ):
        _, shares, _ = curves(profile, level + shift)
        for orient in ("mixed", "left_to_a", "right_to_a"):
            row = {
                "stage_and_supply": mode,
                "orientation": orient,
                "quarters": len(qa),
                "toward_121": int((arriving > 0).sum()),
                "both_draw_and_arrival": int(
                    ((qa > 0) & (qb > 0) & (arriving > 0)).sum()
                ),
                "supported": int(use.sum()),
            }
            for i, tracer in enumerate(TRACERS):
                delta = case[:, i, 0] - case[:, i, 1]
                a, b, rate = np.array(
                    [
                        route(*args, orient)
                        for args in zip(supplied, shares, delta, qa, qb, strict=True)
                    ]
                ).T
                if (rate[~use] != 0).any() or (rate[use] > supplied[use] + 1e-10).any():
                    raise ValueError("Unsupported routing")
                residual = abs(qa * a + qb * b).max()
                if residual > 1e-10:
                    raise ValueError("Junction load changed")
                row[tracer + "_balance_error"] = float(f"{residual:.5g}")
                for change, tag in ((a, "144"), (b, "145")):
                    if (data[tracer][:, net.slots[258]] + change < 0).any():
                        raise ValueError("Implausible negative source")
                    key = tracer + "_" + tag
                    row[key + "_active_median_abs"] = (
                        round(float(np.median(np.abs(change[use]))), 9)
                        if use.any()
                        else None
                    )
                    row[key + "_all_max_abs"] = round(float(abs(change).max()), 9)
                    row[key + "_all_mean_signed"] = round(float(change.mean()), 9)
            records.append(row)
    return records
