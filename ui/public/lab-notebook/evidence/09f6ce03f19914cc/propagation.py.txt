"""Transport a level correction over verified graph lengths, without moving water."""

import numpy as np

from admittance import astronomy, response
from memory import adjustments
from partition import H, freeze, previous
from paths import topology

SPEED = 0.25
TIDE = 12.420601
REACH = SPEED * TIDE * 3600.0


def measures(t, y, base, eligible):
    shift, frac, common, ok = adjustments(t, y, base, eligible)
    levels = np.zeros(43)
    ranges = np.zeros(43)
    trend = np.zeros(43)
    for j in np.flatnonzero(ok):
        x = y[:, j]
        levels[j] = np.nanmean(x[-100:])
        harmonic = (astronomy(t) @ response(t[1:], x[1:])).real
        ranges[j] = np.std(harmonic)
        d = x - harmonic
        valid = np.isfinite(d)
        mat = np.column_stack([np.ones(len(t)), (t - t[-1]) / 86400.0])
        trend[j] = np.linalg.lstsq(mat[valid], d[valid], rcond=None)[0][1]
    return shift, frac, common, ok, levels, ranges, trend


def links(t, y, base, eligible):
    edges, info = topology()
    assert info["checked"] >= 70 and info["max_m"] < 1.0
    labels = info["stations"]
    shift, ratio, shared, ok, levels, amp, slope = measures(t, y, base, eligible)
    groups = {}
    for arm, sign in (("saline", 1.0), ("reverse", -1.0), ("safe", 1.0)):
        graph = {}
        for j in np.flatnonzero(ok):
            candidates = []
            for k in np.flatnonzero(ok):
                if arm == "safe" and 2 <= k < 10:
                    continue
                contrast = levels[k] - levels[j]
                if sign * contrast <= max(5.0, 0.03 * (levels[k] + levels[j])):
                    continue
                if labels[k] not in edges[labels[j]]:
                    continue
                link = edges[labels[j]][labels[k]]
                if link["m"] > REACH * 2.0:
                    continue
                candidates.append((link["m"], int(k)))
            if candidates:
                length, donor = min(candidates)
                source = edges[labels[j]][labels[donor]]
                gap = abs(levels[j] - levels[donor])
                depth = source["depth"]
                delays = {"water": length / SPEED / 3600.0, "instant": 0.0}
                for name, h in (
                    ("shallow", 5.0),
                    ("deep", 10.0),
                    ("internal", depth or 5.0),
                ):
                    delays[name] = (
                        2 * length / np.sqrt(9.81 * h * 0.00075 / 1500.0 * gap) / 3600.0
                    )
                graph[int(j)] = {
                    "site": labels[j],
                    "donor": donor,
                    "source": labels[donor],
                    "length": length,
                    "depth": depth,
                    "route": source["channels"],
                    "delays": delays,
                    "gain": float(min(1.0, amp[j] / max(amp[donor], 5.0))),
                }
        groups[arm] = graph
    return groups, (shift, ratio, shared, ok, levels, amp, slope)


def run(c, t, y, names, base, eligible):
    groups, values = links(t, y, base, eligible)
    shift, ratio, _shared, ok, _levels, amp, slope = values
    baseline = previous("admittance", c)["fade_between"]
    out = {"half": baseline}
    counts = {}

    def add(tag, x):
        field = baseline + x
        counts[tag] = int(((field < 0) | (field > 60000)).sum())
        out[tag] = np.clip(field, 0.0, 60000.0)

    for arm, links0 in groups.items():
        for mech in (
            ["internal", "water", "instant", "shallow", "deep", "scaled", "trend"]
            if arm == "saline"
            else ["internal"]
        ):
            change = np.zeros_like(base)
            for j, link in links0.items():
                k = link["donor"]
                lag = link["delays"].get(mech, link["delays"]["internal"])
                gain = np.exp(-link["length"] / REACH)
                if mech == "scaled":
                    gain *= link["gain"]
                travel = np.maximum(0.0, H - lag)
                update = shift[k]
                if mech == "trend":
                    dt = 7.0 * (1.0 - np.exp(-travel / 168.0))
                    update = shift[k] + np.clip(slope[k] * dt, -amp[k], amp[k])
                change[:, j] = gain * update * (1.0 - np.exp(-travel / 120.0))
            add(arm + "_" + mech, change)
    end = np.array(
        [
            ok[j] and j in groups["reverse"] and j not in groups["saline"]
            for j in range(43)
        ]
    )
    endshift = shift * end
    add("head", (1.0 - np.exp(-H[:, None] / 120.0)) * endshift)
    add("head_weighted", (1.0 - np.exp(-H[:, None] / 120.0)) * endshift * ratio)
    add(
        "head_and_link",
        (1.0 - np.exp(-H[:, None] / 120.0)) * endshift
        + out["saline_internal"]
        - baseline,
    )
    info = {
        "links": groups,
        "source": np.flatnonzero(end).tolist(),
        "clipped": counts,
        "coverage": np.flatnonzero(ok).tolist(),
    }
    return out, info


if __name__ == "__main__":
    freeze("propagation", run)
