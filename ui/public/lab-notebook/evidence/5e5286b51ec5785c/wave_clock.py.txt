"""Signed travel checks with a constant 1.5 m/s wave and the real routed axes."""

import json
from pathlib import Path

import numpy as np
import tomllib
from fdmr_plugins.river_routing import model
from fdmr_runner import publish

ROOT = Path(__file__).resolve().parents[3]
SHAPE = model.ChannelShape(1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1)
SPEED = 1.5
STEP = 900


def axes():
    for f in sorted((ROOT / "regions").glob("*/region.toml")):
        for r in tomllib.loads(f.read_text("utf8")).get("reaches", []):
            if r.get("kind") != "river-routing":
                continue
            key = r["id"]
            axis = json.loads((f.parent / (key + ".json")).read_bytes())
            gauges, chain = publish.river_chain(f.parent, key)
            yield (
                f.parent.name + "/" + key,
                axis.get("model_length_m", max(chain.values())),
                [chain[g.site] for g in gauges],
            )


def run(length, x):
    # A long linear ramp started at x=0 becomes the same ramp at every point,
    # shifted by chainage/c. Pad for the full travel in either direction.
    centre = int(max(length, max(x)) / SPEED / STEP) + 6
    idx = np.arange(2 * centre + 1)
    gs = [
        model.GaugeRecord(a, SHAPE, (500 + idx - a / SPEED / STEP).tolist()) for a in x
    ]
    field = model.build(length, gs, 0, STEP)
    mid = np.array([el.mid for el in field.elements])
    dt = (np.array(field.flow[centre]) - 500 - centre) * (-STEP)
    errors = dt - mid / SPEED
    lag = np.array(model.travel_times(length, gs)) - (np.array(x) - min(x)) / SPEED
    return {
        "gauges_m": x,
        "length_m": length,
        "cells": len(mid),
        "worst_abs_s": round(float(abs(errors).max()), 6),
        "gauge_time_error_s": np.round(lag, 6).tolist(),
        "mouth_cell_error_s": round(float(errors[-1]), 6),
        "tail_length_m": round(max(0.0, length - max(x)), 2),
        "last_to_mouth_cell_s": round(float(dt[-1] - max(x) / SPEED), 6),
        "expected_last_to_mouth_cell_s": round(float((mid[-1] - max(x)) / SPEED), 6),
    }


def pulse():
    t = np.arange(150)
    base = np.full(len(t), 40.0)
    q = np.where(t == 30, 9.0, 0.0)
    gs = [
        model.GaugeRecord(a, SHAPE, (base + q if a else base).tolist())
        for a in (0, 4500)
    ]
    field = model.build(18000, gs, 0, STEP, inflows=[(7225, q.tolist())])
    checks = {}
    for e in [4, 6, 7, 17]:
        v = np.asarray(field.flow)[:, e] - 40.0
        mid = field.elements[e].mid
        expected = (
            ((mid - 4500) + max(0, mid - 7225)) / (2 if mid >= 7225 else 1) / SPEED
        )
        checks[e] = {
            "volume_m3": round(float(v.sum() * STEP), 5),
            "expected_volume_m3": (2 if mid >= 7225 else 1) * 9 * STEP,
            "first_moment_s": round(float((t - 30) @ v * STEP / v.sum()), 6),
            "expected_s": round(expected, 6),
        }
    return checks


def evaluate():
    results = {name: run(length, x) for name, length, x in axes()}
    return {
        "axes": results,
        "pulse": pulse(),
        "max_abs_s": max(v["worst_abs_s"] for v in results.values()),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
