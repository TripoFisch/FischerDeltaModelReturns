"""Classify observed Bacon errors by throughflow without inferring travel time."""

import sys

import numpy as np
from exchange import CASES, PORTS
from gradient import inputs

from audit import series
from ledger import HERE
from score import PRIMARY, measure, save


def classify(north, south):
    out = np.full(len(north), "other", dtype="U10")
    out[(north > 0) & (south < 0)] = "southbound"
    out[(north < 0) & (south > 0)] = "northbound"
    out[(north > 0) & (south > 0)] = "converge"
    out[(north < 0) & (south < 0)] = "diverge"
    return out


def report(case):
    _, ref = series(case, "reference")
    with np.load(HERE / (case + "-observed.npz")) as obs:
        names = obs["names"].tolist()
        sites = [names.index(n) for n in (*PRIMARY, "OH4")]
        np.testing.assert_array_equal(ref["t"], obs["t"])
        y = ref["y"][:, sites]
        a = obs["actual"][:, sites]
        hold = obs["hold"][sites]
    with np.load(PORTS / (case + "-supply.npz")) as f:
        np.testing.assert_array_equal(ref["t"], f["t"])
        np.testing.assert_array_equal(ref["y"][:, :10], f["y"])
        keys = f["keys"].tolist()
        data = f["ports"]
    directions = []
    result = {}
    for node in (93, 92):
        i = keys.index([node, 106])
        # Out of the node = into 106.
        net = data[:, i, 2] - data[:, i, 0]
        directions.append(net.reshape(-1, 3).sum(axis=1))
        donors = {
            str(c): float(data[:, j, 4].sum() / data[:, i, 2].sum())
            for j, (n, c) in enumerate(keys)
            if n == node and c != 106
        }
        donors["other"] = 1 - sum(donors.values())
        result[str(node)] = donors
    classes = classify(*directions)
    e = y - a
    for label, start, stop in [
        ("whole", 0, len(a)),
        ("early", 0, 192),
        ("late", 672, len(a)),
    ]:
        valid = np.isfinite(a).all(axis=1)
        valid[:start] = False
        valid[stop:] = False
        denom = np.sum(e[valid, 0] ** 2)
        groups = result[label] = {}
        for kind in ("northbound", "southbound", "converge", "diverge", "other"):
            ok = valid & (classes == kind)
            r = groups[kind] = {"n": int(ok.sum()), "eligible": bool(ok.sum() >= 24)}
            if not ok.any():
                continue
            r["share"] = float(np.sum(e[ok, 0] ** 2) / denom)
            r["bacon"] = measure(e[ok, 0])
            r["hold"] = measure(hold[0] - a[ok, 0]) if np.isfinite(hold[0]) else None
            r["observed_means"] = a[ok].mean(axis=0).tolist()
            r["modeled_means"] = y[ok].mean(axis=0).tolist()
            if kind not in ("northbound", "southbound"):
                continue
            j = 2 if kind == "northbound" else 1
            r["lags"] = []
            for lag in (0, 3, 6):
                times = np.flatnonzero(ok)
                times = times[times >= 4 * lag]
                times = times[np.isfinite(a[times - 4 * lag, j])]
                n = len(times)
                d = {"lag_h": lag, "n": n}
                if n:
                    upstream = e[times - 4 * lag, j]
                    local = e[times, 0] - upstream
                    d.update(upstream=measure(upstream), change=measure(local))
                r["lags"].append(d)

            r["priority"] = bool(
                r["share"] > 0.60
                and all(
                    d["n"] >= 24
                    and abs(d["change"]["bias"]) > abs(d["upstream"]["bias"])
                    for d in r["lags"]
                )
            )
        if denom > 0:
            assert abs(sum(r.get("share", 0) for r in groups.values()) - 1) < 1e-10
    return result


if __name__ == "__main__":
    inputs()
    records = {case: report(case) for case in CASES}
    save("fronts.json", records, "--check" in sys.argv)
    for case, d in records.items():
        for label in ("whole", "early", "late"):
            print(
                case,
                label,
                [
                    (
                        k,
                        r["n"],
                        round(r.get("share", 0), 3),
                        round(r["bacon"]["bias"], 1) if r["n"] else None,
                    )
                    for k, r in d[label].items()
                ],
            )
        if case == "sep03":
            for k in ["northbound", "southbound"]:
                print(k, d["whole"][k]["lags"])
