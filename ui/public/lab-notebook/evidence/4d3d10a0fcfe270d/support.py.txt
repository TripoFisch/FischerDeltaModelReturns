"""Negative controls for apparent free-surface changes, kept out of the solver."""

import sys
from pathlib import Path

import numpy as np
from audit import check_hash, read
from crest import bed
from jet import run_jet
from measure import LOC, TIMES, digest
from replay import HERE, match, score, setups, sources, store


def report(observed, p, photo, r):
    delta = photo - p
    active = delta > 0
    gap = p + active * np.maximum(r - bed(LOC, r), 0.0)
    e0 = abs(p - observed)
    e1 = abs(photo - observed)
    dif = e1 - e0
    assert np.array_equal(p > 0.01, photo > 0.01) and np.array_equal(
        p > 0.01, gap > 0.01
    )
    rows = {}
    for j in np.flatnonzero(active.any(axis=0)):
        wet = p[:, j] > 0.01
        w = delta[wet, j]
        errors = p[wet, j] - observed[wet, j]
        assert np.all(delta[~wet, j] == 0)
        rotations = [
            float(1000 * abs(errors + np.roll(w, k)).mean()) for k in range(len(w))
        ]
        assert (
            abs(rotations[0] - 1000 * abs(photo[wet, j] - observed[wet, j]).mean())
            < 1e-9
        )
        rows[str(round(LOC[j] * 100))] = {
            "wet_n": len(w),
            "affected_s": TIMES[active[:, j]].tolist(),
            "wet_time_mae_mm_per_rotation": rotations,
            "better_offsets": sum(v < rotations[0] - 1e-9 for v in rotations[1:]),
            "gap_wet_mm": float(1000 * abs(gap[wet, j] - observed[wet, j]).mean()),
            "depth_wet_mm": float(1000 * abs(errors).mean()),
        }
    checks = {}
    for k, model in (("depth", p), ("optical", photo), ("fixed_gap", gap)):
        m = score(observed, model)
        checks[k] = {
            key: m[key]
            for key in ("mae_mm", "beyond_mm", "beyond_peak_mae_mm", "all_mm")
        }
        checks[k]["affected_mm"] = (
            float(abs(model - observed)[active].mean() * 1000) if active.any() else None
        )
    return {
        "affected": int(active.sum()),
        "improved": int(np.sum(dif[active] < -1e-12)),
        "worse": int(np.sum(dif[active] > 1e-12)),
        "ties": int(np.sum(abs(dif[active]) <= 1e-12)),
        "scores": checks,
        "station_cm": rows,
    }


def evaluate(cache):
    raw = read(HERE / "jet-audit.json")
    for k, v in raw["sha256"].items():
        check_hash(HERE / k, v)
    original = read(HERE / "jet-scores.json")
    data = sources(cache)
    result = {}
    for arm in ("fraction", "ideal", "contracted"):
        rows = {}
        for k, y in data.items():
            r = float(k) / 1000
            prior = original[arm]["cases"][k]
            p, o, state = run_jet(r, setups()["combined"], original[arm]["contraction"])
            match(score(y, p), prior["moving"])
            match(score(y, o), prior["photo_proxy"])
            assert state == prior["state"]
            rows[k] = report(y, p, o, r)
            a = rows[k]
            assert (
                a["affected"]
                == a["improved"] + a["worse"] + a["ties"]
                == prior["changed_samples"]
            )
            print(
                arm,
                k,
                a["improved"],
                a["worse"],
                [round(v["affected_mm"] or 0, 3) for v in a["scores"].values()],
                [
                    (j, b["better_offsets"], b["wet_n"], b["affected_s"])
                    for j, b in a["station_cm"].items()
                ],
                flush=True,
            )
        result[arm] = rows
    store(
        "support.json",
        {
            "controls": result,
            "sha256": {
                k: digest(HERE / k)
                for k in ("support.md", "support.py", "jet-audit.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate(Path(sys.argv[1]))
