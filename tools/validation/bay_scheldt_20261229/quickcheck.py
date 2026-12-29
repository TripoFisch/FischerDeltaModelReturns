"""Offline validation without any gauge files or modeling dependencies."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np


def digest(name):
    return sha256(Path(name).read_bytes()).hexdigest()


def read(key):
    return json.loads(Path(key + ".json").read_bytes())


def verify_frozen():
    assert read("decision")["lock"] == digest("freeze.sha256")
    for row in Path("freeze.sha256").read_text().splitlines():
        sha, file = row.split("  ", 1)
        assert Path(file).name == file and sha == digest(file)
    src = read("sources")
    assert (
        src["atlas"]["bisected"]["section_count"]
        > src["atlas"]["unchanged"]["section_count"]
    )
    for label, obj in src["atlas"].items():
        assert abs(obj["at_zero"]["total_area_m2"] - 313794400) < 1.0e-3, label
        assert abs(obj["at_zero"]["total_m3"] - 2769778168) < 1.0, label
    for f, item in read("reserved").items():
        assert f.startswith(("spring-", "autumn-"))
        assert item["body"]["Locatie"]["Code"] in f
        assert item["limit"] == 5000000 and item["url"].startswith("https://")
    print(
        "Frozen code, registrations, request receipts and original bed moments verified."
    )


def metrics(a):
    n, s, abs_error, sq = a.sum(axis=-2).transpose(2, 0, 1)
    assert np.all(n > 0)
    mean = s / n
    return {
        "n": n,
        "bias": mean,
        "mae": abs_error / n,
        "rmse": np.sqrt(sq / n),
        "centered": np.sqrt(np.maximum(0.0, sq / n - mean**2)),
    }


def qcheck(body, current):
    h = body["hydraulics"]
    ref = current["hydraulics"]
    return (
        body["minimum_coverage"] >= 0.9
        and body["minimum_strict_coverage"] >= 0.9
        and h["starts"] == ref["starts"]
        and h["first_closed"] == ref["first_closed"]
        and h["net_storage_fraction_prism"] < 0.001
        and h["max_abs_flow_shut_m3s"] < 0.01
        and min(h["worst_signed_power_w"], h["pool_worst_signed_power_w"]) >= -1
        and h["min_channel_average_section_m2"] > 0.0
        and h["min_pool_volume_m3"] >= 0.0
    )


def paired(values, test):
    v = values[test]
    return all(
        np.all(v <= 1.05 * values[k])
        and np.all(v.mean(axis=0) <= 0.99 * values[k].mean(axis=0))
        for k in ("current", "span")
    )


def stable(a, b):
    return (
        np.max(abs(a - b)) < 0.05 and max(abs(a.mean(axis=0) - b.mean(axis=0))) < 0.02
    )


def verify():
    result = read("decision")
    outcomes = []
    sensitivity = []
    total = 0
    for window, row in result["periods"].items():
        if "failure" in row:
            assert not row["valid"] and not row["robust_when_blocked"]
            outcomes.append(False)
            sensitivity.append(False)
            print(window, row["failure"], "unsupported")
            continue
        assert digest(row["moments"]) == row["sha256"]
        arrays = dict(np.load(row["moments"], allow_pickle=False))
        check = True
        robust = True
        history = []
        for step in ("300", "150"):
            model = read("models-" + window + "-" + step)
            report = row["steps"][step]
            cube = {}
            for label, item in model.items():
                if "failure" in item:
                    continue
                moments = arrays[f"{step}_{label}"]
                assert moments.shape == (3, 2, 14, 4)
                cube[label] = moments
                targets = metrics(moments)
                total += 1
                for j, clock in enumerate(result["prespecified_masks"]):
                    for i, site in enumerate(result["station_order"]):
                        given = item["stations"][site][clock]
                        for key, q in targets.items():
                            assert abs(given[key] - q[i, j]) < 1.0e-9, (
                                window,
                                step,
                                label,
                                key,
                            )
                    assert (
                        abs(item["mean_rmse"][clock] - targets["rmse"][:, j].mean())
                        < 1.0e-9
                    )
            if report.get("missing_primary"):
                check = robust = False
                continue
            v = {k: metrics(a)["rmse"] for k, a in cube.items()}
            history.append(v)
            for name in ("candidate", "bisected"):
                met = paired(v, name) and np.all(
                    v[name].mean(axis=0) < v["exterior"].mean(axis=0)
                )
                met = met and qcheck(model[name], model["current"])
                assert bool(met) == report[name]["accepted"]
                check &= bool(met)
                blocked = []
                for width in (1, 3):
                    for lo in range(15 - width):
                        index = np.array(
                            [n for n in range(14) if not lo <= n < lo + width]
                        )
                        masked = {
                            k: metrics(a[:, :, index, :])["rmse"]
                            for k, a in cube.items()
                        }
                        good = paired(masked, name)
                        test = report[name]["blocked_checks"][f"{lo + 1}_{width}"]
                        assert good == all(
                            i["accepted"] for x in test.values() for i in x.values()
                        )
                        blocked.append(good)
                assert (
                    len(blocked) == 26
                    and all(blocked) == report[name]["blocked_robust"]
                )
                robust &= all(blocked)
            check &= stable(v["candidate"], v["bisected"])
            print(
                window,
                step,
                "s",
                *[
                    f"{k} {v[k][:, 0].mean() * 100:.3f} cm"
                    for k in ("current", "span", "candidate", "bisected")
                ],
            )
        if len(history) == 2:
            for name in ("candidate", "bisected"):
                check &= stable(history[0][name], history[1][name])
        assert (
            bool(check) == row["valid"] and bool(robust) == row["robust_when_blocked"]
        )
        outcomes.append(bool(check))
        sensitivity.append(bool(robust))
    assert len(outcomes) == 2 and all(outcomes) == result["transferred"]
    assert all(sensitivity) == result["robust"]
    print(
        total,
        "scored records verified. Primary transfer",
        all(outcomes),
        "robust across omissions",
        all(sensitivity),
    )


if __name__ == "__main__":
    verify_frozen()
    verify()
