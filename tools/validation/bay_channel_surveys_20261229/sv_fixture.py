"""A fully synthetic, offline station archive for an end-to-end preflight."""

from __future__ import annotations

from contextlib import ExitStack
from unittest.mock import patch

import numpy as np

import sv_checks as checks
import sv_fold as fold
import sv_guard as guard
import sv_measure as measure
import sv_mixing as mixing
import sv_moon as moon
import sv_score as score
import sv_sources as base


def features(site, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for year in range(2017, 2025):
        if seed == 3 and year < 2023:
            continue
        for i in range(1, 9):
            q = float(np.exp(rng.uniform(-2, 4)))
            w = (3 + q**0.25) * (1.0 + 0.5 * (q > 10))
            a = (q**0.51) * (1.0 + rng.normal(0, 0.07))
            u = q / a
            key = f"{site}-{year}-{i}"
            props = {
                "field_visit_id": key,
                "time": f"{year}-0{i}-01T01:00:00+00:00",
                "measurement_type": "wade" if q < 1 else "boat",
                "channel_area": a,
                "channel_area_unit": "m^2",
                "channel_flow": q,
                "channel_flow_unit": "m^3/s",
                "channel_velocity": u,
                "channel_velocity_unit": "m/s",
                "channel_width": w,
                "channel_width_unit": "m",
                "channel_location_distance": rng.uniform(0, 200),
                "channel_location_distance_unit": "m",
            }
            rows.append({"properties": props})
            if i == 4 and seed == 2:
                rows.append({"properties": props | {"channel_width": w * 0.9}})
    return rows


def fixture():
    station = {str(i): features(str(i), i) for i in (1, 2, 3)}
    data = {"sources": {"available": dict.fromkeys(station)}}

    def get(name):
        return data[name]

    def put(name, x):
        data[name] = base.json.loads(
            base.json.dumps(x, allow_nan=False, default=lambda z: z.item())
        )

    with ExitStack() as stack:
        stack.enter_context(
            patch.object(measure, "station", side_effect=lambda key: station[key])
        )
        for module in (score, fold, guard, checks, mixing, measure, moon):
            stack.enter_context(patch.object(module, "read", side_effect=get))
            stack.enter_context(patch.object(module, "save", side_effect=put))
        stack.enter_context(patch.object(fold, "ready"))
        stack.enter_context(patch.object(score, "ready"))
        stack.enter_context(patch.object(moon, "ready"))
        stack.enter_context(patch.object(checks, "ready"))
        result = measure.report("2")
        assert (
            result["reversing_order_changes"] == 8
            and result["duplicate_timestamps"] == 8
        )
        for clean in (0, 1):
            for key in station:
                guard.audit(key, bool(clean))
        sizes = {}
        for stage in ("development", "test"):
            score.score(stage)
            groups, notes = fold.panels(stage, False, True)
            assert "reason" in notes["3"]
            assert all(len(v) == 2 for v in groups.values())
            checks.checks(stage)
            moon.work(stage)
            for k, v in groups.items():
                sizes[k] = sum(len(x.a) for x in v)
        assert sizes == {str(y): 16 for y in (2021, 2022, 2023, 2024)}
    return {
        "duplicate_conflicts": result["reversing_order_changes"],
        "unsupported_sites": 1,
        "sites": 2,
        "years": sizes,
    }


if __name__ == "__main__":
    base.save("fixture", fixture())
