"""Recovery of sparse but regularly sampled donors, with no target filling."""

import numpy as np
from admittance import astronomy
from propagation import REACH

from reservoir import compiled, volume


def describe(t, y, base):
    u = y[-100:]
    good = np.flatnonzero(np.isfinite(u) & (u >= 0))
    hours = np.unique(good // 4)
    gaps = np.diff(good) * 15
    record = {
        "readings": len(good),
        "hours": len(hours),
        "gaps": sorted({int(d) for d in gaps}),
        "accepted": False,
    }
    if len(hours) < 20:
        return record
    record.update(first=int(good[0]), last=int(good[-1]), median=float(np.median(gaps)))
    if (
        good[0] > 11
        or good[-1] < 88
        or max(gaps) > 180
        or not 45 <= np.median(gaps) <= 60
    ):
        return record
    level = []
    offset = []
    for h in hours:
        where = good[good // 4 == h]
        level.append(u[where].mean())
        offset.append((u[where] - base[where]).mean())
    valid = np.isfinite(y[1:])
    z = y[1:][valid]
    a = astronomy(t[1:])[valid]
    x = np.column_stack([np.ones(len(z)), a.real, a.imag])
    coeff = np.linalg.lstsq(x, z, rcond=None)[0]
    ratio = np.var(x @ coeff) / (np.var(z) + max(5.0, 0.03 * z.mean()) ** 2)
    record.update(
        mean=float(np.mean(level)),
        offset=float(np.mean(offset)),
        fraction=float(ratio),
        accepted=True,
    )
    return record


def adjacent(targets, donors, levels):
    _, edges, names = compiled()
    result = {"saline": {}, "reverse": {}}
    for j in np.flatnonzero(targets):
        links = edges[names[j]]
        for sign, group in ((1, "saline"), (-1, "reverse")):
            choices = []
            for k in np.flatnonzero(donors):
                contrast = sign * (levels[k] - levels[j])
                if contrast <= max(5.0, 0.03 * (levels[k] + levels[j])):
                    continue
                if names[k] in links and links[names[k]]["m"] <= 2 * REACH:
                    choices.append((links[names[k]]["m"], int(k)))
            if choices:
                length, neighbor = min(choices)
                depth = links[names[neighbor]]["depth"] or 5.0
                delay = (
                    2
                    * length
                    / np.sqrt(
                        9.81
                        * depth
                        * 0.00075
                        * abs(levels[j] - levels[neighbor])
                        / 1500.0
                    )
                    / 3600.0
                )
                result[group][int(j)] = (neighbor, float(delay))
    return result


def transform(t, y, target, base, eligible, original, values, phase, rate, prior):
    offset, ratio, _common, active, level, _, _ = values
    h = (target - target[0]) / 3600.0 + 0.25
    clock = np.exp(-h / 120)
    evidence = {}
    for j in np.flatnonzero(eligible):
        evidence[int(j)] = describe(t, y[:, j], base[:, j])
    accepted = {j: r for j, r in evidence.items() if r["accepted"] and not active[j]}
    detail = {}

    def arm(mode, threshold, receives):
        x = level.copy()
        z = offset.copy()
        w = ratio.copy()
        donors = active.copy()
        for j, v in accepted.items():
            if v["hours"] >= threshold:
                donors[j] = True
                x[j] = v["mean"]
                if receives:
                    w[j] = v["fraction"]
                    z[j] = v["offset"]
        targets = donors if receives else active
        graph = adjacent(targets, donors, x)
        if mode == "reference":
            for tag, links in graph.items():
                assert links.keys() == original[tag].keys()
                assert all(original[tag][k]["donor"] == v[0] for k, v in links.items())
        gain = np.tile(clock[:, None], (1, len(level)))
        shifted = gain.copy()
        routes = {}
        for j, (neighbor, delay) in graph["reverse"].items():
            if j in graph["saline"]:
                gain[:, j] = np.exp(-h / (delay + graph["saline"][j][1]))
                shifted[:, j] = gain[:, j]
                continue
            gain[:, j] += (1 - clock) * w[j]
            route = volume(j, neighbor)
            v = route["volume"]
            shifted[:, j] = gain[:, j]
            if z[j] > 0 and v and rate is not None and rate > 0:
                shifted[:, j] *= np.exp(-h * 3600 * rate / v)
            if j == 5:
                routes[j] = {"source": route["upstream"], "volume": v}

        def combine(amp):
            return np.maximum(0.0, np.maximum(0.0, base + amp * z) + phase)

        result = combine(gain)
        detail[mode] = {
            "extra": [int(j) for j in np.flatnonzero(donors & ~active)],
            "routes": routes,
            "changed": np.flatnonzero(
                np.max(abs(result - prior), axis=0) > 1.0e-5
            ).tolist(),
        }
        return result, combine(shifted)

    out = {}
    ref, earlier = arm("reference", 26, False)
    np.testing.assert_allclose(ref, prior, rtol=1e-8, atol=1.0e-5)
    out["earlier"] = earlier
    out["donors"], out["hourlyFlow"] = arm("donors", 20, False)
    for n in (20, 23, 25):
        key = "hours" + str(n)
        out[key] = arm(key, n, True)[0]
    return out, {"evidence": evidence, "actions": detail}
