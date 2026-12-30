"""Drive pressure modes with the full measured clock of the original simulated water."""

import json
import sys
from pathlib import Path

import numpy as np
from aperture import ROOT as PREVIOUS
from circulation import DT
from replay import DATES
from stage_ports import inverse

KEYS = ("216", "219")
VARIANTS = ("friction", "inertia", "equal", "potential")


def compare(old, q):
    live = (abs(old) > 1.0e-8) & (abs(q) > 1.0e-8)
    ratio = float(np.sum(abs(q)) / np.sum(abs(old)))
    agree = float(np.mean(old[live] * q[live] > 0))
    return {
        "gross_ratio": ratio,
        "agreement": agree,
        "pairs": int(live.sum()),
        "gross_m3": float(abs(q).sum() * DT),
        "net_m3": float(q.sum() * DT),
        "mae_m3_s": float(np.mean(abs(q - old))),
        "rmse_m3_s": float(np.mean((q - old) ** 2) ** 0.5),
        "passed": bool(0.8 <= ratio <= 1.2 and agree >= 0.9),
    }


def grade(actual, q, vol, previous):
    change = np.diff(vol)
    net = q[:, 0] - q[:, 1]
    mass = change - DT * net
    worst = float(abs(mass).max())
    error = float(np.sum(abs(mass)) / max(1.0, DT * abs(q).sum()))
    assert error < 1.0e-7
    data = {
        "max_residual_m3": worst,
        "relative_error": error,
        "total_wet_volume_m3": float(np.mean(vol)),
        "storage_bias_m3": float(np.mean(vol - previous)),
        "storage_change_m3": float(vol[-1] - vol[0]),
        "storage_rmse_m3": float(np.mean((vol - previous) ** 2) ** 0.5),
        "storage_rate_rmse_m3_s": float(
            np.mean(((np.diff(previous) - change) / DT) ** 2) ** 0.5
        ),
    }
    data["faces"] = {
        name: compare(actual[:, i], q[:, i]) for i, name in enumerate(KEYS)
    }
    data["passed"] = all(d["passed"] for d in data["faces"].values())
    return data


def levels(z):
    head = z[:, 0] - z[:, 1]
    pressure = 0.5 * (head[:-1] + head[1:])
    stage = z.mean(axis=1)
    return pressure, stage, 0.5 * (stage[1:] + stage[:-1])


def quasi(pressure, c):
    return np.sign(pressure) * c * np.sqrt(abs(pressure))


def scalar(data, c):
    dh, _, _ = levels(data["stage"])
    q = quasi(dh, c)
    return grade(
        data["q"], np.column_stack((q, q)), np.zeros(len(q) + 1), np.zeros(len(q) + 1)
    )


def evaluate_static(records, clocks):
    res = {}
    prior = json.loads((PREVIOUS / "aperture.json").read_bytes())
    for cap, masks in records.items():
        for mask, rows in masks.items():
            if mask == "fixed":
                continue
            row = rows["0.0"]
            if row.get("valid"):
                name = f"{mask}-{cap}"
                res[name] = {
                    d: scalar(data, row["conductance"]) for d, data in clocks.items()
                }
        if cap in ("40", "100", "200"):
            limit = prior[f"mapped-{cap}-20"]["conductance"]
            res["all-head-at-entrance-" + cap] = {
                d: scalar(data, limit) for d, data in clocks.items()
            }
    return res


def interpolate(rows, values, field):
    x = np.array(sorted(map(float, rows)))
    if not (x[0] <= values.min() and x[-1] >= values.max()):
        raise ValueError("Out of stage range")
    if not all(r.get("valid", False) for r in rows.values()):
        raise ValueError("Invalid elevation")
    return np.interp(values, x, [rows[str(h)][field] for h in x])


def unsteady(dh, c, m, initial):
    q = np.zeros_like(dh)
    err = []
    prior = initial
    for j, (h, cap, mass) in enumerate(zip(dh, c, m, strict=True)):
        f = mass / DT
        k = cap**-2
        q[j] = inverse(h + f * prior, f, k)
        err.append(abs(h - f * (q[j] - prior) - k * q[j] * abs(q[j])))
        prior = q[j]
    assert max(err) < 1.0e-9
    return q, float(max(err))


def assemble(q, volume, weights):
    """Flux orientation is positive from 216 to 219 at both ends."""
    rate = np.diff(volume) / DT
    return np.column_stack((q + weights * rate, q - (1.0 - weights) * rate))


def stage_clock(data, rows):
    stage = data["stage"]
    dh, endpoint, mid = levels(stage)
    cap = interpolate(rows, mid, "conductance")
    inertia = interpolate(rows, mid, "inertia")
    share = interpolate(rows, mid, "pressure_share")
    volume = interpolate(rows, endpoint, "volume_m3")
    qs = quasi(dh, cap)
    init = quasi(
        stage[0, 0] - stage[0, 1], interpolate(rows, endpoint[:1], "conductance")[0]
    )
    qi, error = unsteady(dh, cap, inertia, init)
    result = {
        "pressure_error_m": error,
        "initial_m3_s": float(init),
        "mean_C": float(cap.mean()),
        "mean_share": float(share.mean()),
    }
    q = {}
    for key in VARIANTS:
        storage = key in ("equal", "potential")
        v = volume if storage else np.zeros_like(volume)
        q[key] = assemble(
            qs if key == "friction" else qi, v, share if key == "potential" else 0.5
        )
        result[key] = grade(data["q"], q[key], v, data["volume"] if storage else v)
    return result, q


def tidy(item):
    return " ".join(
        f"{z['gross_ratio'] * 100:.1f}/{z['agreement'] * 100:.1f}/{z['rmse_m3_s']:.2f}"
        for z in item["faces"].values()
    )


def grade_all(work, out):
    allrows = {
        str(k): json.loads((work / f"grid-{k}.json").read_bytes())
        for k in (40, 100, 200, 400)
    }
    clocks = {}
    for d in DATES:
        with np.load(work / (d + ".npz")) as data:
            clocks[d] = dict(data)
    static = evaluate_static(allrows, clocks)
    dynamic = {}
    for k, periods in static.items():
        print(k, " | ".join(map(tidy, periods.values())))
    for width, groups in allrows.items():
        for name, rows in groups.items():
            if len(rows) < 2:
                continue
            key = name + "-" + width
            if not all(v.get("valid") for v in rows.values()):
                print("Excluded", key)
                continue
            days = dynamic[key] = {}
            for d, archive in clocks.items():
                days[d], q = stage_clock(archive, rows)
                if width == "100" and name == "mapped":
                    np.savez(work / (d + "-series.npz"), **q)
            for kind in VARIANTS:
                print(key, kind, " | ".join(tidy(v[kind]) for v in days.values()))
            print(
                "volumes",
                key,
                [
                    (
                        round(v["potential"]["total_wet_volume_m3"]),
                        round(v["potential"]["storage_rate_rmse_m3_s"], 2),
                        round(v["mean_share"], 3),
                    )
                    for v in days.values()
                ],
            )
    print(
        "water residual",
        max(
            d[k]["relative_error"]
            for x in dynamic.values()
            for d in x.values()
            for k in VARIANTS
        ),
    )
    for name, item in (("grid", allrows), ("reference", static), ("response", dynamic)):
        (out / (name + ".json")).write_text(
            json.dumps(item, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    grade_all(*map(Path, sys.argv[1:3]))
