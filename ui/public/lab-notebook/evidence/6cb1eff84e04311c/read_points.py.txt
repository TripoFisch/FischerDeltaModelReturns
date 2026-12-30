"""Record existing finite-volume sensor samples without modifying transport."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import SPECS

MAP = Path(__file__).resolve().parents[1] / "ssc216_monitor_bank_20261230/results.json"
BASE = oq.carry
ALTERNATIVES = (
    "nominal",
    "nearest",
    "minus_cell",
    "plus_cell",
    "overlay",
    "sample",
    "overlay_arc",
    "sample_arc",
)
MODES = ("both", "zero", *ALTERNATIVES)


def interpolate(field, distance, length):
    n = field.shape[1]
    if n < 1 or length <= 0 or not np.all((distance >= 0) & (distance <= length)):
        raise ValueError("Outside hydraulic reach")
    at = np.broadcast_to(np.clip(distance / length * n - 0.5, 0, n - 1), (len(field),))
    left = at.astype(int)
    right = np.minimum(n - 1, left + 1)
    i = np.arange(len(field))
    return field[i, left] + (at - left) * (field[i, right] - field[i, left])


def positions(site, spec, length, n, report):
    pos = spec["distance"] * 0.3048
    delta = length / n
    near = (min(n - 1, int(np.floor(pos / delta))) + 0.5) * delta
    values = {
        "nominal": pos,
        "nearest": near,
        "minus_cell": max(0.0, pos - delta),
        "plus_cell": min(length, pos + delta),
    }
    unsupported = []
    for tag in ("overlay", "sample"):
        for suffix, key in (("", "hydraulic_m"), ("_arc", "along_m")):
            name = tag + suffix
            where = report[site][tag][key] if site in report else None
            if where is not None and 0 <= where <= length:
                values[name] = where
            else:
                unsupported.append(name)
                values[name] = pos
    return values, unsupported


def collect(water, out, d):
    if d not in replay.DATES:
        raise ValueError("Unavailable origin")
    issue = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]["issue"]
    report = json.loads(MAP.read_bytes())["stations"]

    def capture(field, g, water, times, sections, inputs, *, first=0, checks=()):
        assert [s["site"] for s in checks] == list(SPECS)
        sensors = []
        geometry = {}
        for spec in checks:
            site = spec["site"]
            c = g.channel_ids.index(spec["channel"])
            length = float(g.net.length[c])
            n = int(g.net.n[c])
            values, unsupported = positions(site, spec, length, n, report)
            geom = geometry[site] = {
                "m": values,
                "unsupported": unsupported,
                "cells": n,
                "length_m": length,
            }
            for key in ALTERNATIVES:
                sensors.append(
                    {**spec, "distance": values[key] / 0.3048, "site": site + "_" + key}
                )
            for i in range(n):
                sensors.append(
                    {
                        **spec,
                        "distance": length * (i + 0.5) / n / 0.3048,
                        "site": site + f"_cell_{i}",
                    }
                )
            geom["channel"] = int(spec["channel"])
        layer, budget = BASE(
            field, g, water, times, sections, inputs, first=first, checks=sensors
        )
        if budget["point_samples"]["unavailable"]:
            raise ValueError("Lost station")
        points = {o.site: o.values for o in layer.samples}
        data = {"times": times[times > issue]}
        for site, geo in geometry.items():
            field = np.column_stack(
                [points[site + f"_cell_{i}"] for i in range(geo["cells"])]
            )
            data[site] = field[times > issue]
            for key, pos in geo["m"].items():
                observed = points[site + "_" + key]
                np.testing.assert_allclose(
                    observed,
                    interpolate(field, pos, geo["length_m"]),
                    rtol=1e-10,
                    atol=1e-10,
                )
                data[site + "_" + key] = observed[times > issue]
        np.savez(out / f"{d}-samples.npz", **data)
        (out / f"{d}-geometry.json").write_text(
            json.dumps(geometry, indent=2, allow_nan=False) + "\n"
        )
        return layer, budget

    with patch.object(oq, "carry", capture):
        replay.replay(water, out, d, ("both",))


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
