"""Marginal post-issue sensitivity to each bed and to both ends of the reach."""

import json
import sys
from itertools import permutations
from pathlib import Path

import anchor
import numpy as np
import replay
from river_events import SPECS, event, observations
from separate import MODES

AREAS = ("home", "adjacent", "far")


def marginal(profiles):
    x = np.asarray(profiles, dtype=float)
    if x.shape[0] != 10 or not np.isfinite(x).all() or x.min() < 0:
        raise ValueError("Invalid source trials")
    avg = np.zeros((3, *x.shape[1:]))
    for order in permutations(range(3)):
        mask = 0
        for i in order:
            nxt = mask | (1 << i)
            avg[i] += (x[nxt] - x[mask]) / 6
            mask = nxt
    values = {"suspended": x[0], **dict(zip(AREAS, avg, strict=True))}
    np.testing.assert_allclose(sum(values.values()), x[7], atol=1e-8)
    values["nonadditivity"] = x[7] - x[0] - sum(x[k] - x[0] for k in (1, 2, 4))
    # Conditional marginal at each port, with both non-adjacent sources on.
    values["up_port"] = 0.5 * ((x[8] - x[5]) + (x[7] - x[9]))
    values["down_port"] = 0.5 * ((x[9] - x[5]) + (x[7] - x[8]))
    np.testing.assert_allclose(
        values["up_port"] + values["down_port"], x[7] - x[5], atol=1e-8
    )
    return values


def group(y, q, source, profiles, hold):
    if not q.any():
        return {"n": 0}
    main = profiles[7, q]
    actual = y[q]
    result = {
        "n": len(actual),
        "observed": actual.mean(),
        "original": main.mean(),
        "means": {k: z[q].mean() for k, z in source.items()},
        "scores": {
            mode: anchor.mud.errors(x[q], actual)
            for mode, x in zip(MODES, profiles, strict=True)
        },
    }
    if hold is not None:
        result["scores"]["hold"] = anchor.mud.errors(np.full_like(actual, hold), actual)
    total = main.sum()
    result["fraction_local"] = source["home"][q].sum() / total if total > 0 else None
    return result


def capacity(trace, info, ix):
    """Integrate directed port volumes as [into reach, out of reach], both in m3."""
    if len(trace) != len(info) or len(ix) != len(trace):
        raise ValueError("Clock mismatch")
    a = trace[ix]
    b = info[ix]
    if not len(a):
        return {"steps": 0}
    req, got, limited, up, down = b.T
    np.testing.assert_array_equal(got, a[:, 0])
    return {
        "steps": len(a),
        "requested_kg": req.sum(),
        "released_kg": got.sum(),
        "limited_steps": int(limited.sum()),
        "missed_fraction": (req - got).sum() / req.sum() if req.sum() else None,
        "deposited_kg": a[:, 1].sum(),
        "stock_range_kg": [a[:, 2].min(), a[:, 2].max()],
        "mean_shear_Pa": a[:, 3].mean(),
        "mean_suspended_kg": a[:, 4].mean(),
        "up_m3": [np.maximum(0, up).sum() * 300, np.maximum(0, -up).sum() * 300],
        "down_m3": [np.maximum(0, -down).sum() * 300, np.maximum(0, down).sum() * 300],
    }


def get(folder, d, times):
    states = {}
    profiles = []
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    for mode in MODES:
        states[mode] = state = json.loads((folder / f"{d}-{mode}.json").read_bytes())
        if (
            state["source"] != ref["input_sha256"]
            or state["water"] != ref["water_sha256"]
            or abs(state["local"]["error_kg"]) > 1e-5
            or state["closure"]["relative_error"] > 1e-7
        ):
            raise ValueError("Source or budget changed")
        with np.load(folder / f"{d}-{mode}.npz") as blob:
            assert blob["sites"].tolist() == list(SPECS)
            np.testing.assert_array_equal(blob["times"], times)
            profiles.append(blob["ssc"].astype(float))
            if mode == "both":
                trace = blob["trace"]
    base = states["both"]
    assert base["channel_hash"] == ref["sediment"]["channel_sha256"]
    assert all(state["issue"] == base["issue"] for state in states.values())
    with np.load(folder / f"{d}-capacity.npz") as z:
        np.testing.assert_array_equal(
            z["clock"], np.arange(ref["issue"] + 300, times[-1] + 1, 300)
        )
        info = z["info"]
    ports = json.loads((folder / f"{d}-arms.json").read_bytes())
    assert len(info) == 3 * len(times)
    return np.stack(profiles), trace, info, states, ports


def run(archive, folder):
    cases = {(d, s): v for d, s, v in observations(archive) if d in replay.DATES}
    output = {}
    counts = []
    for d in replay.DATES:
        t = cases[d, "OH4"][0][100:]
        profiles, trace, info, checks, ports = get(folder, d, t)
        contrib = marginal(profiles)
        mask = np.ones(len(t), dtype=bool)
        ssc = {}
        signals = {}
        for i, s in enumerate(SPECS):
            ticks, raw, obs, flow, _ = cases[d, s]
            np.testing.assert_array_equal(t, ticks[100:])
            source = {k: z[:, i] for k, z in contrib.items()}
            y = obs[100:]
            l = event(raw[100:], 6)[0]
            keep = np.isfinite(y)
            prior = obs[:100][np.isfinite(obs[:100])]
            hold = prior[-1] if len(prior) else None
            groups = {
                "all": keep,
                "early": keep & (np.arange(len(t)) < 672),
                "late": keep & (np.arange(len(t)) >= 672),
                "high": l > 0,
                "ordinary": l == 0,
                "sustained": l == 4,
            }
            if flow is not None:
                measured = flow[100:]
                groups.update(
                    positive=keep & (measured > 0),
                    negative=keep & (measured < 0),
                    high_positive=(l > 0) & (measured > 0),
                    high_negative=(l > 0) & (measured < 0),
                    high_missing=(l > 0) & ~np.isfinite(measured),
                )
            if s == "OH4":
                x = 0.3048 * SPECS[s]["distance"] / ports["length_m"]
                assert 0 <= x <= 1
                q = info[2::3, 3:] @ np.array([1 - x, x])
                groups.update(
                    modeled_positive=keep & (q > 0), modeled_negative=keep & (q < 0)
                )
                limits = {"entire": mask, **groups}
                if (l == 4).any():
                    limits["through_last_sustained"] = (
                        np.arange(len(t)) <= np.flatnonzero(l == 4)[-1]
                    )
                signals = {
                    k: capacity(trace, info, np.repeat(ix, 3))
                    for k, ix in limits.items()
                }
            ssc[s] = {
                k: group(y, ix, source, profiles[:, :, i], hold)
                for k, ix in groups.items()
            }
        fate = ssc["OH4"]["sustained"]
        if fate["n"]:
            effect = fate["fraction_local"]
            loss = signals["through_last_sustained"]["missed_fraction"]
            counts.append(
                bool(
                    effect is not None
                    and effect >= 0.5
                    and loss is not None
                    and loss >= 0.1
                )
            )
        output[d] = {
            "ports": ports,
            "control": checks,
            "stations": ssc,
            "home_bed": signals,
        }
    summary = {}
    for name in ("all", "early", "late", "high", "ordinary", "sustained"):
        summary[name] = {}
        for paired in (False, True):
            matched = [
                (s, p[name]["scores"])
                for item in output.values()
                for s, p in item["stations"].items()
                if p[name]["n"] and (not paired or "hold" in p[name]["scores"])
            ]
            choices = (*MODES, "hold") if paired else MODES
            summary[name]["paired" if paired else "full"] = {
                mode: anchor.weights((s, z[mode]) for s, z in matched)
                for mode in choices
            }
    return {
        "supported_periods": len(counts),
        "home_explanation": len(counts) >= 2 and all(counts),
        "summary": summary,
        "details": output,
    }


if __name__ == "__main__":
    r = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(r, indent=2, allow_nan=False) + "\n")
    print(r["home_explanation"])
    for d, x in r["details"].items():
        print(d, x["ports"], x["home_bed"]["entire"])
        j = x["stations"]["OH4"]["sustained"]
        if j["n"]:
            print(
                "sustained",
                j["n"],
                j["observed"],
                j["original"],
                j["means"],
                x["home_bed"]["through_last_sustained"]["missed_fraction"],
            )
