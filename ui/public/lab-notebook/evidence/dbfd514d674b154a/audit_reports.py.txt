"""Small archived evidence checks and independent synthetic transfer controls."""

import json
from pathlib import Path

import numpy as np
from face import candidates, controls
from inlet import taper
from native import Mouths

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def arithmetic():
    # One fully wet edge with opposing flows through different sections.
    q = np.array([[[0.4, -0.8]]])
    depths = np.array([[[3.0, 8.0]]])
    c = Mouths(
        "synthetic",
        np.array([3600]),
        0,
        3600,
        [10],
        np.array([0]),
        np.array([80.0]),
        q,
        q * 0.0,
        depths,
        np.array([[77.0]]),
        None,
        None,
        None,
    ).lock()
    p, n, _, _, area, mid = controls(c)
    np.testing.assert_allclose(area, [[440.0]])
    np.testing.assert_allclose((p - n) - mid, [[80 * (0.4 + 0.8) * (3.0 - 8.0) / 12.0]])
    trial = next(v for v in candidates(c) if v.name == "reciprocal")
    np.testing.assert_allclose(trial.up * trial.down, 1.0, atol=1e-12)
    np.testing.assert_allclose(trial.up * p - trial.down * n, c.target, atol=1e-12)
    assert not trial.rejected.any()
    s = taper(np.array([2.0, 3.0]), np.array([0.5, 1.0]), np.array([0.0, 0.0]), 1.0, 1.0, 0.99)
    assert s["valid"] and s["moment_error_m2_s"] < 1e-10


def archived():
    primary = load("trials")["primary"]["methods"]
    assert primary["reciprocal"]["face_pass"]
    for name in ("scale", "quartic", "sextic", "least_energy"):
        assert not primary[name]["face_pass"]
    assert load("trials")["later"]["methods"]["reciprocal"]["unserved"] == 1
    second = load("reversals")["issued_sturgeon"]
    assert not second["reverse"]["face_pass"] and second["reverse"]["conditional_face_pass"]
    assert not second["uniform"]["conditional_face_pass"]
    assert not load("hydro")["uniform"]["pass"]
    assert not load("bounded")["success"] and len(load("cuts")) == 8
    for c in load("cuts").values():
        short = (c["prescribed_m3_s"] - c["outward_limit_m3_s"]) * (
            1 if c["positive_outward"] else -1
        )
        assert short > 1e-5 and abs(short - c["shortfall_m3_s"]) < 1e-8
    assert not load("defer")["storage"]["capacity_pass"]
    assert not load("reach_storage")["full"]["capacity_pass"]
    storage = load("reach_storage")["transient"]
    assert storage["capacity_pass"] and storage["ending_m3"] < 1e-8
    assert not load("capped")["success"] and not load("fragile")["success"]
    final = load("tight")
    assert final["conditional_pass"] and final["hours"] == 336 and not final["withheld"]
    assert final["pressure_failures"] > 0 and final["turns"] > 0
    assert final["cell_max"] < 0.01 and final["relative_peak"] < 1.01
    for key in ("primary", "later"):
        m = load("mouths")[key]
        assert m["max_mouth_residual_m3_s"] < 1e-7
        assert len(m["by_channel"]) == 25 and sum(c["edges"] for c in m["by_channel"]) == 36
        for side in ("before", "after"):
            avg = sum(c[side + "_m3_s"]["mean"] for c in m["by_channel"])
            assert abs(avg - m[side]["mean"]) < 1e-8
        assert m["wrong_if_midpoint_reused"]["rms"] > m["legacy_unchanged"]["rms"]
    receipt = load("archive")
    assert receipt["unchanged_source"] and all(receipt["fallback_checks"].values())
    assert receipt["cell_hours"] == 336 * 14899 and receipt["signed_edge_hours"] == 336 * 20519
    for name in ("salt", "temp"):
        item = receipt["scalars"][name]
        assert item["balance_error"]["max_abs"] < 1e-7 and item["final_stored_proxy"] == 0.0


if __name__ == "__main__":
    arithmetic()
    archived()
    print("Signed shape, wet capacity, rollback, water and proxy budgets checked.")
