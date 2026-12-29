"""Causal kinematic-wave experiment for measured Thermalito release changes."""

import sys

import numpy as np

from gridley_history import change, hourly
from gridley_issued import groups
from gridley_packet import row, section
from gridley_release import LEADS, line
from gridley_sources import H, save


def initialize(a, fit, length, n, scale):
    power = fit["power"]
    factor = fit["scale"] * scale
    dx = length / n
    # The substep bound uses only the survey maximum, never a future flow.
    maxflow = fit["flow_bounds"][1]
    speed = maxflow ** (1.0 - power) / (power * factor)
    count = int(np.ceil(H * speed / (0.8 * dx)))
    dt = H / count
    cells = np.repeat((factor * a**power)[:, None], n, axis=1)
    return cells, dt, dx, count


def evolve(history, hours, n=12, scale=1.0):
    fit = section()
    power = fit["power"]
    factor = fit["scale"] * scale
    assert np.isfinite(history).all() and np.min(history) > 0
    assert np.max(history) <= fit["flow_bounds"][1]
    length = fit["length_m"]
    cells, dt, dx, count = initialize(history[:, 0], fit, length, n, scale)
    initial = np.sum(cells, axis=1) * dx
    cumulative = np.zeros(len(cells))
    upstream = np.zeros_like(cumulative)
    downstream = np.zeros_like(cumulative)
    flow = (cells / factor) ** (1.0 / power)
    peak_mass_error = 0.0
    out = {}
    total = history.shape[1] - 1 + max(hours)
    for interval in range(total):
        after = interval + 1 - (history.shape[1] - 1)
        value = history[:, min(interval, history.shape[1] - 1)]
        if after == 1:
            out[0] = flow[:, -1].copy()
        for _ in range(count):
            downstream += flow[:, -1] * dt
            upstream += value * dt
            cumulative += (value - flow[:, -1]) * dt
            cells[:, 0] += dt / dx * (value - flow[:, 0])
            cells[:, 1:] += dt / dx * (flow[:, :-1] - flow[:, 1:])
            flow = (cells / factor) ** (1.0 / power)
        budget = np.sum(cells, axis=1) * dx - initial - cumulative
        peak_mass_error = max(peak_mass_error, float(np.max(abs(budget))))
        assert np.min(cells) > 0 and np.isfinite(flow).all()
        if after in hours:
            out[after] = flow[:, -1].copy()
    mass = np.sum(cells, axis=1) * dx - initial
    residual = max(peak_mass_error, float(np.max(abs(upstream - downstream - mass))))
    maxq = np.max(history)
    courant = maxq ** (1.0 - power) / (power * factor) * dt / dx
    assert residual < 0.005 and courant <= 0.81
    return out, {
        "substeps_per_hour": count,
        "max_courant_bound": courant,
        "mass_error_m3": residual,
        "minimum_flow": np.min(flow),
        "peak_discharge": maxq,
        "max_abs_storage_change": np.max(abs(mass)),
    }


def controls():
    pulses = np.array(
        [
            [40.0, 40.0, 40.0, 40.0, 40.0],
            [40.0, 225.0, 225.0, 225.0, 225.0],
            [225.0, 40.0, 40.0, 40.0, 40.0],
            [40.0, 225.0, 40.0, 40.0, 40.0],
            [40.0, 90.0, 170.0, 50.0, 40.0],
        ]
    )
    out = {}
    for n in (6, 12, 24):
        series, checks = evolve(pulses, (1, 3, 6, 24, 48), n)
        assert abs(series[48][0] - 40.0) < 1.0e-9
        assert np.max(abs(series[48] - pulses[:, -1])) < 1.0e-5
        checks["tail_error"] = np.max(abs(series[48] - pulses[:, -1]))
        checks["hour_one"] = series[1].tolist()
        out[n] = checks
    return out


def bench(group, n=12, scale=1.0, civil=False, by_lead=False):
    t, q, _, u = hourly(group, civil)
    r = line(t, q, u, "THA85")
    g = line(t, q, u, "GRL20")
    i = np.arange(30, len(t) - (1 if by_lead else max(LEADS)) - 1)
    # Late short leads stay eligible even when day one is unavailable.
    if by_lead:
        g = np.pad(g, (0, max(LEADS)), constant_values=np.nan)
    releases = r[i[:, None] - np.arange(24, -1, -1)]
    eligible = np.isfinite(releases).all(1) & (releases > 0).all(1) & np.isfinite(g[i])
    i = i[eligible]
    hist = releases[eligible]
    if not len(i):
        return {"eligible": 0}
    out, diagnostic = evolve(hist, tuple(h + 1 for h in LEADS), n, scale)
    active = change(r[i - 1], r[i]) != 0
    prev = i[:, None] - np.arange(4, 28)
    dif = g[prev] - r[prev - 3]
    offset = np.array(
        [np.nanmedian(z) if np.isfinite(z).sum() >= 6 else 0.0 for z in dif]
    )
    base = g[i]
    all_pulses = np.where(change(r[:-1], r[1:]) != 0)[0] + 1
    cluster = (
        np.cumsum(np.diff(all_pulses, prepend=-48) > 24)
        if len(all_pulses)
        else np.array([])
    )
    if len(cluster):
        peak = all_pulses[np.argmax(abs(r[all_pulses] - r[all_pulses - 1]))]
        peak_id = cluster[np.where(all_pulses == peak)[0][0]]
        no_peak = ~np.isin(i, all_pulses[cluster == peak_id])
        diagnostic["largest_release_time"] = int(t[peak])
    else:
        no_peak = np.ones(len(i), bool)
    result = {}
    for h in LEADS:
        obs = g[i + h + 1]
        predicted = out[h + 1]
        hydro = predicted - out[0] + base
        fixed = base + r[i + min(h + 1 - 3, 0)] - r[i - 3]
        predictions = {
            "hold": base,
            "three": np.maximum(0.0, fixed),
            "conserved": predicted,
            "change_only": np.maximum(0.0, hydro),
            "offset": np.maximum(0.0, predicted + offset),
        }
        result[h] = {
            k: row(obs, base, predictions, take)
            for k, take in (
                ("pulse", active),
                ("quiet", ~active),
                ("all", np.ones(len(i), bool)),
                ("pulse_without_largest", active & no_peak),
            )
        }
    return {
        "eligible": len(i),
        "triggered": int(active.sum()),
        "diagnostics": diagnostic,
        "leads": result,
    }


def main(mode):
    if mode == "open":
        save("wave-controls", controls())
    for g in groups(mode):
        report = {}
        for name, opts in [
            ("fixed", {}),
            ("coarse", {"n": 6}),
            ("fine", {"n": 24}),
            ("wider", {"scale": 1.15}),
            ("narrower", {"scale": 0.85}),
            ("civil", {"civil": True}),
        ]:
            v = bench(g, **opts)
            report[name] = v
            if v["eligible"]:
                print(
                    g,
                    name,
                    v["eligible"],
                    v["triggered"],
                    [
                        round(float(x["rmse"]), 2)
                        for x in v["leads"][3]["pulse"].values()
                        if x["n"]
                    ],
                    flush=True,
                )
        save("wave-" + g, report)


if __name__ == "__main__":
    main(sys.argv[1])
