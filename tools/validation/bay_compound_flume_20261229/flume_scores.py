"""Same-flow comparisons of stock Sturgeon and competing section descriptions."""

from collections import defaultdict

import fdmr_py
import numpy as np
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement

from flume_checks import routed
from flume_geometry import BANK, bankfull
from flume_measurements import MYERS, ROUGH
from flume_physics import flux, predict


def scores(x):
    n = len(x)
    assert n > 0 and np.isfinite(x).all()
    return {
        "n": n,
        "bias": np.mean(x),
        "mae": np.mean(abs(x)),
        "rmse": np.sqrt(np.mean(x**2)),
        "p90": np.quantile(abs(x), 0.9),
        "largest": np.max(abs(x)),
    }


def errors(section, obs, h, a, w, velocity=None):
    level, q, _ = obs.T
    expected_a, expected_w = section.wet(level).totals()
    if velocity is None:
        velocity = q / a
    assert np.all(velocity > 0) and np.all(a > 0) and np.all(w > 0)
    assert np.allclose(a * velocity, q, atol=1.0e-11, rtol=0)
    u = q / expected_a
    return {
        "level_mm": (h - level) * 1000,
        "area_pct": 100 * (a / expected_a - 1),
        "width_pct": 100 * (w / expected_w - 1),
        "mean_speed_pct": 100 * (velocity / u - 1),
        "mean_speed_m_s": velocity - u,
        "hydraulic_depth_mm": 1000 * (a / w - expected_a / expected_w),
    }


def score_card(oracle, section, held):
    q = held[:, 1]
    a, u = routed(q, oracle)
    w = oracle.width(q)
    # Invert the area on the surveyed section for an equivalent stage.
    # Sectional hydraulic depth remains a separate metric.
    h = section.level(a)
    return errors(section, held, h, a, w, u)


def wide(section):
    if section.name in MYERS:
        n = 0.01
    else:
        n = (
            section.floor_width
            * BANK ** (5 / 3)
            * section.slope**0.5
            / bankfull(section.name)
        )
    return channel.wide_channel(section.floor_width, section.slope, manning_n=n)


def current(section, training):
    x = training[:, 1]
    area, width = section.wet(training[:, 0]).totals()
    records = [
        ChannelMeasurement(i, float(q), float(a), float(w), float(q / a))
        for i, (q, a, w) in enumerate(zip(x, area, width, strict=True))
    ]
    standard = channel.fit(records)
    a = fdmr_py.fit_power_law(x.tolist(), area.tolist())
    b = fdmr_py.fit_power_law(x.tolist(), width.tolist())
    if not a or not b:
        assert standard is None
        return None, None
    single = channel.ChannelShape(a[0], a[1], b[0], b[1], a[2], b[2], len(records))
    return standard, single


def physical(section, rows, p, method, slope=None):
    h, q, _ = rows.T
    s = section.slope if slope is None else slope
    pred, a, w, gap = predict(section, q, p, method, s)
    direct = flux(section.wet(h), p, section.name in ROUGH, s, method)
    ans = errors(section, rows, pred, a, w)
    ans["flow_pct"] = 100 * (direct / q - 1)
    ans["flow_m3_s"] = direct - q
    ans["inversion_m3_s"] = gap
    return ans


def summarized(group):
    return {
        method: {name: scores(values) for name, values in terms.items()}
        for method, terms in group.items()
    }


def pooled(panels, keys):
    values = defaultdict(lambda: defaultdict(list))
    for label in keys:
        for method, items in panels[label].items():
            for name, arr in items.items():
                values[method][name].append(arr)
    return {
        method: {name: scores(np.concatenate(items)) for name, items in fields.items()}
        for method, fields in values.items()
    }


def summary(panels):
    result = {key: summarized(value) for key, value in panels.items()}
    groups = {
        "all": list(panels),
        "rough": [v for v in panels if v in ROUGH],
        "smooth": [v for v in panels if v not in ROUGH],
        "without_A1": [v for v in panels if v != "A1"],
    }
    result.update(
        {label: pooled(panels, keys) for label, keys in groups.items() if keys}
    )
    return result


def partition(rows, kind):
    q = rows[:, 1]
    sort = np.round(q, 2) if kind == "grouped" else q
    values, idx = np.unique(sort, return_inverse=True)
    n = max(8, int(np.floor(0.7 * len(values))))
    if kind == "interior":
        test = idx % 4 == 3
    elif kind in ("high", "grouped"):
        test = idx >= n
    else:
        raise ValueError(kind)
    assert not set(sort[test]).intersection(sort[~test])
    return ~test, test


def slice_info(rows, train, test):
    return {
        "training": int(train.sum()),
        "test": int(test.sum()),
        "different_training_flows": len(np.unique(rows[train, 1])),
        "training_max_q": rows[train, 1].max(),
        "test_q_span": [rows[test, 1].min(), rows[test, 1].max()]
        if test.any()
        else None,
    }


def packed(result):
    out = {}
    for label, methods in result.items():
        out[label] = {
            key: {
                field: terms[field]
                for field in ("level_mm", "area_pct", "mean_speed_pct")
            }
            for key, terms in methods.items()
        }
    return out


def short(report):
    return {
        name: tuple(
            round(float(values[col]["rmse"]), 4)
            for col in ("level_mm", "area_pct", "mean_speed_pct")
        )
        for name, values in report["all"].items()
    }
