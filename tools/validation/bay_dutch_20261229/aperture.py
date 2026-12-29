"""Representative barrier response against Delft's M1000 physical points.

No fit. Integrate storage and inertia by a scalar implicit midpoint solve
at each time. The quadrature exactly closes the corresponding quadratic
energy, apart from round-off. Positive discharge is into the basin.
"""

import json
from pathlib import Path

import numpy as np
from fdmr_py import gate_device_flow
from scipy.interpolate import CubicSpline

from zeedata import save

PERIOD = 12.4206 * 3600
G = 9.81
LENGTH_M = 38070.3
DEPTH_M = 3.050e9 / 362.0e6
WIDTH_DEPTH = 80000.0
N = 0.026
REFERENCE = np.array([80000.0, 90000.0, 100000.0])
MARKS = json.loads(Path("aperture-marks.json").read_text())
AXES = {
    "ebb": ((149.5, 1053.5), (182.0, 663.0)),
    "flood": ((151.0, 1051.0), (850.0, 1335.0)),
}
# dynamic length factor, bed length factor, total area (km2), range (m),
# use measured shape, only incremental opening loss.
SCENARIOS = {
    "no_inertia": (0.0, 0.0, 362, 2.8, False, False),
    "inertia_only": (1.0, 0.0, 362, 2.8, False, False),
    "momentum": (1.0, 1.0, 362, 2.8, False, False),
    "short": (0.5, 0.5, 362, 2.8, False, False),
    "long": (2.0, 2.0, 362, 2.8, False, False),
    "increment": (1.0, 1.0, 362, 2.8, False, True),
    "small_basin": (1.0, 1.0, 304, 2.8, False, False),
    "full_basin": (1.0, 1.0, 452, 2.8, False, False),
    "neap": (1.0, 1.0, 362, 2.3, False, False),
    "spring": (1.0, 1.0, 362, 3.1, False, False),
    "curve_no_inertia": (0.0, 0.0, 362, 2.8, True, False),
    "curve_momentum": (1.0, 1.0, 362, 2.8, True, False),
    "curve_increment": (1.0, 1.0, 362, 2.8, True, True),
}


def map_readings():
    pts = []
    for sign, ((x0, x1), (y0, y1)) in AXES.items():
        for kind, readings in MARKS[sign].items():
            for x, y in readings:
                pts.append(
                    {
                        "direction": sign,
                        "method": kind,
                        "x": x,
                        "y": y,
                        "area_m2": 10000.0 + 90000.0 * (x - x0) / (x1 - x0),
                        "ratio": 1.0 - 0.6 * (y - y0) / (y1 - y0),
                        "touching_low_aperture_symbol": (x == 215.5 and y == 1033),
                    }
                )
    assert len(pts) == 25
    return pts


def tide(n):
    # OS4 readings are from an independent tide figure, not the scored response.
    t = PERIOD * (np.arange(n) + 0.5) / n
    h = np.array(MARKS["os4"]["hours"])
    y = (1076.5 - np.array(MARKS["os4"]["mean_curve_y"])) / 157.0
    curve = CubicSpline(
        np.r_[h, h[0] + PERIOD / 3600.0], np.r_[y, y[0]], bc_type="periodic"
    )
    sample = curve(t / 3600)
    shape = (sample - sample.mean()) / np.ptp(sample)
    sym = 0.5 * np.cos(t * 2 * np.pi / PERIOD)
    return np.stack(
        [(shape if p[4] else sym) * p[3] for p in SCENARIOS.values()], axis=1
    )[:, :, None]


def fixed(area):
    # Native drowned rectangle at a fixed 0.10 m head, checked both ways.
    flows = []
    for a in area:
        spec = (0, float(a / 10.0), -11.0, 10.0, 1.0, 1.0, 1.0, 1.0, 1.0)
        q = gate_device_flow(spec, 0.10, 0.0)
        assert np.isclose(q, a * np.sqrt(2 * G * 0.1), rtol=1e-13)
        assert np.isclose(q, -gate_device_flow(spec, 0.0, 0.10), rtol=1e-13)
        flows.append(q)
    return np.array(flows)


def integrate(area, n, cycles=32):
    forcing = tide(n)
    dt = PERIOD / n
    inertia, friction, basin, _, _, increment = [
        p[:, None] for p in np.array(list(SCENARIOS.values())).T
    ]
    basin = basin * 1.0e6
    mass = inertia * LENGTH_M / (3 * G * WIDTH_DEPTH)
    bed = friction * LENGTH_M / 4 * N**2 / (WIDTH_DEPTH**2 * DEPTH_M ** (4 / 3))
    obstruction = (
        1.0 / np.asarray(area)[None, :] ** 2 - increment / WIDTH_DEPTH**2
    ) / (2 * G)
    R = bed + np.maximum(0.0, obstruction)
    # z_midpoint = z_start + Q_midpoint * dt / (2 S). Solve for Q_midpoint.
    history_term = 2 * mass / dt
    linear = history_term + dt / (2 * basin)
    z = np.zeros_like(R)
    q = np.zeros_like(z)
    for cycle in range(cycles):
        s0 = z.copy()
        q0 = q.copy()
        pos = np.zeros_like(z)
        neg = np.zeros_like(z)
        volume = np.zeros_like(z)
        drive = np.zeros_like(z)
        friction_loss = np.zeros_like(z)
        exchanged = np.zeros_like(z)
        for sea in forcing:
            rhs = sea - z + history_term * q
            mid = 2 * rhs / (linear + np.sqrt(linear**2 + 4 * R * np.abs(rhs)))
            q = np.where(mass > 0, 2 * mid - q, 0.0)
            z = z + dt * mid / basin
            pos = np.maximum(pos, mid)
            neg = np.maximum(neg, -mid)
            volume += dt * mid
            drive += dt * sea * mid
            friction_loss += dt * R * np.abs(mid) ** 3
            exchanged += dt * abs(mid)
        if cycle == cycles - 2:
            oldpos = pos.copy()
            oldneg = neg.copy()
    net_energy = 0.5 * (basin * (z**2 - s0**2) + mass * (q**2 - q0**2))
    assert np.isfinite(z).all() and np.all(
        (pos > 0.0) & (neg > 0.0) & (friction_loss > 0.0)
    )
    diagnostics = {
        "steps_per_cycle": n,
        "cycles": cycles,
        "largest_peak_relative_change_final_cycle": float(
            max(np.max(abs(pos - oldpos) / pos), np.max(abs(neg - oldneg) / neg))
        ),
        "max_endpoint_stage_drift_m": float(abs(z - s0).max()),
        "max_endpoint_flow_drift_m3s": float(abs(q - q0).max()),
        "max_volume_residual_m3": float(abs((z - s0) * basin - volume).max()),
        "max_energy_residual_fraction": float(
            np.max(abs(net_energy - drive + friction_loss) / friction_loss)
        ),
    }
    return {
        k: {"ebb": neg[i], "flood": pos[i], "prism": exchanged[i] / 2}
        for i, k in enumerate(SCENARIOS)
    }, diagnostics


def evaluate(points, out, reference):
    pred = {}
    groups = {}
    for j, row in enumerate(points):
        d = row["direction"]
        p = out[d][3 * j : 3 * (j + 1)] / out[d][-3 + reference]
        a = p[0]
        err = a - row["ratio"]
        outside = max(0.0, min(p) - row["ratio"] - 0.007, row["ratio"] - 0.007 - max(p))
        pred[j] = {
            "ratio": a,
            "error": err,
            "x_sensitivity_min": min(p),
            "x_sensitivity_max": max(p),
            "distance_to_reading_envelope": outside,
        }
        categories = [d + "_" + row["method"], d, row["method"]]
        if not row["touching_low_aperture_symbol"]:
            categories.append("unflagged_only")
        for label in categories:
            groups.setdefault(label, []).append((err, outside))
    stats = {}
    for label, values in groups.items():
        e, r = np.array(values).T
        stats[label] = {
            "n": len(e),
            "bias": e.mean(),
            "mae": abs(e).mean(),
            "rmse": np.sqrt((e**2).mean()),
            "mean_outside": r.mean(),
            "inside_reading_envelope": int((r == 0.0).sum()),
        }
    return {"summary": stats, "points": [pred[j] for j in range(len(points))]}


def main():
    points = map_readings()
    areas = [
        row["area_m2"] + off for row in points for off in (0.0, -500.0, 500.0)
    ] + REFERENCE.tolist()
    raw = fixed(areas)
    solved, d = integrate(areas, 720)
    fine, e = integrate(areas, 1440)
    solved["fixed"] = {"flood": raw, "ebb": raw}
    records = {}
    for case, model in solved.items():
        entry = {}
        if case != "fixed":
            entry["original_prism_m3"] = model["prism"][-3]
            entry["difference_vs_historical_mean_m3"] = model["prism"][-3] - 1.23e9
        for i, a in enumerate(REFERENCE):
            res = evaluate(points, model, i)
            if case != "fixed":
                check = evaluate(points, fine[case], i)
                diffs = np.array(
                    [
                        x["ratio"] - y["ratio"]
                        for x, y in zip(res["points"], check["points"], strict=True)
                    ]
                )
                res["max_refinement_change"] = abs(diffs).max()
                res["sensitive_rows"] = np.flatnonzero(abs(diffs) > 0.005).tolist()
            entry[str(int(a))] = res
        records[case] = entry
    save("aperture", {"points": points, "diagnostics": [d, e], "responses": records})
    print("diagnostics", d, e)
    for k, v in records.items():
        z = v["80000"]["summary"]
        print(
            k,
            round(v.get("original_prism_m3", 0) / 1e6, 1),
            *[
                round(z[f]["mae"], 4)
                for f in ("discharge", "stage_rate", "ebb", "flood", "unflagged_only")
            ],
        )


if __name__ == "__main__":
    main()
