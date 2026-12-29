"""Corroboration by other readings. Disagreement does not prove a meter is wrong."""

import sys

import numpy as np

from gridley_history import change, hourly
from gridley_issued import groups
from gridley_sources import save


def signs(flow):
    return np.sign(np.diff(flow, prepend=np.nan))


def compare(candidates, other_sign, index, allowed):
    ix = index[:, None] + np.asarray(candidates)
    keep = (ix >= 0) & (ix < len(other_sign))
    changes = np.where(keep, other_sign[np.clip(ix, 0, len(other_sign) - 1)], np.nan)
    available = np.isfinite(changes).any(1)
    agrees = (changes * allowed[:, None] > 0).any(1)
    return {
        "eligible": int(available.sum()),
        "same_direction": int(agrees.sum()),
        "unchanged_or_other_direction": int((available & ~agrees).sum()),
        "unavailable": int((~available).sum()),
    }


def series(group, civil):
    t, q, _, _ = hourly(group, civil)
    release = q["THA85"]
    flow = q["GRL20"]
    stage = q["GRL1"]
    low = q["FSB20"]
    active = change(flow[:-1], flow[1:])
    trigger = change(release[:-1], release[1:])
    starts = np.flatnonzero(active != 0) + 1
    pulse = np.flatnonzero(trigger != 0) + 1
    sg = active[starts - 1]
    direction = trigger[pulse - 1]
    minimum = 0.003048
    diff = np.diff(stage, prepend=np.nan)
    st = np.where(abs(diff) < minimum - 1.0e-8, 0.0, np.sign(diff))
    drops = np.array(
        [
            i
            for i in range(1, len(flow) - 3)
            if flow[i] + 10 < flow[i - 1]
            and flow[i] < 0.75 * flow[i - 1]
            and np.any(flow[i + 1 : i + 4] > 0.9 * flow[i - 1])
        ],
        dtype=int,
    )
    fall = -np.ones_like(drops)
    readings = {
        "hours": len(t),
        "flow_changes": len(starts),
        "threshold_release": len(pulse),
        "flow_stage_same": compare([0], st, starts, sg),
        "flow_stage_near": compare([-1, 0, 1], st, starts, sg),
        "flow_prior_release": compare([-4, -3, -2], signs(release), starts, sg),
        "flow_following_lower": {
            str(j): compare([j - 1, j, j + 1], signs(low), starts, sg)
            for j in (6, 12, 18, 24)
        },
        "release_then_flow": compare([2, 3, 4], signs(flow), pulse, direction),
        "release_then_stage": compare([2, 3, 4], st, pulse, direction),
        "short_drop": len(drops),
        "drop_same_stage": compare([-1, 0, 1], st, drops, fall),
        "drop_prior_release": compare([-4, -3, -2], signs(release), drops, fall),
        "drop_later_lower": compare([5, 6, 7], signs(low), drops, fall),
    }
    return readings


if __name__ == "__main__":
    for group in groups(sys.argv[1]):
        out = {"standard": series(group, False), "civil": series(group, True)}
        save("signal-" + group, out)
        z = out["standard"]
        print(
            group,
            z["flow_changes"],
            z["flow_stage_near"],
            z["short_drop"],
            z["drop_same_stage"],
        )
