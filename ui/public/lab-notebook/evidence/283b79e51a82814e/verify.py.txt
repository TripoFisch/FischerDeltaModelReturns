"""Independent storage, threshold and analytic checks of the reduced equations."""

import sys
from pathlib import Path

import numpy as np
from flume import DAM, DEPTH, MODES, G, advance, bed
from measure import HERE, digest, records, save, verify_paper
from score import AFTER, DOWN, KEEP, evaluate


def controls():
    out = {}
    for mode in MODES:
        convergence = {}
        for dx in (0.02, 0.01, 0.005):
            x = (np.arange(round(6 / dx)) + 0.5) * dx
            z = bed(x, 0.075)
            m = np.zeros(len(x) + (mode != "hll"))
            for h0 in (0.15, 0.03):
                h = np.maximum(0.0, h0 - z)
                q, u, f, _n, low = advance(h, m, z, dx, 0.2, mode, 1.0, True)
                assert abs(q - h).max() < 1.0e-9 and abs(u).max() < 1.0e-8
                assert f == 0.0 and low >= -1e-10
            # Flat constant-width Ritter rarefaction, before either end matters.
            t = 0.3
            c = np.sqrt(G * DEPTH)
            xx = (x - DAM) / t
            exact = np.where(
                xx < -c, DEPTH, np.where(xx < 2 * c, (2 * c - xx) ** 2 / (9 * G), 0.0)
            )
            q, u, f, _n, low = advance(
                np.where(x < DAM, DEPTH, 0.0),
                m,
                np.zeros_like(z),
                dx,
                t,
                mode,
                1.0,
                True,
            )
            err = np.abs(q - exact)
            active = (xx >= -c) & (xx <= 2 * c)
            assert abs(dx * q.sum() - DAM * DEPTH) < 1e-9 and low >= -1e-10
            convergence[str(dx)] = {
                "fan_mae_mm": float(1000 * err[active].mean()),
                "max_mm": float(1000 * err.max()),
                "front_10mm_m": float(x[q > 0.01].max()),
            }
        out[mode] = convergence
    return out


def summarize(result):
    out = {}
    for config, runs in result.items():
        modes = {}
        for mode in MODES:
            cases = [s[mode] for s in runs.values()]
            assert all("failed" not in s for s in cases)
            q = [d["moving"] for d in cases]
            for s in cases:
                state = s["state"]
                assert state["max_budget_m3"] < 1e-9 and state["min_depth_m"] >= -1e-10
                assert 0 <= state["out_m3"] <= state["initial_m3"]
            modes[mode] = {
                "mae_mm": float(np.mean([d["mae_mm"] for d in q])),
                "downstream_mm": float(np.mean([d["downstream_mm"] for d in q])),
                "peak_mae_mm": float(np.mean([d["peak_mae_mm"] for d in q])),
                "wet_misses": sum(d["wet_errors"] for d in q),
                "paired_arrivals": sum(d["both_arrived"] for d in q),
                "wet_time_mae_s": float(
                    np.average(
                        [d["arrival_sample_mae_s"] for d in q],
                        weights=[d["both_arrived"] for d in q],
                    )
                ),
                "early_mm": float(np.mean([d["early_mm"] for d in q])),
                "late_mm": float(np.mean([d["late_mm"] for d in q])),
                "max_budget_m3": max(d["state"]["max_budget_m3"] for d in cases),
            }
        out[config] = modes
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    c = Path(sys.argv[1])
    records(c)
    verify_paper(c)
    assert KEEP.sum() == 17 and DOWN.sum() == 9 and AFTER.sum() == 4
    checks = controls()
    print(checks, flush=True)
    result = evaluate(c)
    out = {
        "ritter": checks,
        "summary": summarize(result),
        "products": {
            name: digest(HERE / name)
            for name in ("sources.json", "scores.json", "stations.json")
        },
        "scripts": {
            p.name: digest(p)
            for p in [
                HERE / k for k in ("measure.py", "flume.py", "score.py", "verify.py")
            ]
        },
    }
    save("verified.json", out)
    for k, w in out["summary"].items():
        print(k, {m: round(s["mae_mm"], 3) for m, s in w.items()})
