"""Fixed-frequency flow, velocity, stage and storage diagnostics. No time shifting."""

import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from water import CASES, LOCAL, SITES, digest

PST = timezone(-timedelta(hours=8))
PERIOD = 745 * 60
OMEGA = 2 * np.pi / PERIOD
UNITS = {1: ("FEET", 0.3048), 20: ("CFS", 0.028316846592), 21: ("FT/SEC", 0.3048)}


def components(arrays):
    paired = np.isfinite(np.array(arrays)).all(axis=0)
    if paired.mean() < 0.75:
        return None
    basis = np.exp(-1j * OMEGA * np.flatnonzero(paired) * 900)
    return [
        2 * np.dot(v[paired] - v[paired].mean(), basis) / paired.sum() for v in arrays
    ]


def pair(model, obs):
    mask = np.isfinite(model + obs)
    result = {"paired": int(mask.sum()), "n": len(mask)}
    c = components([model, obs])
    if c is None or min(map(abs, c)) < 1.0e-9:
        return result
    a, b = c
    rho = float(np.corrcoef(model[mask], obs[mask])[0, 1])
    result.update(
        model_amplitude=abs(a),
        measured_amplitude=abs(b),
        correlation=rho,
        delay_minutes=-np.angle(a * np.conjugate(b)) / OMEGA / 60
        if rho >= 0.3
        else None,
        model_mean=float(model[mask].mean()),
        observed_mean=float(obs[mask].mean()),
    )
    return result


def storage(sim, obs, stage):
    c = components([sim, obs, stage])
    if c is None:
        return None
    model, measured, z = c
    unit = -1j * OMEGA * z
    missing = measured - model
    if min(abs(unit), abs(missing)) < 1.0e-9:
        return None
    return {
        "flow_difference_m3s": abs(missing),
        "volume_scale_m3": abs(missing) / OMEGA,
        "stage_amplitude_m": abs(z),
        "synchronous_area_scale_m2": abs(missing / unit),
        "extra_storage_angle_deg": np.angle(missing / unit, deg=True),
    }


def screen(rows, clock):
    values = {(s, code): np.full(len(clock), np.nan) for s in SITES for code in UNITS}
    count = Counter()
    for row in rows:
        site, code = row["stationId"], row["SENSOR_NUM"]
        if (site, code) not in values or row["durCode"] != "E":
            raise ValueError("Unexpected record")
        t = (
            datetime.strptime(row["date"], "%Y-%m-%d %H:%M")
            .replace(tzinfo=PST)
            .timestamp()
        )
        if not clock[0] <= t <= clock[-1]:
            continue
        unit, factor = UNITS[code]
        v = row["value"]
        if t % 900 or row["units"].strip() != unit:
            count["clock_or_unit"] += 1
        elif (row["dataFlag"] or "").strip():
            count["flagged"] += 1
        elif v is None or v in (-9999, -9998, -9997) or not np.isfinite(v):
            count["invalid"] += 1
        else:
            idx = int((t - clock[0]) // 900)
            if np.isfinite(values[site, code][idx]):
                raise ValueError("Duplicate reading")
            values[site, code][idx] = v * factor
            count["usable"] += 1
    return values, count


def read(folder, date):
    raw = []
    receipts = {}
    for site in ("TRN", "RRI"):
        name = date + "-" + site + ".json"
        p = folder / "web" / name
        receipt = json.loads(p.with_suffix(".json.meta").read_bytes())
        if receipt["status"] != 200 or receipt["sha256"] != digest(p):
            raise ValueError("Public archive changed")
        receipts[name] = receipt
        raw.extend(json.loads(p.read_bytes()))
    return raw, receipts


def analyze(folder):
    archive = {}
    results = {}
    for date, ref in CASES.items():
        x = np.load(folder / (date + ".npz"))
        clock = x["clock"]
        assert clock[0] == ref["issue"] + 900 and clock[-1] == ref["last"]
        records, receipts = read(folder, date)
        archive.update(receipts)
        v, screening = screen(records, clock)
        controls = {
            s: {"q": pair(x[s + "q"], v[s, 20]), "stage": pair(x[s + "z"], v[s, 1])}
            for s in SITES
        }
        trn = controls["TRN"]
        trn["discharge_velocity"] = pair(v["TRN", 20], v["TRN", 21])
        trn["storage"] = storage(x["TRNq"], v["TRN", 20], v["TRN", 1])
        geometry = {}
        for code in LOCAL:
            k = str(code)
            q = x[k + "q"]
            a, b, vol = components([q[:, 0], q[:, 1], x[k + "vol"]])
            change = x[k + "storage_delta"]
            residual = change - x[k + "face_net"]
            u, d, length = x[k + "topology"]
            geometry[k] = {
                "start": int(u),
                "end": int(d),
                "length_m": length,
                "mean_area_m2": x[k + "area"].mean(),
                "volume_amplitude_m3": abs(vol),
                "end_difference_m3s": abs(a - b),
                "interior_start_m3s": abs(a),
                "interior_end_m3s": abs(b),
                "balance_rms_m3": np.sqrt(np.mean(residual**2)),
                "change_rms_m3": np.sqrt(np.mean(change**2)),
            }
        qsum = sum(x[str(k) + "q"][:, 1] for k in (172, 25, 27)) - sum(
            x[str(k) + "q"][:, 0] for k in (26, 30)
        )
        branch = sum(x[str(k) + "vol"] for k in (172, 173, 174))
        results[date] = {
            "screening": screening,
            "sites": controls,
            "channels": geometry,
            "junction26_net_rmse_m3s": np.sqrt(np.mean(qsum**2)),
            "branch_volume_amplitude_m3": abs(components([branch])[0]),
        }
    return {
        "receipts": archive,
        "water": {k: v["water_sha256"] for k, v in CASES.items()},
        "cases": results,
    }


def describe(results):
    for site in SITES:
        series = [r["sites"][site] for r in results.values()]
        for metric in ("stage", "q"):
            data = [s[metric] for s in series]
            print(
                site,
                metric,
                sum(s["paired"] for s in data),
                "delay",
                *[
                    round(s["delay_minutes"], 1)
                    if s.get("delay_minutes") is not None
                    else "-"
                    for s in data
                ],
            )
            if all("correlation" in s for s in data):
                print(
                    "medians",
                    *[
                        round(np.median([s[k] for s in data]), 4)
                        for k in (
                            "correlation",
                            "model_amplitude",
                            "measured_amplitude",
                            "delay_minutes",
                        )
                        if all(s[k] is not None for s in data)
                    ],
                )
    for case, r in results.items():
        s = r["sites"]["TRN"]
        print(
            case,
            *[round(v, 2) for v in s["storage"].values()],
            round(r["channels"]["172"]["volume_amplitude_m3"]),
            round(r["branch_volume_amplitude_m3"]),
            round(r["junction26_net_rmse_m3s"], 3),
            s["discharge_velocity"].get("delay_minutes"),
        )


if __name__ == "__main__":
    report = analyze(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    describe(report["cases"])
