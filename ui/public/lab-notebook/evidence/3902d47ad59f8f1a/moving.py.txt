"""Conservative two-velocity first-passage test on the rough-bank data.

Boundary condition is equal concentration across the section. The bed
clock acts independently at fixed mean speed, a modeling assumption.
"""

import numpy as np

from pulse import RAW, moments
from source import earlier, finish, read, verify


def transfer(s, u, variance, gap, bed, beta, dx):
    # Clock time changes have unit mean rate and variance 2*bed/u² per s.
    z = 2 * s / (1 + np.sqrt(1 + 4 * bed * s / u**2))
    if beta is None:
        k = bed + variance * gap
        mix = np.exp(-2 * dx * s / (u + np.sqrt(u * u + 4 * k * s)))
        return 0, mix, mix
    bank = beta * u
    f = variance / (variance + (u - bank) ** 2)
    core = (u - f * bank) / (1 - f)
    assert abs((1 - f) * core + f * bank - u) < 1e-12
    assert abs((1 - f) * (core - u) ** 2 + f * (bank - u) ** 2 - variance) < 1e-12
    # Local residence in the two strips obeys detailed balance by area.
    ab = f / gap
    ba = (1 - f) / gap
    if bank == 0:
        ratio = ba / (z + ba)
        fast = np.exp(-dx * (z + ab * (1 - ratio)) / core)
        return f, fast, fast * ratio
    # Spatial matrix exponential applied to the equal-concentration vector.
    a, b, c, d = -(z + ab) / core, ab / core, ba / bank, -(z + ba) / bank
    split = np.sqrt((a - d) ** 2 + 4 * b * c)
    large = (a + d + split) / 2
    small = (a + d - split) / 2
    base = np.exp(small * dx)
    ratio = (np.exp(large * dx) - base) / split
    return f, base + ratio * (a + b - small), base + ratio * (c + d - small)


def test(k, left, right, h, probes):
    g = read("geometry.json")[str(k)]
    u, w, d, star, var = (g[j] for j in ("u", "w", "d", "star", "variance"))
    variance = max(0, var - (star / 0.41) ** 2)
    gap = (w / (2 * np.pi)) ** 2 / (0.23 * d * star)
    bed = 5.93 * d * star
    start, ta, ya = RAW[k][left]
    end, tb, yb = RAW[k][right]
    dx = end[0] - start[0]
    _, _, measured_peak, measured = moments(tb, np.array(yb))
    t = np.arange(0, 16384, h)
    s = 2j * np.pi * np.fft.rfftfreq(len(t), h)
    inp = np.interp(t, ta, ya, left=0, right=0)
    a = np.fft.rfft(inp / (inp.sum() * h))
    arms = {}
    for arm, beta in (
        ("steady", None),
        ("still", 0),
        ("quarter", 0.25),
        ("half", 0.5),
        ("three_quarters", 0.75),
    ):
        f, x, y = transfer(s, u, variance, gap, bed, beta, dx)
        center = np.fft.irfft(a * x)
        bank = np.fft.irfft(a * y)
        section = (1 - f) * center + f * bank
        curves = (center, bank, section)
        early = max(abs(arr[t < ta[0]]).sum() * h for arr in curves)
        minval = min(arr.min() for arr in curves)
        mass = max(abs(h * arr.sum() - 1) for arr in curves)
        v = np.interp(tb, t, section)
        _, _, peak, predicted = moments(tb, v)
        signs = {}
        if right == -1 and beta is not None:
            for p in probes:
                if p["series"] != k or p["group"] != "last":
                    continue
                i = round(p["t"] / h)
                signs[p["phase"]] = bool(
                    (bank[i] > center[i]) == p["bank_above_center"]
                )
            assert len(signs) == 2
        arms[arm] = {
            "stationary_fraction": f if beta == 0 else 0,
            "bank_fraction": f,
            "bank_to_mean": beta,
            "gap_s": gap,
            "steady_dispersion_m2_s": bed + variance * gap,
            "minimum_per_s": minval,
            "early_mass": early,
            "mass_error": mass,
            "passes": bool(minval >= -1e-11 and max(mass, early) < 1e-6),
            "outside_mass": h
            * (
                section[t < tb[0]].sum()
                + section[t > tb[-1]].sum()
                + 0.5 * (v[0] + v[-1])
            ),
            "distance_s": np.trapezoid(abs(predicted - measured), tb),
            "peak_error_s": peak - measured_peak,
            "probe_matches": signs,
        }
    return arms


def both(k, lhs, rhs):
    probes = read("probes.json")["data"]
    coarse = test(k, lhs, rhs, 0.25, probes)
    fine = test(k, lhs, rhs, 0.125, probes)
    for arm, r in fine.items():
        c = coarse[arm]
        r.update(
            coarse_pass=c["passes"],
            grid_difference_s=r["distance_s"] - c["distance_s"],
            peak_difference_s=r["peak_error_s"] - c["peak_error_s"],
            signs_changed=r["probe_matches"] != c["probe_matches"],
        )
    return fine


def main():
    verify("moving")
    base = earlier("pulse")["series"]
    series = {str(k): both(k, 0, -1) for k in RAW}
    check = {"first_middle": both(3400, 0, 1), "middle_last": both(3400, 1, -1)}
    summary = {}
    for arm in series["2800"]:
        rows = [v[arm] for v in series.values()]
        gains = {
            name: sum(
                int(v[arm]["distance_s"] < base[k][name]["cumulative_distance_s"])
                for k, v in series.items()
            )
            for name in ("bulk", "equal_symmetric", "symmetric")
        }
        gains["steady"] = sum(
            int(v[arm]["distance_s"] < v["steady"]["distance_s"])
            for v in series.values()
        )
        summary[arm] = {
            "controls_pass": sum(
                r["passes"] and r["coarse_pass"] and abs(r["grid_difference_s"]) < 0.01
                for r in rows
            ),
            "correct_pairs": sum(
                len(r["probe_matches"]) == 2 and all(r["probe_matches"].values())
                for r in rows
            ),
            "wins": gains,
            "median_distance_s": np.median([r["distance_s"] for r in rows]),
            "median_abs_peak_s": np.median([abs(r["peak_error_s"]) for r in rows]),
            "max_grid_change_s": max(abs(r["grid_difference_s"]) for r in rows),
        }
    finish("moving", {"series": series, "summary": summary, "segments3400": check})


if __name__ == "__main__":
    main()
