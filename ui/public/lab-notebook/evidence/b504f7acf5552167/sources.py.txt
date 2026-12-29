"""Observe routed donor loads at both ends of Holland Cut without changing the solver."""

import argparse
import hashlib
import json
from unittest.mock import patch

import numpy as np

from exchange import CASES, GAUGES, HERE, HOURS, PORTS, split
from gradient import HOL, inputs

TARGETS = {102: [117], 99: [117], 98: [114]}


def capture(case):
    import supply
    from transport_trials import load, qd, receipt, setup, stations, water_check

    inputs()
    control = json.loads((HERE / "gradient.json").read_bytes())[case]
    extra = HERE / (case + "-hol.npz")
    assert hashlib.sha256(extra.read_bytes()).hexdigest() == control["sha256"]
    state = load(case)
    water, src, grid, issue, last, tr, clock, given, held, *_ = state
    water_check(water, receipt(case))
    setup(case, "river", state, False)
    obs = stations("river", case, grid, given, held)
    obs.append(next(x for x in given if x[0] == HOL))
    with patch.object(supply, "TARGETS", TARGETS):
        watch = supply.Ledger(tr, grid)
        rr, series, _, budget = qd.run(
            water, src, grid, issue, last, obs, every=3, start=tr
        )
    assert abs(budget["unaccounted"]) / budget["mass_start"] == control["residual"]
    water_check(water, receipt(case))
    with np.load(PORTS / (case + "-river.npz")) as old, np.load(extra) as ref:
        np.testing.assert_array_equal(old["control"], series[:, :-1])
        np.testing.assert_array_equal(ref["hol"], series[:, -1])
        np.testing.assert_array_equal(ref["t"], clock[rr])
    path = HERE / (case + "-sources.npz")
    np.savez_compressed(
        path, keys=watch.keys, ports=watch.log, totals=watch.totals, t=clock[rr]
    )
    print(case, watch.keys, path.stat().st_size)


def contribution(ports, totals, channels, target, reference):
    values = ports.sum(axis=0)
    full = totals.sum(axis=0)
    k = channels.index(target)
    # The recorded totals include any inputs outside the incident channels.
    # The opposite sign of the target outflow is also available independently.
    remainder = full - values[:, [0, 1, 4, 5]].sum(axis=0)
    atol = np.maximum(1e-5, abs(full) * 1e-9)
    assert (remainder >= -atol).all(), remainder
    np.testing.assert_allclose(values[k, 2:4], full[2:4], rtol=1e-9, atol=1e-5)
    # A node cannot be its own incoming donor on the same substep.
    np.testing.assert_allclose(values[k, 4:], 0, atol=1e-5)
    donors = {
        str(c): v[4:] for c, v in zip(channels, values, strict=True) if c != target
    }
    donors["other"] = remainder[2:]
    np.testing.assert_allclose(sum(donors.values()), full[2:], rtol=1e-9, atol=1e-5)
    exchange = split(values[k, [2, 3, 0, 1]], reference)
    return donors, exchange


def totals(node, keys, ports, total, observed, hours):
    use = keys[:, 0] == node
    channels = keys[use, 1].tolist()
    width = int(4 * hours)
    rows = {}
    n = 0
    supported = 0
    amounts = {}
    for a in range(0, len(observed), width):
        b = min(a + width, len(observed))
        sample = observed[a:b]
        valid = int(np.isfinite(sample).sum())
        ref = float(np.nanmean(sample)) if valid else None
        group = slice(3 * a, 3 * b)
        donors, net = contribution(
            ports[group, use], total[group], channels, TARGETS[node][0], ref
        )
        n += valid
        supported += (b - a) / 4 if valid else 0
        for key, x in net.items():
            amounts[key] = amounts.get(key, 0.0) + x
        for donor, (volume, load) in donors.items():
            row = rows.setdefault(
                donor,
                {"volume": 0.0, "load": 0.0, "matched_volume": 0.0, "excess": 0.0},
            )
            row["volume"] += volume
            row["load"] += load
            if valid:
                row["matched_volume"] += volume
                row["excess"] += load - volume * ref
    ranking = sorted(((row["excess"], key) for key, row in rows.items()), reverse=True)
    lead = None
    if n and ranking[0][0] > max(1e-5, ranking[1][0]) and ranking[0][1] != "other":
        lead = ranking[0][1]
    return {
        "leading": lead,
        "pairs": n,
        "supported_h": supported,
        "net": amounts,
        "donors": rows,
    }


def run(case):
    path = HERE / (case + "-sources.npz")
    with np.load(path) as src, np.load(GAUGES / (case + "-arrival.npz")) as g:
        np.testing.assert_array_equal(src["t"], g["t"])
        keys, flux, mixed, hol = src["keys"], src["ports"], src["totals"], g["hol"]
    assert flux.shape == (3 * len(hol), len(keys), 6) and mixed.shape == (
        len(flux),
        3,
        4,
    )
    assert np.isfinite(flux).all() and np.isfinite(mixed).all()
    result = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    for i, node in enumerate(TARGETS):
        grouped = {str(h): totals(node, keys, flux, mixed[:, i], hol, h) for h in HOURS}
        names = {v["leading"] for v in grouped.values()}
        result[str(node)] = {
            "groups": grouped,
            "consistent": names.pop() if len(names) == 1 else None,
            "positive_all": all(
                v["net"].get("excess", 0) > 0 for v in grouped.values()
            ),
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", choices=CASES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    inputs()
    if args.capture:
        capture(args.capture)
    else:
        results = {case: run(case) for case in CASES}
        dest = HERE / "sources.json"
        if args.check:
            assert results == json.loads(dest.read_bytes())
        else:
            dest.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
        for k, v in results.items():
            print(
                k,
                [
                    (node, v[str(node)]["consistent"], v[str(node)]["positive_all"])
                    for node in TARGETS
                ],
            )
