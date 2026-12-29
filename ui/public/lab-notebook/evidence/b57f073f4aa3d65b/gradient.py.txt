"""Replay the exact control and read Holland Cut alongside the ten existing stations."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from exchange import CASES, GAUGES, HERE, PORTS, ROOT, STATION, verify

HOL = "Holland Cut near Bethel Island"
OFFSETS = (0, 6, 12, 24)


def inputs():
    verify()
    for name, digest in json.loads(
        (HERE / "gradient-inputs.json").read_bytes()
    ).items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def capture(case):
    from extract import pair_guide
    from transport_trials import load, qd, receipt, setup, stations, water_check

    inputs()
    state = load(case)
    water, src, grid, issue, last, tr, clock, given, held, *_ = state
    water_check(water, receipt(case))
    setup(case, "river", state, False)
    obs = stations("river", case, grid, given, held)
    pos = [name for name, *_ in given].index(HOL)
    name, channel, x = given[pos]
    assert grid.channel_ids[channel] == 117 and 0 < x < grid.net.length[channel]
    expected = json.loads((PORTS / "transport.json").read_bytes())[case + "-river"]
    rr, series, _, budget = qd.run(
        water, src, grid, issue, last, obs + [given[pos]], every=3, start=tr
    )
    water_check(water, receipt(case))
    residual = abs(budget["unaccounted"]) / budget["mass_start"]
    assert residual == expected["runs"]["control"]["relative_budget"] < 1e-6
    with np.load(PORTS / (case + "-river.npz")) as old:
        np.testing.assert_array_equal(old["control"], series[:, :-1])
    warm = json.loads(Path(case + "-warm.json").read_bytes())
    truth = Path(case + "-truth.npz")
    assert hashlib.sha256(truth.read_bytes()).hexdigest() == warm["truth"]
    with np.load(truth) as observed:
        actual, options = pair_guide(
            observed["time"], observed["values"][:, pos], clock[issue], clock[rr]
        )
    with np.load(GAUGES / (case + "-arrival.npz")) as prior:
        np.testing.assert_array_equal(clock[rr], prior["t"])
        np.testing.assert_array_equal(actual, prior["hol"])
        np.testing.assert_array_equal(options, prior["options"])
    # Only the additional sample is needed to reproduce the score. The matched
    # measurements and other predictions are already archived with their hashes.
    dest = HERE / (case + "-hol.npz")
    np.savez_compressed(dest, t=clock[rr], hol=series[:, -1], x=x, residual=residual)
    print(case, name, x, residual, hashlib.sha256(dest.read_bytes()).hexdigest())


def summarize(e):
    return {"bias": float(np.mean(e)), "rmse": float(np.sqrt(np.mean(e**2)))}


def compare(hol, bacon, h_obs, b_obs, h_hold, b_hold, hours):
    delay = hours * 4
    upstream = slice(None, -delay or None)
    downstream = slice(delay, None)
    use = np.isfinite(h_obs[upstream]) & np.isfinite(b_obs[downstream])
    count = int(use.sum())
    result = {"count": count, "support": count >= 24, "hours": hours}
    if count == 0:
        return result
    u, d = hol[upstream][use], bacon[downstream][use]
    a, b = h_obs[upstream][use], b_obs[downstream][use]
    e1, e2 = u - a, d - b
    diff = (d - u) - (b - a)
    np.testing.assert_allclose(e1 + diff, e2, rtol=1e-10, atol=1e-9)
    result.update(
        hol=summarize(e1),
        bacon=summarize(e2),
        change=summarize(diff),
        modeled=float(np.mean(d - u)),
        observed=float(np.mean(b - a)),
    )

    result["hold_hol"] = summarize(h_hold - a) if np.isfinite(h_hold) else None
    result["hold_bacon"] = summarize(b_hold - b) if np.isfinite(b_hold) else None
    if count >= 24:
        left, right = abs(e1.mean()), abs(diff.mean())
        if np.isclose(left, right):
            result["larger"] = "tie"
        else:
            result["larger"] = "Holland" if left > right else "change"
        result["direction"] = int(np.sign(e2.mean()))
    return result


def evaluate(case):
    info = json.loads((GAUGES / (case + "-river.json")).read_bytes())
    j = info["runs"]["control"]["stations"].index(STATION)
    path = HERE / (case + "-hol.npz")
    with (
        np.load(path) as extra,
        np.load(GAUGES / (case + "-arrival.npz")) as prior,
        np.load(PORTS / (case + "-river.npz")) as control,
        np.load(GAUGES / (case + "-river.npz")) as original,
    ):
        np.testing.assert_array_equal(extra["t"], prior["t"])
        np.testing.assert_array_equal(extra["t"], original["t"])
        assert np.isfinite(extra["hol"]).all()
        assert float(extra["residual"]) < 1e-6
        rows = [
            compare(
                extra["hol"],
                control["control"][:, j],
                prior["hol"],
                original["actual"][:, j],
                prior["options"][0],
                original["baselines"][j, 0],
                h,
            )
            for h in OFFSETS
        ]
        values = {(r.get("larger"), r.get("direction")) for r in rows}
        decision = "unresolved"
        if all(r["support"] for r in rows) and len(values) == 1:
            winner, direction = values.pop()
            if direction and winner != "tie":
                decision = winner
        return {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "x_m": float(extra["x"]),
            "residual": float(extra["residual"]),
            "rows": rows,
            "priority": decision,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", choices=CASES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    inputs()
    if args.capture:
        capture(args.capture)
    else:
        summaries = {k: evaluate(k) for k in CASES}
        dest = HERE / "gradient.json"
        if args.check:
            assert summaries == json.loads(dest.read_bytes())
        else:
            dest.write_text(json.dumps(summaries, allow_nan=False, indent=2) + "\n")
        for k, v in summaries.items():
            print(k, v["priority"])
            for row in v["rows"]:
                if row["support"]:
                    print(
                        row["hours"],
                        row["count"],
                        *(round(row[z]["bias"], 1) for z in ("hol", "change", "bacon")),
                    )
