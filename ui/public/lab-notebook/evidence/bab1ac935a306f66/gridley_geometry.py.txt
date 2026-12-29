"""Controlled Feather reach. Same boundaries at both registration locations."""

import sys

import numpy as np
from fdmr_plugins.river_routing import model

from gridley_bench import cycle
from gridley_issued import groups
from gridley_metrics import by_case, matched, point
from gridley_packet import section
from gridley_predict import joined, raw
from gridley_release import carry
from gridley_sources import DATES, ROOT, VAL, H, read, save

SCHEDULE = (
    ("nominal", 1.0, False),
    ("faster", 0.8, False),
    ("slower", 1.25, False),
    ("fixed_area", 1.0, True),
)


def axis_info():
    line = read("feather", ROOT / "regions/sf-bay-delta")
    info = read("gridley", VAL / "watershed_20261227")["geometry_only"]
    site = info["locations"]["GRL"]
    cells = (site["flow_element"], site["comparison_nearest_element"])
    assert cells == (11, 12) and line["gauges_m"]["GRL"] == site["flow_chain_m"]
    shape = section()
    q0 = read("kernels")["threshold_m3_s"]
    return {
        "length": line["model_length_m"],
        "stations": {
            "THA": 0.0,
            "GRL": line["gauges_m"]["GRL"],
            "FSB": line["gauges_m"]["FSB"],
        },
        "indices": list(cells),
        "projected_chainage_m": site["projected_chain_m"],
        "area_fit": shape,
        "fixed_area_m2": shape["scale"] * q0 ** shape["power"],
    }


def compute(axis, history, path):
    # A repeated last value is an input carry, not an observation. The
    # station forecasts enter only from the issue and never fill history.
    schedule = {}
    for key, label in (("THA", "THA85"), ("GRL", "GRL20"), ("FSB", "FSB20")):
        series = history.q[label]
        q, age = history.last(label)
        if age is None:
            return None, None
        prior = carry(series)[-24:]
        if len(prior) < 24 or np.any(~np.isfinite(prior)):
            return None, None
        future = joined(path, q) if key == "GRL" else np.full(336, q)
        z = np.r_[prior, q, future]
        vals = np.interp(np.arange(-96, 1345) * 0.25, np.arange(-24, 337), z)
        assert np.isfinite(vals).all()
        schedule[key] = vals.tolist()
    indices = axis["indices"]
    n = int(np.isfinite(path[1:]).sum())
    out = {"boundary": np.array(schedule["GRL"][100::4])}
    info = {}
    for name, speed, fixed in SCHEDULE:
        params = axis["area_fit"]
        a, b = (
            (axis["fixed_area_m2"], 0.0)
            if fixed
            else (params["scale"], params["power"])
        )
        # This arbitrary width has no role in wave speed or discharge. No
        # width, stage or heat claim is made for the old area-only survey.
        shape = model.ChannelShape(a, b, 1.0, 0.0, 0.0, 0.0, params["n"])
        gauges = [
            model.GaugeRecord(x, shape, schedule[k])
            for k, x in axis["stations"].items()
        ]
        field = model.build(
            axis["length"],
            gauges,
            history.start - 24 * H,
            H // 4,
            wave_scale=[speed, speed],
        )
        if not info:
            info = {str(idx): float(field.elements[idx].mid) for idx in indices}
        for j in indices:
            samples = np.asarray(field.flow)[100::4, j]
            assert samples.shape == (336,)
            out[name + "_" + str(j)] = samples
    for v in out.values():
        v[n:] = np.nan
    return out, info


def bench(group, kind, axis):
    rows = []
    unsupported = []
    delta = []
    for tag in DATES[group]:
        obs, h = cycle(group, tag)
        path = raw(group, tag, kind)
        if not np.isfinite(path[1]):
            unsupported.append([tag, "provider unavailable"])
            continue
        cols, midpoints = compute(axis, h, path)
        if not cols:
            unsupported.append([tag, "insufficient history"])
            continue
        rows.append(dict(obs, f=cols))
        delta.append(cols["nominal_12"] - cols["nominal_11"])
    if not rows:
        return {"unsupported": unsupported}
    names = list(rows[0]["f"])
    return {
        "unsupported": unsupported,
        "midpoints": midpoints,
        "scores": matched(rows, names),
        "issued": by_case(rows, ["boundary", "nominal_11", "nominal_12"]),
        "mapped_difference": point(np.concatenate(delta)),
    }


def main(mode):
    axis = axis_info()
    for group in groups(mode):
        result = {s: bench(group, s, axis) for s in ("det", "mean")}
        for s, v in result.items():
            if "scores" in v:
                print(
                    group,
                    s,
                    v["midpoints"],
                    [round(float(x["rmse"]), 2) for x in v["scores"]["all"].values()],
                    flush=True,
                )
        save("geometry-" + group, dict(result, axis=axis))


if __name__ == "__main__":
    main(sys.argv[1])
