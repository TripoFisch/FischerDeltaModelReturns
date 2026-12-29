"""Independent checks of the lab plot audits, pooled loss and transfer controls."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(path):
    f = Path(path)
    assert f.name == path
    b = f.read_bytes()
    if f.suffix in (".py", ".md", ".json", ".sha256"):
        b = b.replace(b"\r\n", b"\n")
    return sha256(b).hexdigest()


def locks():
    manifests = sorted(Path().glob("*.sha256"))
    for file in manifests:
        for line in file.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(name) == h, name
    print(len(manifests), "registered manifests verified")


def audits():
    a = read("vectors")
    assert a["identity"] == digest("angles.sha256")
    series = list(a["independent"].values())
    assert len(series) == 6 and a["pairs"] == 24
    assert all(
        t["flow_check_ok"] and t["max_marker_center_fraction"] < 1 for t in series
    )
    assert sum(len(t["angle_conflicts"]) for t in series) == 2
    assert sum(len(t["loss_ratio_inconsistent_indices"]) for t in series) == 1
    assert not a["independent"]["inserts_2_head_1"]["angle_check_ok"]
    assert a["independent"]["inserts_0_head_1"]["loss_ratio_inconsistent_indices"] == [
        0
    ]
    print(
        "24 whole-system readings, two conflicting angles and one loss-ratio conflict retained."
    )


def scores(s, torque=False):
    q = read(s)
    assert q["identity"] == digest(s + ".sha256")
    tests = 0
    for values in q["by_inserts"].values():
        group = values["tests"] if torque else values
        joined = {
            k: (group[k] if torque else group[k]["cases"])
            for k in ("low", "high", "all")
        }
        for k, r in joined["all"].items():
            subsets = [joined[key][k] for key in ("low", "high")]
            expected = np.sqrt(np.mean([u["rmse"] ** 2 for u in subsets]))
            assert abs(expected - r["rmse"]) < 1e-12
            assert abs(r["bias"] - np.mean([u["bias"] for u in subsets])) < 1e-12
            assert min(r["single_deletion_rmse_range"]) <= expected + 1.0e-12
            assert max(r["single_deletion_rmse_range"]) >= expected - 1.0e-12
            assert (
                abs(r["bias"]) <= r["mae"] + 1.0e-12 and r["mae"] <= expected + 1.0e-12
            )
            tests += 1
    print(s, tests, "pooled loss, signed error and deletion checks.")
    return q


def main():
    locks()
    assert read("learned")["n"] == 27 and read("learned")["identity"] == digest(
        "acquire.sha256"
    )
    audits()
    t = scores("transfer")["by_inserts"]["0"]["all"]["cases"]
    assert (
        t["series_height"]["rmse"]
        > t["calibrated"]["rmse"]
        > t["fixed"]["rmse"]
        > t["series_opening_measurement"]["rmse"]
    )
    follow = scores("torque", True)
    assert not follow["head_candidates"]
    for i in ("0", "2", "4"):
        x = follow["by_inserts"][i]["tests"]["all"]
        assert abs(x["raw_series"]["rmse"] - scores_for(i)) < 1.0e-12
    tests = follow["by_inserts"]["0"]["tests"]
    assert (
        tests["high"]["conduit_plate_weight"]["rmse"]
        > tests["high"]["raw_plain"]["rmse"]
    )
    assert (
        tests["all"]["conduit_plate_weight"]["rmse"] < tests["all"]["raw_plain"]["rmse"]
    )
    assert tests["all"]["raw_plain"]["rmse"] < t["series_opening_measurement"]["rmse"]
    print(
        "No transferable loss law passed. Unobserved gate-specific and station forecast skills remain unsupported."
    )


def scores_for(i):
    return read("transfer")["by_inserts"][i]["all"]["cases"][
        "series_opening_measurement"
    ]["rmse"]


if __name__ == "__main__":
    main()
