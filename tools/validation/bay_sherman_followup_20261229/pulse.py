"""First to last observed tracer histories through a two-speed reach.

Use cross-section means as input and output, and reconstruct the two local
components only as an independent probe contrast check. No downstream fit.
"""

import numpy as np
from fc_pulse import RAW

from source import finish, read, verify


def variants(g):
    u, w, d, star, var = (g[k] for k in ("u", "w", "d", "star", "variance"))
    bed = 5.93 * d * star
    tau = (w / np.pi) ** 2 / (0.23 * d * star)
    shear = max(0, var - (star / 0.41) ** 2)
    f = shear / (shear + u**2)
    all_f = var / (var + u**2)
    return {
        "bed": (bed, 0, ()),
        "bulk": (0.011 * u**2 * w**2 / (d * star), 0, ()),
        "equal": (bed + u**2 * f * tau, 0, ()),
        "bank": (bed, f, (tau,)),
        "all": (bed, all_f, (tau,)),
        "symmetric": (bed, f, (tau / 4,)),
        "split": (bed, f, (tau / 4, tau * 4)),
        "equal_symmetric": (bed + u**2 * f * tau / 4, 0, ()),
        "equal_split": (bed + u**2 * f * tau * (4 + 0.25) / 2, 0, ()),
        "equal_all": (bed + u**2 * all_f * tau, 0, ()),
    }


def moments(t, y):
    area = np.trapezoid(y, t)
    y = y / area
    center = np.trapezoid(y * t, t)
    variance = np.trapezoid(y * (t - center) ** 2, t)
    cumulative = np.r_[0, np.cumsum(np.diff(t) * (y[:-1] + y[1:]) / 2)]
    return center, variance, t[y.argmax()], cumulative


def experiment(k, g, probes, h):
    (start, ta, ya), (end, tb, yb) = RAW[k][0], RAW[k][-1]
    dx = end[0] - start[0]
    tc, vc, peak_c, cdf_c = moments(tb, np.array(yb))
    u = g["u"]
    t = np.arange(0, 16384, h)
    s = 2j * np.pi * np.fft.rfftfreq(len(t), h)
    inp = np.interp(t, ta, ya, left=0, right=0)
    inp /= inp.sum() * h
    f0 = np.fft.rfft(inp)
    result = {}
    for arm, (disp, f, mem) in variants(g).items():
        # Stationary concentration follows the mobile concentration by a
        # normalized causal exponential kernel. The section mean is R*C.
        kernel = sum(1 / (1 + s * tau) for tau in mem) / len(mem) if mem else 1
        R = 1 - f + f * kernel
        transfer = np.exp(-2 * dx * s * R / (u + np.sqrt(u * u + 4 * disp * s * R)))
        section = np.fft.irfft(f0 * transfer)
        mobile = np.fft.irfft(f0 * transfer / R)
        side = np.fft.irfft(f0 * transfer * kernel / R)
        v = np.interp(tb, t, section)
        c, var, peak, cdf = moments(tb, v)
        contrasts = {}
        if mem:
            for p in probes:
                if p["group"] != "last" or p["series"] != k:
                    continue
                assert abs(p["distance"] - end[0]) < 1e-4
                i = round(p["t"] / h)
                assert t[i] == p["t"]
                contrasts[p["phase"]] = {
                    "time": p["t"],
                    "bank_over_section": side[i] / section[i],
                    "center_over_section": mobile[i] / section[i],
                    "predicted_above": bool(side[i] > mobile[i]),
                    "measured_above": p["bank_above_center"],
                    "match": bool((side[i] > mobile[i]) == p["bank_above_center"]),
                }
            assert len(contrasts) == 2
        checks = {}
        for name, arr in (("section", section), ("mobile", mobile), ("bank", side)):
            minimum = arr.min()
            early = abs(arr[t < ta[0]]).sum() * h
            mass_error = abs(h * arr.sum() - 1)
            checks[name] = {
                "min_per_s": minimum,
                "early_mass": early,
                "mass_error": mass_error,
                "passes": bool(minimum >= -1e-11 and max(early, mass_error) < 1e-6),
            }
        outside = h * (
            section[t < tb[0]].sum() + section[t > tb[-1]].sum() + 0.5 * (v[0] + v[-1])
        )
        result[arm] = {
            "dispersion_m2_s": disp,
            "fraction": f,
            "memory_s": mem,
            "checks": checks,
            "passes": all(z["passes"] for z in checks.values()),
            "outside_mass": outside,
            "cumulative_distance_s": np.trapezoid(abs(cdf - cdf_c), tb),
            "peak_error_s": peak - peak_c,
            "center_error_s": c - tc,
            "variance_error_s2": var - vc,
            "probes": contrasts,
        }
    return result


def main():
    verify("pulse")
    cases = {}
    for k in RAW:
        g = read("geometry.json")[str(k)]
        probes = read("probes.json")["data"]
        coarse = experiment(k, g, probes, 0.25)
        fine = experiment(k, g, probes, 0.125)
        for arm, y in fine.items():
            q = coarse[arm]
            y["coarse_passes"] = q["passes"]
            y["distance_change_s"] = (
                y["cumulative_distance_s"] - q["cumulative_distance_s"]
            )
            y["peak_change_s"] = y["peak_error_s"] - q["peak_error_s"]
            y["phase_change"] = any(
                v["match"] != q["probes"][phase]["match"]
                for phase, v in y["probes"].items()
            )
        cases[str(k)] = fine
    assert len(cases) == 6
    summary = {}
    for arm in next(iter(cases.values())):
        rs = [v[arm] for v in cases.values()]
        ref = {
            "symmetric": "equal_symmetric",
            "split": "equal_split",
            "all": "equal_all",
        }.get(arm, "equal")
        wins = {
            name: sum(
                int(v[arm]["cumulative_distance_s"] < v[name]["cumulative_distance_s"])
                for v in cases.values()
            )
            for name in ("bed", "bulk", "equal", ref)
        }
        hit = sum(
            bool(y["probes"]) and all(z["match"] for z in y["probes"].values())
            for y in rs
        )
        summary[arm] = {
            "controls_pass": sum(y["passes"] and y["coarse_passes"] for y in rs),
            "both_probes_match": hit,
            "distance_wins": wins,
            "median_distance_s": np.median([y["cumulative_distance_s"] for y in rs]),
            "median_abs_variance_error_s2": np.median(
                [abs(y["variance_error_s2"]) for y in rs]
            ),
            "median_abs_peak_s": np.median([abs(y["peak_error_s"]) for y in rs]),
            "maximum_grid_difference_s": max(abs(y["distance_change_s"]) for y in rs),
            "maximum_peak_change_s": max(abs(y["peak_change_s"]) for y in rs),
            "changed_phase_cases": sum(y["phase_change"] for y in rs),
        }
    finish("pulse", {"series": cases, "summary": summary})


if __name__ == "__main__":
    main()
