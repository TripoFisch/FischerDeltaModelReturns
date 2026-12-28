"""Reproduce the issued evidence separately from controlled routing and pool tests."""

import json
import math
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import model
from fdmr_runner import forecast
from fdmr_store import Store, Value

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "watershed_20261227"
sys.path.extend([str(PREVIOUS), str(ROOT / "python/tests")])
import gridley
from test_feather_forcing import NOW, SPEC, H, pool


def cycles():
    store = Store()
    for tag, hours in [
        ("2026120506", {i: 12.0 for i in range(8)}),
        ("2026120512", {0: 20.0, 1: 21.0, 3: 23.0}),
        ("2026120518", {7: 91.0}),
    ]:
        store.put_values(
            "cnrfc",
            "GRIC1",
            "discharge",
            "m3/s",
            [Value(NOW + h * H, v, tag) for h, v in hours.items()],
        )
    previous = [
        v.value for v in store.values("cnrfc", "GRIC1", "discharge", NOW, NOW + 8 * H)
    ]
    current, _ = forecast.river_forecast(
        store, SPEC, "GRL", NOW, H, 8, NOW, NOW + 7 * H, False
    )
    assert previous == [20.0, 21.0, 12.0, 23.0, 12.0, 12.0, 12.0, 91.0]
    assert current == [20.0, 21.0, None, 23.0, None, None, None, None]
    return {
        "previous": previous,
        "current": current,
        "held": forecast.extend([20.0], current, 0, 8, 24)[0],
    }


def capacity():
    incoming = [100.0, 100.0, 100.0, 10.0, 100.0]
    # Saved outputs of the same fixture with the original rule and forecast join.
    controls = {
        90000: [25, 105, 105, 25, 25],
        0: [25, 25 + 80 / 24, 25 + 160 / 24, 0, 0],
        -90000: [25, 25 + 80 / 24, 25 + 160 / 24, 0, 0],
        2000000: [25.0] * 5,
    }
    results = {}
    for room, previous in controls.items():
        q, info = pool(room, incoming)
        routed, _ = forecast.extend([25.0], q, 0, len(q), 24)
        item = results[room] = {"previous": previous, "current": routed, "rule": info}
        for key, values in [("previous", previous), ("current", routed)]:
            # Difference between river gauge and operator release at issue.
            space = room
            minimum = room
            for supply, flow in zip(incoming[1:], values[1:], strict=True):
                space -= (supply - (flow - 5)) * H
                minimum = min(minimum, space)
            item[key + "_implied_least_space_m3"] = round(minimum, 6)
            item[key + "_final_space_m3"] = round(space, 6)
        assert math.isclose(
            item["current_implied_least_space_m3"],
            info["least_flood_space_m3"],
            abs_tol=1e-6,
        )
    return results


def response():
    axis = json.loads((ROOT / "regions/sf-bay-delta/feather.json").read_bytes())
    shape = model.ChannelShape(1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1)
    day = 96
    i = day
    n = i + 14 * day + 1
    fixed = [40.0] * n

    def run(series):
        gauges = [
            model.GaugeRecord(x, shape, q)
            for x, q in [
                (0.0, fixed),
                (axis["gauges_m"]["GRL"], series),
                (axis["gauges_m"]["FSB"], fixed),
            ]
        ]
        field = model.build(axis["model_length_m"], gauges, NOW - i * 900, 900)
        return np.array(field.flow)[i + 1 :, :]

    steady = run(fixed)
    np.testing.assert_allclose(steady, 40, rtol=0, atol=1e-12)
    providers = {
        "equal": fixed,
        "flat_difference": [32.0] * n,
        "falling": [40.0 - 8 * min(1, max(0, (k - i) / day)) for k in range(n)],
    }
    results = {}
    for key, provider in providers.items():
        normal, _ = forecast.extend(fixed[: i + 1], provider, i, n, day)
        shift = fixed[: i + 1] + [v - provider[i] + 40 for v in provider[i + 1 :]]
        info = forecast.river_join(fixed[: i + 1], provider, normal, i, 900, 86400)
        assert (
            info["forecast_anchor_m3_s"] == provider[i] and info["measured_m3_s"] == 40
        )
        assert (
            info["forecast_at_check_m3_s"]
            == info["joined_at_check_m3_s"]
            == provider[i + day]
        )
        default, trial = run(normal), run(shift)
        if key != "flat_difference":
            np.testing.assert_allclose(default, trial)
        output = results[key] = {"join": info}
        for name, j in [("THA", 0), ("GRL_survey", 11), ("GRL", 12), ("FSB", 60)]:

            def days(a, j=j):
                return (
                    np.sqrt(np.mean(a[:, j].reshape(14, day) ** 2, axis=1))
                    .round(5)
                    .tolist()
                )

            output[name] = {
                "default_if_steady": days(default - steady),
                "trial_if_steady": days(trial - steady),
                "trial_if_default_verifies": days(trial - default),
                "last_flow": default[-1, j],
            }
    return results


def evaluate(folder=None):
    previous = json.loads((PREVIOUS / "gridley.json").read_bytes())
    historical = gridley.compare()
    assert historical == previous["issued_m3_s"]
    if folder is not None:
        assert gridley.geometry(folder) == previous["geometry_only"]
    return {
        "issued": historical,
        "cycles": cycles(),
        "pool": capacity(),
        "synthetic": response(),
    }


if __name__ == "__main__":
    print(
        json.dumps(
            evaluate(Path(sys.argv[1]) if len(sys.argv) > 1 else None),
            indent=2,
            allow_nan=False,
        )
    )
