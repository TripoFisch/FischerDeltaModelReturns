"""Audit free and contracted slot alternatives and optical support."""

import sys
from math import pi, sqrt
from pathlib import Path

import numpy as np
from audit import check_stations, inspect, read
from crest import DAM, DEPTH, G
from jet import optical, run_jet, sluice
from measure import LOC, digest
from replay import CASES, HERE, UP, local, match, score, setups, sources, store, summary
from score import first


def controls():
    for a in [0.0001, 0.01, 0.15, 0.299]:
        q, fl, fr = sluice(DEPTH, a)
        assert fl >= fr > 0 and q > 0
        eleft = DEPTH + 0.5 * (q / DEPTH) ** 2 / G
        eright = a + 0.5 * (q / a) ** 2 / G
        assert abs(eleft - eright) < 1e-12
    # Travel 100 mm at 2 m/s from the 75 mm crest, with 10 mm jet thickness.
    stock = np.full_like(LOC, 0.02)
    image = optical([(0.04, 0.01, 2.0), (0.06, 0.01, 2.0)], 0.1, 0.075, stock)
    at = np.flatnonzero(np.isclose(LOC, 2.62))[0]
    assert abs(image[at] - (0.085 - 0.5 * G * 0.05**2)) < 1e-12
    assert np.array_equal(
        stock, optical([(0.04, 0.01, 0.2), (0.06, 0.01, 0.2)], 0.1, 0.075, stock)
    )
    assert not optical(
        [(0.04, 0.01, 2.0), (0.06, 0.01, 2.0)], 0.1, 0.075, stock * 0
    ).any()


def clock(data):
    result = []
    speed = 2 * sqrt(G * DEPTH)
    for key, y in data.items():
        for j in np.flatnonzero(UP):
            t = first(y[:, j])
            assert t is not None
            ideal = float((LOC[j] - DAM) / speed)
            result.append(
                {
                    "bed_mm": int(key),
                    "x_cm": round(LOC[j] * 100),
                    "first_wet_s": t,
                    "ritter_s": ideal,
                    "earlier": bool(t < ideal),
                    "earlier_even_one_frame": bool(t + 0.02 < ideal),
                }
            )
    return result


def compare(base, combined, result):
    if any("failed" in v for v in result.values()):
        return {"failed": True}
    out = {}
    for k in ("45", "75"):
        for field in ("peak_mae_mm", "beyond_mm"):
            out[k + "_" + field] = result[k]["moving"][field] < base[k]["moving"][field]
    roll = summary(list(result.values()))
    assert all(s["moving"]["both_arrived"] == 9 for s in result.values())
    refs = summary(list(base.values()))
    for field in ("mae_mm", "arrival_sample_mae_s", "wet_errors"):
        out[field] = roll[field] <= refs[field]
    return {
        "pass_all": all(out.values()),
        "checks": out,
        "arrival_change_vs_combined_s": roll["arrival_sample_mae_s"]
        - summary(list(combined.values()))["arrival_sample_mae_s"],
    }


def evaluate(cache):
    inspect()
    controls()
    data = sources(cache)
    primary = read(HERE / "scores.json")
    runset = setups()
    results = {}
    detail = {}
    clock_check = clock(data)
    for jet, cc in (("fraction", None), ("ideal", 1.0), ("contracted", pi / (pi + 2))):
        for suffix in (
            ("",)
            if cc is None
            else ("", "_coarse", "_fine", "_half_step", "_fast", "_slow")
        ):
            key = jet + suffix
            arm = "combined" + suffix
            base = "base" if suffix in ("_fast", "_slow") else "base" + suffix
            c = runset[arm]
            rows = {}
            if not suffix:
                detail[jet] = {}
            for k in CASES:
                try:
                    p, o, s = run_jet(float(k) / 1000, c, cc)
                except ArithmeticError as exc:
                    rows[k] = {"failed": str(exc)}
                    continue
                y = data[k]
                m = score(y, p)
                alt = score(y, o)
                if cc is None:
                    match(m, primary["combined"]["cases"][k]["moving"])
                assert m["wet_errors"] == alt["wet_errors"]
                horizon = np.flatnonzero(np.any(p != o, axis=0))
                rows[k] = {
                    "moving": m,
                    "photo_proxy": alt,
                    "state": s,
                    "changed_samples": int(np.count_nonzero(p != o)),
                    "affected_cm": [round(100 * LOC[j]) for j in horizon],
                }
                if not suffix:
                    detail[jet][k] = {"moving": local(y, p), "photo": local(y, o)}
                    check_stations(detail[jet][k]["moving"], m)
                    check_stations(detail[jet][k]["photo"], alt)
            result = summary(list(rows.values()))
            check = compare(primary[base]["cases"], primary[arm]["cases"], rows)
            results[key] = {
                "config": arm,
                "reference": base,
                "contraction": cc,
                "summary": result,
                "decision": check,
                "cases": rows,
            }
            print(key, result, check, flush=True)
    store("jet-scores.json", results)
    store("jet-stations.json", detail)
    store(
        "jet-audit.json",
        {
            "early": clock_check,
            "primary": inspect(),
            "sha256": {
                k: digest(HERE / k)
                for k in (
                    "jet-plan.md",
                    "jet.py",
                    "jet_replay.py",
                    "jet-stations.json",
                    "jet-scores.json",
                    "audit.py",
                    "verified.json",
                )
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate(Path(sys.argv[1]))
