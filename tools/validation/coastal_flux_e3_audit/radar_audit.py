"""Independent retained-pair radar arithmetic; imports no producer metrics."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class Checks:
    def __init__(self):
        self.count = 0
        self.maximum = 0.0
        self.failures = []

    def same(self, key, actual, expected):
        self.count += 1
        if expected is None or isinstance(expected, (bool, str)):
            ok = actual == expected
        else:
            error = abs(actual - expected)
            self.maximum = max(self.maximum, float(error))
            ok = np.isclose(actual, expected, atol=1e-10, rtol=1e-11)
        if not ok:
            self.failures.append({"key": key, "actual": actual, "expected": expected})


def correlation(observed, predicted):
    a, b = observed - observed.mean(), predicted - predicted.mean()
    cross = np.sum(a.real * b.imag - a.imag * b.real)
    dot = np.sum(a.real * b.real + a.imag * b.imag)
    norm = np.sqrt(np.sum(a.real**2 + a.imag**2) * np.sum(b.real**2 + b.imag**2))
    if norm == 0:
        return None, None
    return float(np.hypot(dot, cross) / norm), float(np.degrees(np.arctan2(cross, dot)))


def scores(observed, predicted):
    assert observed.shape == predicted.shape and observed.size
    assert np.isfinite(observed).all() and np.isfinite(predicted).all()
    dx, dy = predicted.real - observed.real, predicted.imag - observed.imag
    speed_o = np.hypot(observed.real, observed.imag)
    speed_p = np.hypot(predicted.real, predicted.imag)
    eligible = (speed_o >= 0.1) & (speed_p > 0)
    cross = (
        observed.real[eligible] * predicted.imag[eligible]
        - observed.imag[eligible] * predicted.real[eligible]
    )
    dot = (
        observed.real[eligible] * predicted.real[eligible]
        + observed.imag[eligible] * predicted.imag[eligible]
    )
    magnitude, angle = correlation(observed, predicted)
    return {
        "pairs": len(observed),
        "vector_rmse_mps": float(np.sqrt(np.sum(dx * dx + dy * dy) / len(dx))),
        "east_bias_mps": float(np.mean(dx)),
        "north_bias_mps": float(np.mean(dy)),
        "speed_bias_mps": float(np.mean(speed_p - speed_o)),
        "speed_mae_mps": float(np.mean(np.abs(speed_p - speed_o))),
        "demeaned_complex_correlation_magnitude": magnitude,
        "demeaned_complex_correlation_angle_degrees": angle,
        "direction_pairs": int(eligible.sum()),
        "direction_mae_degrees": float(
            np.mean(np.abs(np.degrees(np.arctan2(cross, dot))))
        )
        if eligible.any()
        else None,
    }


def anomaly(values, columns, count):
    sizes = np.bincount(columns, minlength=count)
    sums = np.bincount(
        columns, weights=values.real, minlength=count
    ) + 1j * np.bincount(columns, weights=values.imag, minlength=count)
    means = np.divide(sums, sizes, out=np.zeros(count, complex), where=sizes > 0)
    return values - means[columns]


def epoch(value):
    return datetime.fromisoformat(value).timestamp()


def panel(data, expected, plan, check, label):
    panels = 0
    variants = {
        k.removeprefix("model_"): data[k] for k in data if k.startswith("model_")
    }
    blocks = [
        {
            "id": "all",
            "start": plan["inputs"]["start_utc"],
            "end": plan["inputs"]["end_utc"],
        },
        *plan["blocks"],
    ]
    for group in ("all_models", "repeat_common"):
        available = data["mask"].copy()
        if group == "repeat_common":
            available &= np.isfinite(data["repeat24h"])
        for block in blocks:
            time_mask = (data["t"] >= epoch(block["start"])) & (
                data["t"] < epoch(block["end"])
            )
            for region, (south, north, west, east) in plan["regions"].items():
                locations = (
                    (data["lat"] >= south)
                    & (data["lat"] <= north)
                    & (data["lon"] >= west)
                    & (data["lon"] <= east)
                )
                mask = available & time_mask[:, None] & locations[None, :]
                rows, columns = np.nonzero(mask)
                target = expected[group][block["id"]][region]
                prefix = f"{label}/{group}/{block['id']}/{region}"
                count, hours, cells = (
                    len(rows),
                    len(np.unique(rows)),
                    len(np.unique(columns)),
                )
                for name, value in (
                    ("pairs", count),
                    ("hours", hours),
                    ("cells", cells),
                ):
                    check.same(prefix + "/" + name, value, target[name])
                supported = count >= 24 and hours >= 24
                check.same(
                    prefix + "/gate",
                    "pass" if supported else "insufficient support",
                    target["gate"],
                )
                if not supported:
                    assert not target["scores"]
                    continue
                obs = data["observation"][rows, columns]
                observed_anomaly = anomaly(obs, columns, mask.shape[1])
                for name in target["scores"]:
                    predicted = (
                        np.zeros(count, complex)
                        if name == "zero_current"
                        else data["repeat24h"][rows, columns]
                        if name == "observed_repeat24h"
                        else variants[name][rows, columns]
                    )
                    actual = scores(obs, predicted)
                    if name in variants:
                        magnitude, angle = correlation(
                            observed_anomaly, anomaly(predicted, columns, mask.shape[1])
                        )
                        actual["per_cell_temporal_anomaly_correlation_magnitude"] = (
                            magnitude
                        )
                        actual[
                            "per_cell_temporal_anomaly_correlation_angle_degrees"
                        ] = angle
                    assert set(actual) == set(target["scores"][name])
                    for metric, value in actual.items():
                        check.same(
                            prefix + "/" + name + "/" + metric,
                            value,
                            target["scores"][name][metric],
                        )
                    panels += 1
    return panels


def run(results, output):
    import resource

    started = time.monotonic()
    retained = json.loads(results.read_text(encoding="utf-8"))
    check = Checks()
    hashes = retained["sources"].copy()
    for path, wanted in hashes.items():
        assert sha(path) == wanted, path
    plan_path = next(
        Path(p) for p in hashes if p.endswith("/coastal_currents/plan.json")
    )
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    prior_path = next(Path(p) for p in hashes if p.endswith("/coast-pairs.npz"))
    with np.load(prior_path) as raw:
        prior = {
            k: raw[k]
            for k in (
                "mask",
                "t",
                "observation",
                "repeat24h",
                "radar_flat_index",
                "lat",
                "lon",
                "triangle",
                "weight",
            )
        }
    series_path = next(Path(p) for p in hashes if p.endswith("/series.npz"))
    with np.load(series_path) as source:
        xy = np.column_stack((source["coast_x"], source["coast_y"]))
    original_locations = np.einsum("civ,ci->cv", xy[prior["triangle"]], prior["weight"])
    interior = np.zeros_like(prior["mask"])
    interior[1:-1] = (
        prior["mask"][:-2]
        & prior["mask"][1:-1]
        & prior["mask"][2:]
        & ((np.diff(prior["t"])[:-1] == 3600) & (np.diff(prior["t"])[1:] == 3600))[
            :, None
        ]
    )
    panels = 0
    support = {}
    for artifact in retained["paired_outputs"]:
        path = results.parent / artifact["file"]
        hashes[str(path)] = sha(path)
        assert hashes[str(path)] == artifact["sha256"]
        with np.load(path) as raw:
            data = dict(raw)
        for key in ("t", "observation", "repeat24h", "radar_flat_index", "lat", "lon"):
            assert np.array_equal(data[key], prior[key], equal_nan=True), key
        assert np.max(np.abs(data["observation_xy"] - original_locations)) < 1e-8
        assert np.allclose(data["weight"].sum(axis=1), 1, rtol=0, atol=1e-12)
        assert np.all(data["weight"] >= -1e-10)
        if path.name == "instantaneous-pairs.npz":
            expected_mask = prior["mask"]
            expected = retained["instantaneous"]
        else:
            expected_mask = interior
            kind = path.name.removesuffix("-common-time-pairs.npz")
            expected = retained["time_operator_sensitivity"][kind]
        assert np.array_equal(data["mask"], expected_mask), path.name
        assert np.isfinite(data["observation"][expected_mask]).all()
        for key in data:
            if key.startswith("model_"):
                assert np.isfinite(data[key][expected_mask]).all(), key
        support[path.name] = {
            "pairs": int(expected_mask.sum()),
            "hours": int(expected_mask.any(axis=1).sum()),
            "cells": int(expected_mask.any(axis=0).sum()),
        }
        panels += panel(data, expected, plan, check, path.name)
        del data
    for gate in retained["declared_observation_screen"]:
        target = retained["instantaneous"]["all_models"][gate["block"]][gate["region"]]
        if target["gate"] != "pass":
            check.same("screen_support", gate["gate"], "insufficient support")
            continue
        old = target["scores"]["control_surface2m"]["vector_rmse_mps"]
        new = target["scores"]["E3_surface2m"]["vector_rmse_mps"]
        allowed = 0 if gate["region"] == "all" else 0.05
        check.same("screen_ratio", new / old - 1, gate["relative_change"])
        check.same("screen_limit", allowed, gate["maximum_allowed_increase"])
        check.same(
            "screen_result",
            "pass" if new <= old * (1 + allowed) else "fail",
            gate["gate"],
        )
    assert (
        retained["promotion_forbidden"] is True
        and retained["native_candidate_eligible"] is False
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "completed": True,
        "passed": not check.failures,
        "created_utc": datetime.now(UTC).isoformat(),
        "panels": panels,
        "scalar_checks": check.count,
        "maximum_absolute_discrepancy": check.maximum,
        "failures": check.failures,
        "support": support,
        "promotion_forbidden": True,
        "native_candidate_eligible": False,
        "source_sha256": sha(__file__),
        "input_hashes": {str(results): sha(results), **hashes},
        "elapsed_s": time.monotonic() - started,
        "peak_rss_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "scope": "Independent retained-pair arithmetic for every raw/control/E3 layer, block and region, zero/repeat baselines, and all three time-operator sensitivities. Exact original observation arrays and masks retained; no candidate-field rerun or independent forecast claim.",
    }
    (output / "receipt.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "passed",
                    "panels",
                    "scalar_checks",
                    "maximum_absolute_discrepancy",
                    "elapsed_s",
                )
            }
        )
    )
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run(arguments.results, arguments.output)
