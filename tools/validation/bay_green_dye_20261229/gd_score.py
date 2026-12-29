"""Reconstruct both historical dye releases under predeclared transport laws."""

import itertools
import sys

import numpy as np
from scipy.signal import find_peaks

from gd_flow import BIN, diagnostics
from gd_lock import check, selected
from gd_source import CLOCK, FT, read, save, series, values
from gd_transport import inject, simulation

CORE = {
    "steady": {"flow": "steady"},
    "ebb": {"flow": "ebb"},
    "bulk": {"flow": "bulk"},
    "point": {},
    "profile": {"flow": "profile"},
    "water": {"flow": "storage"},
    "fixed": {"uniform": True},
    "nogauge": {"omit": "C"},
    "mean_only": {"flow": "profile", "fast": True},
    "parabola": {"law": "parabola"},
    "traced": {"law": "field"},
    "memory": {"law": "memory"},
    "path": {"law": "path"},
    "bank": {"law": "bank"},
    "wake": {"law": "wake"},
    "profile_traced": {"flow": "profile", "law": "field"},
    "profile_memory": {"flow": "profile", "law": "memory"},
    "profile_bank": {"flow": "profile", "law": "bank"},
    "profile_wake": {"flow": "profile", "law": "wake"},
    "flux": {"source": "flux"},
    "compact": {"source": "compact"},
    "C120_K": {"law": "C120"},
}
OLD = {
    "clock_mean": {"source": "mean"},
    "clock_early": {"source": "early"},
    "clock_before": {"source": "before"},
    "C139_span": {"long": True},
    "C139_both": {"long": True, "source": "before"},
}
SENS = {
    "friction": {"flow": "profile", "shape": 0.5},
    "bar_left": {"flow": "profile", "shift": -0.03},
    "bar_right": {"flow": "profile", "shift": 0.03},
    "low": {"scale": 0.9},
    "high": {"scale": 1.1},
    "bias_low": {"bias": -0.03},
    "bias_high": {"bias": 0.03},
    "early": {"time_shift": -1 / 6},
    "late": {"time_shift": 1 / 6},
    "meter_up": {"sensor": -100.0},
    "meter_down": {"sensor": 100.0},
    "path_fast": {"law": "short"},
    "path_slow": {"law": "long"},
    "diffuse": {"first": True},
    "tight": {"step": 0.335},
    "advection": {"law": "none"},
}
for grid in (60, 15):
    for k in ("point", "profile", "traced", "memory", "wake", "water"):
        SENS[f"{k}_{grid}"] = dict(**CORE[k], dx=float(grid))


def shape(t, y):
    pos, _props = find_peaks(
        y, height=0.1, prominence=0.1, distance=int(1.25 * 3600 / BIN)
    )
    return {
        "peaks": t[pos].tolist(),
        "relative_height": y[pos].tolist(),
        "mean_h": np.average(t, weights=y),
        "max_h": t[np.argmax(y)],
        "sd_h": np.sqrt(np.average((t - np.average(t, weights=y)) ** 2, weights=y)),
        "time_above_half_h": np.sum(y >= 0.5) * BIN / 3600,
    }


def compare(day, s, t, obs, raw, limit, end):
    valid = (t >= CLOCK[day][0]) & (t <= end)
    v = obs[valid]
    a = v / v.max()
    u = raw[valid]
    when = t[valid]
    result = {
        "to_h": end,
        "observed": shape(when, a),
        "relative_to_floor": u.max() / limit,
        "outside_fraction": np.sum(raw[~valid]) / max(1e-50, raw.sum()),
    }
    if u.max() < limit:
        return result | {
            "w1_min": (end - CLOCK[day][0]) * 60,
            "peak_miss_min": (end - CLOCK[day][0]) * 60,
            "no_signal": True,
        }
    b = u / u.max()
    estimate = shape(when, b)
    gap = np.cumsum(a / a.sum() - b / b.sum())
    shape_rmse = np.sqrt(np.mean((a - b) ** 2))
    result.update(
        no_signal=False,
        expected=estimate,
        w1_min=np.sum(np.abs(gap)) * BIN / 60,
        peak_miss_min=60 * abs(estimate["max_h"] - result["observed"]["max_h"]),
        clock_offset_min=60 * (estimate["mean_h"] - result["observed"]["mean_h"]),
        shape_rmse=shape_rmse,
    )
    return result


def compare_cherry(day, t, v, m, g, limit):
    # Passage windows are defined by measured current sign, not by
    # predicted concentration. The very last local reversal in September
    # is within two minutes of the study end.
    cuts = [CLOCK[day][0]] + read("geometry")["traces"][day]["C"]["zero_crossings"][
        : (2 if day == "aug" else 1)
    ]
    cuts.append(CLOCK[day][1])
    report = []
    for i, (lo, hi) in enumerate(itertools.pairwise(cuts)):
        use = (t >= lo) & (t < hi)
        row = {
            "start_h": lo,
            "end_h": hi,
            "direction": 1 if i % 2 == 0 else -1,
            "observed_max": t[use][np.argmax(v[use])],
            "observed_share": v[use].sum() / v.sum(),
            "net_flux": g[use].sum(),
            "positive": g[use].clip(min=0).sum(),
            "negative": -g[use].clip(max=0).sum(),
            "predicted_share": m[use].sum() / max(m.sum(), 1e-50),
        }
        if np.max(m[use]) >= limit:
            maximum = t[use][np.argmax(m[use])]
            row.update(
                maximum=maximum,
                error_min=(maximum - row["observed_max"]) * 60,
                relative_peak=m[use].max() / m.max(),
            )
        report.append(row)
    return report


def evaluate(day, name, kwargs):
    out = simulation(day, **kwargs)
    t = out.t
    limit = inject(day, t).max() / (BIN * CLOCK[day][-1] * FT**3) * 1e-4
    results = {"input": kwargs, "conservation": out.summary, "sites": {}, "support": {}}
    for i, s in enumerate(out.sites):
        obs = values(day, s, "dye", t)
        end = CLOCK[day][1]
        # Sampling for some September stations stopped early. Use the
        # actual right edge for a clipped or falling final trace.
        times, _y = series(day, s, "dye")
        if day == "sep" and (s in ("F", "S", "M")):
            end = min(end, times[-1])
        current = out.outflux[:, i]
        primary = out.measurements[0, :, i]
        row = compare(day, s, t, obs, primary, limit, end)
        row.update(
            forward=current.clip(min=0).sum(),
            back=-current.clip(max=0).sum(),
            net=current.sum(),
            upstream_at_end=out.passage[-1, i],
        )
        if s == "C":
            row["sign_windows"] = compare_cherry(day, t, obs, primary, current, limit)
            if out.measurements.shape[0] > 2:
                for index, key in ((1, "core"), (2, "edge")):
                    alt = out.measurements[index, :, i]
                    row[key] = compare(day, s, t, obs, alt, limit, end)
        results["sites"][s] = row
        # Sensitivity to a pessimistic record ending after the last ink.
        # Recompute on common support with one half hour tail margin.
        short = (t >= times[0] - 0.5) & (t <= min(end, times[-1] + 0.5))
        p = primary[short]
        q = obs[short]
        results["support"][s] = {
            "trimmed_w1_min": (
                np.abs(np.cumsum(p / p.sum() - q / q.sum())).sum() * BIN / 60
                if p.max() >= limit
                else None
            ),
            "predicted_fraction": primary[short].sum() / max(1e-50, primary.sum()),
        }
    # East Marginal's tiny signal on Sept 9 has too little support for
    # the primary roll-up, but retain that station and the inclusive score.
    allsites = list(results["sites"])
    sites = [s for s in allsites if day != "sep" or s != "M"]

    def mean(metric, keys=sites):
        return np.mean([results["sites"][s][metric] for s in keys])

    c = results["sites"]["C"]
    masks = c["sign_windows"]
    peaks = c.get("expected", {}).get("peaks", [])
    criterion = [
        any(a["start_h"] <= v < a["end_h"] for v in peaks)
        and a["net_flux"] * a["direction"] >= 0.01
        for a in masks
    ]
    results["metrics"] = {
        "n_sites": len(sites),
        "w1_min": mean("w1_min"),
        "peak_min": mean("peak_miss_min"),
        "w1_all_min": mean("w1_min", allsites),
        "blank": sum(results["sites"][s]["no_signal"] for s in sites),
        "cherry_w1_min": c["w1_min"],
        "cherry_matches": sum(criterion),
        "cherry_extra": max(0, len(peaks) - sum(criterion)),
        "cherry_windows": len(masks),
        "cherry_peak_mae_if_all": np.mean([abs(a["error_min"]) for a in masks])
        if all(criterion)
        else None,
    }
    return results


def curves(day, keys):
    rows = {}
    for key in keys:
        out = simulation(day, **CORE[key])
        i = out.sites.index("C")
        y = out.measurements[0, :, i]
        g = out.outflux[:, i]
        if not rows:
            rows.update(
                time=out.t[::3].round(5).tolist(),
                trace=values(day, "C", "dye", out.t)[::3].round(5).tolist(),
            )
        rows[key] = {
            "concentration": (y / y.max())[::3].round(5).tolist(),
            "signed_mass": np.cumsum(g)[::3].round(5).tolist(),
        }
    save(day + "-curves", rows)


def run(day):
    if day == "aug":
        check()
        diagnostics()
    else:
        selected()
    summary = {}
    for group, options in (
        ("paths", CORE),
        ("probing", SENS),
        ("inputs", OLD if day == "aug" else {}),
    ):
        if not options:
            continue
        outputs = {}
        for name, kwargs in options.items():
            result = evaluate(day, name, kwargs)
            z = result["metrics"]
            print(
                day,
                name,
                round(z["w1_min"], 2),
                round(z["peak_min"], 2),
                round(z["cherry_w1_min"], 2),
                z["cherry_matches"],
                z["blank"],
                flush=True,
            )
            outputs[name] = result
            summary[name] = z
        save(day + "-" + group, outputs)
    save(day + "-summary", summary)
    curves(
        day,
        [
            "point",
            "profile",
            "bulk",
            "steady",
            "water",
            "traced",
            "memory",
            "bank",
            "profile_memory",
        ],
    )


if __name__ == "__main__":
    day = sys.argv[1]
    assert day in CLOCK
    run(day)
