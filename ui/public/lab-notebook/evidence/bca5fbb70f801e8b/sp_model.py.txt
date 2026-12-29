"""Apply a pre-existing schedule on water days with increasing objectives."""

from unittest.mock import patch

import numpy as np
import rz_route
from bl_source import calendar
from of_models import route
from rx_schedule import BAND, DAY, move, project, stamp

PRIMARY = "step_one"


def dates(y):
    assert y in (2023, 2024, 2026)
    return np.array([stamp(f"{y}-06-01"), stamp(f"{y}-06-16")])


def target(y, t, n=1):
    water = t[:, None] + np.arange(-1, 14) * DAY
    lag = (water[..., None] - dates(y)) / DAY
    return (55 + np.clip((lag + n) / n, 0.0, 1.0) @ np.array([1.0, 4.0]) - 32) * 5.0 / 9


def trends(y, x):
    t = x["start"]
    temp = x["history"][:, -1, 1]
    s = target(y, t)
    out = {
        "step": move(s),
        "target": s[:, 1:] - temp[:, None],
        "band": project(temp, s, width=BAND),
    }
    # Sign reversal lets the unchanged bounded-cooling routine stop at
    # the new upper objective without counting warming a second time.
    for n in (1, 3, 7):
        out[f"bounded_early_{n}"] = -project(-temp, -target(y, t, n), bounded=True)
    return out


def corrections(y, f, mode):
    with patch.object(rz_route, "alternatives", trends):
        paths, log = rz_route.additions(y, f, mode)

    def alternative(year, x):
        changes = trends(year, x)
        return changes | {"step": changes["bounded_early_1"], "target": changes["band"]}

    with patch.object(rz_route, "alternatives", alternative):
        extra, _ = rz_route.additions(y, f, mode)
    for old, key in (("step", "bounded"), ("target", "band")):
        for suffix in ("", "_one", "_two"):
            paths[key + suffix] = extra[old + suffix]
    assert len(f["issue"]) == 39
    for k in ("step", "step_one", "step_two", "three", "seven", "bounded"):
        np.testing.assert_array_equal(paths[k][22:], 0.0)
    for k in ("three_cold", "three_two_cold", "seven_two_cold"):
        # Original cooling-only diagnostic necessarily vanishes on warming.
        np.testing.assert_array_equal(paths.pop(k), 0.0)
    return paths, log


def build(y, mode):
    f, _, raw, t, valid, leads = calendar(y, "spring", mode)
    paths, log = corrections(y, f, mode)
    measurements = {
        k: {"n": (abs(v) > 1e-9).sum(), "largest": abs(v).max()}
        for k, v in paths.items()
    }
    pred = raw.copy()
    for k, d in paths.items():
        g = route(f, d, "half")
        np.testing.assert_array_equal(np.isfinite(g), np.isfinite(f["branch"]))
        if mode == "main":
            updated = raw["base"].copy()
            updated[:, 5:8] = g
            pred[k] = updated
        else:
            pred[k] = g
    return f, pred, t, valid, leads, log | {"deltas": measurements}
