"""Score the frozen formulas on the original regimes and report all paired losses."""

from dataclasses import replace

import numpy as np

from rp_data import WIDTH, G, rows, subsets
from rp_physics import CONTROLS, METHODS, actual, depth, vector
from rp_sources import read, save


def metrics(f, y):
    assert f.shape == y.shape
    assert np.isfinite(f + y).all() and np.all(f > 0) and np.all(y > 0)
    err = f - y
    rel = err / y
    return {
        "n": len(y),
        "rmse": np.sqrt(np.mean(err**2)),
        "mae": np.mean(abs(err)),
        "bias": np.mean(err),
        "mape": 100 * np.mean(abs(rel)),
        "rmsle": np.sqrt(np.mean(np.log(f / y) ** 2)),
        "p90": np.quantile(abs(err), 0.9),
        "outside_half": int((abs(rel) > 0.5).sum()),
        "max": np.max(abs(err)),
    }


def evaluate(v, p, width=WIDTH):
    forecast = {}
    for k in METHODS:
        if k in CONTROLS:
            u, h = actual(v, p, k, width)
        else:
            u = vector(v, p, k, width=width)
            if width == WIDTH:
                blind = replace(
                    v,
                    h=None,
                    r=None,
                    u=None,
                    us=None,
                    u_us=None,
                    sub=None,
                    line_sub=None,
                    bed_sub=None,
                )
                h = depth(blind, p, k, width=width)
        entry = {"speed_m_s": metrics(u, v.u)}
        if width == WIDTH:
            entry.update(
                depth_mm=metrics(h * 1000.0, v.h * 1000.0),
                flow_speed_m_s=metrics(v.q / WIDTH / h, v.u),
            )
        forecast[k] = entry
    return forecast


def ladder(v):
    g = v.group
    return {
        "test": v,
        "omit_A": v.take(g > 20),
        "omit_B": v.take((g <= 20) | (g > 26)),
        "omit_C": v.take(g <= 26),
    }


def compact(row):
    return {k: [r["rmse"], r["mape"]] for k, r in row.items()}


def scenarios(v, p):
    inputs = {
        "grade": v,
        "slope_up": replace(v, s=v.s * 1.1),
        "slope_down": replace(v, s=v.s * 0.9),
        "depth_up": replace(v, h=v.h + 0.002),
        "depth_down": replace(v, h=v.h - 0.002),
        "grain_up": replace(v, d=v.d * 1.15),
        "grain_down": replace(v, d=v.d * 0.85),
        "bed_up": replace(v, bed=v.bed * 1.15),
        "bed_down": replace(v, bed=v.bed * 0.85),
        "bed_centerline": replace(v, bed=v.line),
        "wide": v,
    }
    result = {}
    for name, t in inputs.items():
        # A stylized depth perturbation affects the observed depth target in
        # this sensitivity. Observed bulk velocity stays fixed.
        w = None if name == "wide" else WIDTH
        obj = {}
        for key in METHODS:
            u = vector(t, p, key, width=w)
            h = depth(t, p, key, width=w)
            obj[key] = compact(
                {
                    "speed_m_s": metrics(u, t.u),
                    "depth_mm": metrics(h * 1000.0, t.h * 1000.0),
                }
            )
        result[name] = obj
    return result


def transfer(data, p):
    results = {}
    for k in ("steep", "mixed", "no_slope"):
        v = data[k].radius()
        if k == "no_slope":
            v = replace(v, s=v.us**2 / (G * v.r))
        ok = np.isfinite(v.u + v.s + v.r + v.d + v.bed + v.line)
        ok &= np.min([v.u, v.s, v.r, v.d, v.line, v.bed], axis=0) > 0.0
        assert ok.any()
        results[k] = {
            "excluded_rows": v.row[~ok].tolist(),
            "support": len(v),
            "scores": evaluate(v.take(ok), p, None),
        }
    return results


def show(tag, a):
    show = [
        "manning",
        "fitted_n",
        "grain",
        "center",
        "bed_published",
        "bed_fitted",
        "linear",
        "quadratic",
        "displaced",
    ]
    print(tag, "speed", [round(a[m]["speed_m_s"]["rmse"], 4) for m in show])
    if "depth_mm" in a[show[0]]:
        print("depth", [round(a[m]["depth_mm"]["rmse"], 3) for m in show])


if __name__ == "__main__":
    d = rows()
    sets = subsets(d)
    p = read("calibration")
    for choice in ("grade", "slope"):
        modes = sets | ladder(sets["test"])
        table = {
            key: evaluate(t.grade() if choice == "grade" else t, p)
            for key, t in modes.items()
        }
        save("predictions-" + choice, table)
        show(choice, table["test"])
    stress = {
        k: scenarios(v.grade(), p)
        for k, v in sets.items()
        if k.startswith("block") or k == "test"
    }
    save(
        "uncertainty",
        {
            "units": "Each pair contains RMSE in the indicated unit followed by percent mean absolute relative error.",
            "results": stress,
        },
    )
    t = transfer(d, p)
    save("transfer", t)
    for k, v in t.items():
        show(k, v["scores"])
