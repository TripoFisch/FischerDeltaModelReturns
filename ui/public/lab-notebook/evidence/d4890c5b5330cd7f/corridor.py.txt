"""Explicit C100C sections. Route the Golden Gate prediction with the native solver."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import fdmr_py
import numpy as np

from collect_strait import LEVELS
from forecast_strait import HOUR, source, training
from orbit import fit_variant, harmonic, select
from river import SITES
from shore import metadata
from support_strait import dump, read, timestamp

# Numerical inputs of run_c100c_port_chicago_suisun_stage. No archived
# campaign scores, external drivers, invocation or network side effects.
BANK = [
    (0, 1, 12000, -24, 3800, 5200, 5800, 0.019),
    (1, 2, 18000, -13.5, 2900, 8400, 9600, 0.020),
    (2, 3, 8000, -14, 1650, 2800, 3200, 0.021),
    (3, 4, 9000, -19.5, 1120, 1220, 1300, 0.024),
    (4, 5, 9500, -12.8, 1550, 4950, 5600, 0.021),
    (5, 6, 9500, -11, 1280, 3650, 4100, 0.021),
    (6, 7, 22000, -8.8, 780, 2400, 2900, 0.021),
    (6, 8, 24000, -9.6, 860, 2800, 3400, 0.021),
]
NARROW = [
    (0, 1, 12000, -24, 3400, 3600, 3800, 0.020),
    (1, 2, 18000, -13.5, 2600, 2800, 3000, 0.021),
    (2, 3, 8000, -14, 1500, 1600, 1700, 0.021),
    (3, 4, 9000, -19.5, 1120, 1180, 1250, 0.023),
    (4, 5, 9500, -12.8, 1450, 1520, 1600, 0.022),
    (5, 6, 9500, -11, 1200, 1280, 1350, 0.022),
    (6, 7, 22000, -8.8, 760, 1800, 2200, 0.022),
    (6, 8, 24000, -9.6, 820, 2100, 2600, 0.022),
]
MODES = ("control", "narrow", "dense", "parallel", "closed", "extended")


def channel_grid(mode):
    rows = []
    extra = []
    nodes = 9
    divided = (
        ()
        if mode in ("control", "narrow", "dense")
        else ((1, 4, 5) if mode == "extended" else (4, 5))
    )
    geometry = NARROW if mode == "narrow" else BANK
    sections = 9 if mode == "dense" else 5
    for k, (a, b, length, bed, base, high, top, n) in enumerate(geometry):
        z = [bed, -1.6, -0.4, 1.2, 5.0]
        w = np.array([0.0, base, (base + high) / 2, high, top])
        p = w + [0, 8, 14, 20, 28]
        surplus = np.maximum(w - base, 0) if k in divided else np.zeros_like(w)
        main = (z, (w - surplus).tolist(), (p - surplus).tolist())
        rows.append((a, b, float(length), n, [main] * sections))
        if k in divided:
            shoal = (z[1:], surplus[1:].tolist(), surplus[1:].tolist())
            # This preserves integrated volume and total wetted perimeter
            # at a common stage, independently of the later dynamics.
            for ground in np.linspace(bed, 5, 121):

                def cross(sec, ix, ground=ground):
                    return np.interp(ground, sec[0], sec[ix], left=0)

                for ix in (1, 2):
                    assert (
                        abs(cross(main, ix) + cross(shoal, ix) - cross((z, w, p), ix))
                        < 1e-8
                    )
            if mode == "closed":
                for endpoint in (a, b):
                    extra.append((endpoint, nodes, float(length) / 2, n, [shoal] * 3))
                    nodes += 1
            else:
                extra.append((a, b, float(length), n, [shoal] * sections))
    return nodes, rows + extra


def datum(s):
    d = read(s + "-datum")
    values = {obj["name"]: obj["value"] for obj in d["datums"]}
    return values["MLLW"] - values["NAVD88"], values["MSL"] - values["NAVD88"]


def gate(t):
    # San Francisco's tide phase and local datum stay fixed to 2022.
    fit = np.load("fit-inputs.npz")
    sample = fit["t"]
    law = select(sample)
    keep = law["subsets"]["long"]
    lat = metadata()["9414290"]["lat"]
    j = LEVELS.index("9414290")
    y = fit["obs"][:, j]
    (mu, c), _ = fit_variant(harmonic(sample, law, lat)[:, keep], np.isfinite(y), y)
    fixed = source(t) @ training()[:, j]
    updated = mu + np.real(harmonic(t, law, lat)[:, keep] @ c)
    return fixed, updated


def intake(day):
    sample = "develop" if day.startswith("2023") else "transfer"
    # Reuse the same point-only astronomical basis at the coastal donor.
    a = np.load(sample + "-inputs.npz")
    t0 = timestamp(day) + 9 * HOUR
    k = np.searchsorted(a["t"], t0)
    t = a["t"][k - 72 : k]
    obs = a["obs"][k - 72 : k, 0]
    assert t[-1] == t0 - HOUR
    if np.isfinite(obs).sum() < 58:
        raise ValueError("Point Reyes history unavailable")
    fit = np.load("fit-inputs.npz")
    law = select(fit["t"])
    keep = law["subsets"]["long"]
    lat = metadata()["9415020"]["lat"]
    y = fit["obs"][:, 0]
    (mu, c), _ = fit_variant(harmonic(fit["t"], law, lat)[:, keep], np.isfinite(y), y)
    fit15 = source(t) @ training()[:, 0]
    fit56 = mu + np.real(harmonic(t, law, lat)[:, keep] @ c)
    return np.nanmean(obs - fit15), np.nanmean(obs - fit56)


def forcing(day, hours=336, spin=96):
    # Compute the 450 s grid only once and subsample to 900 s.
    times = timestamp(day) + 9 * HOUR + np.arange(-spin * 8, hours * 8 + 1) * 450
    corrections = intake(day)
    a, b = datum("9414290")
    wave = gate(times)
    return np.array([line + offset + a - b for line, offset in zip(wave, corrections)])


def propagate(
    z, qs, qj, mode, step, custom=None, spin=96, fac=None, monitor=None, prior=0
):
    nodes, channels = channel_grid(mode) if custom is None else custom
    bottoms = [s[4][0][0][0] for s in channels]
    varied = {
        k: [s[0][0] for s in r[4]]
        for k, r in enumerate(channels[:8])
        if any(s[0][0] != bottoms[k] for s in r[4])
    }
    samples = int(HOUR // step)
    initial = (
        [float(z[0])] * nodes,
        [([float(z[0])] * len(c[4]), [0.0] * len(c[4])) for c in channels],
        [],
    )
    stages = z[1::1]
    steps = len(stages)
    # Stage row 0 is the *end* of the first step.
    if fac is None:
        fac = np.ones(steps)
    assert len(fac) == steps
    sv = fdmr_py.SaintVenant(
        nodes,
        channels,
        [],
        [],
        [],
        initial,
        float(step),
        steps,
        0.6,
        1e-7,
        [(0, stages.tolist())],
        [(7, (qs * fac).tolist()), (8, (qj * fac).tolist())],
        [],
        [],
        [],
    )
    sv.set_solver_options(threads=1)
    points = []
    ends = []
    divisions = []
    min_depth = np.inf
    main_min = np.inf
    for k in range(steps):
        divisions.append(sv.step([], []))
        points.append(sv.node_levels())
        ends.append(sv.end_flows())
        for number, bottom in enumerate(bottoms[:8]):
            trace = sv.channel(number)
            depth = (
                min(a - b for a, b in zip(trace[0], varied[number]))
                if number in varied
                else min(trace[0]) - bottom
            )
            main_min = min(main_min, depth)
            if (
                number == 3
                and monitor is not None
                and k + 1 >= (spin - prior) * samples
            ):
                monitor.append(
                    [points[-1][4], points[-1][5], trace[1][-1] / trace[2][-1]]
                )
        if len(channels) > 8:
            for n in range(8, len(channels)):
                zc = sv.channel(n)[0]
                min_depth = min(min_depth, min(zc) - bottoms[n])
    zc = np.asarray(points)
    q = np.asarray(ends)
    assert np.all(np.isfinite(zc)) and np.all(np.isfinite(q))
    stamp = float(np.max(abs(zc[:, 0] - stages)))
    balance = np.zeros_like(zc)
    for m, (a, b, *_) in enumerate(channels):
        balance[:, a] -= q[:, 2 * m]
        balance[:, b] += q[:, 2 * m + 1]
    balance[:, 7] += qs * fac
    balance[:, 8] += qj * fac
    error = float(np.max(abs(balance[:, 1:])))
    if not (error < 0.01 and stamp < 1e-6 and min_depth > 0 and main_min > 0):
        raise ValueError(f"failed support {error:.5g}, {stamp:.5g}, {min_depth:.5g}")
    info = {
        "core_minimum_m": float(main_min),
        "subdivisions": sum(v > 1 for v in divisions),
        "max_parts": max(divisions),
        "stage_clock_error_m": stamp,
        "max_imbalance_m3_s": error,
        "side_minimum_m": float(min_depth) if np.isfinite(min_depth) else None,
    }
    port = (
        zc[samples - 1 :: samples, 5][spin:] + datum("9414290")[1] - datum("9415144")[0]
    )
    return port, info


def routing(day, testing=False, source_file="river"):
    rows = json.loads(Path(source_file + ".json").read_text())[day]
    if any(not rows[q]["eligible"] for q in SITES):
        return {"missing": "River not supported"}, {}
    qs, qj = [rows[q]["mean_m3_s"] for q in SITES]
    hours = 48 if day.startswith("202412") else 336
    try:
        w = forcing(day, hours)
    except ValueError as e:
        return {"missing": str(e)}, {}
    result, record = {}, {}
    result["inflow_m3_s"] = [qs, qj]
    for step in (900, 450):
        for index, n in enumerate((15, 56)):
            for mode in MODES[:3] if n == 15 else MODES:
                key = f"{mode}_{n}_{step}"
                try:
                    port, info = propagate(w[index, :: step // 450], qs, qj, mode, step)
                    assert len(port) == hours
                    result[key] = info
                    record[key] = port
                    if testing:
                        print(day, key, len(port), port[:2], info, flush=True)
                except (ValueError, RuntimeError) as e:
                    if testing:
                        raise
                    result[key] = {"failed": str(e)}
    return result, record


def m2(y, h):
    # One coarse semidiurnal diagnostic per issue, weighted equally in rollup.
    ph = h * 2 * np.pi / 12.420601
    a = np.column_stack((np.ones(len(h)), np.cos(ph), np.sin(ph)))
    _, c, s = np.linalg.lstsq(a, y, rcond=None)[0]
    return c + 1j * s


def measure(rows, start, end, names, december):
    minimum = 40 if december else int(np.ceil(0.9 * (end - start + 1)))
    unseen = {}
    all_scores = {}
    for day, row in rows.items():
        hours = np.arange(start, end + 1)
        sample = np.stack([row[k][hours - 1] for k in ["obs", *names]])
        valid = np.isfinite(sample).all(0)
        if valid.sum() < minimum:
            unseen[day] = int(valid.sum())
            continue
        obs = sample[0, valid]
        clock = hours[valid]
        base = m2(obs, clock)
        all_scores[day] = {}
        for k, p in zip(names, sample[1:]):
            diff = p[valid] - obs
            a = m2(p[valid], clock) / base
            report = {
                "n": len(obs),
                "shape": float(np.std(diff)),
                "amplitude": float(abs(a)),
                "lag_min": float(np.angle(a) * 12.420601 * 60 / (2 * np.pi)),
            }
            if k != "sfbofs":
                report.update(
                    rmse=float(np.sqrt(np.mean(diff**2))),
                    mae=float(np.mean(abs(diff))),
                    bias=float(np.mean(diff)),
                )
            all_scores[day][k] = report
    if not all_scores:
        return {"missing": unseen}
    overall = {}
    for k in names:
        group = [row[k] for row in all_scores.values()]
        weights = np.array([r["n"] for r in group])
        out = {"pairs": int(weights.sum()), "origins": len(weights)}
        for q in ("shape", "rmse", "bias", "mae", "amplitude", "lag_min"):
            if q not in group[0]:
                continue
            x = np.array([r[q] for r in group])
            if q in ("rmse", "shape"):
                out[q] = np.sqrt(np.average(x**2, weights=weights))
            elif q in ("lag_min", "amplitude"):
                out[q] = x.mean()
            else:
                out[q] = np.average(x, weights=weights)
        overall[k] = out
    return {"models": overall, "days": all_scores, "missing": unseen}


def gates(panels, names):
    metrics = {}
    for k in names:
        if k.startswith(("published", "local", "sfbofs")):
            continue
        mode, n, step = k.split("_")
        if n != "56":
            continue
        alt = mode in ("closed", "parallel", "extended")
        base = f"control_56_{step}" if alt else f"{mode}_15_{step}"
        values = {}
        ok = True
        for band in ("whole", "week2", "day14"):
            panel = panels[band]
            if not panel.get("models"):
                ok = False
                values[band] = {"missing": True}
                continue
            s = panel["models"]
            gains = {}
            for m in ("rmse", "shape"):
                gain = 100 * (1 - s[k][m] / s[base][m])
                gains[m] = gain
                ok &= gain >= (1.0 if band == "whole" else -5.0)
                if band == "whole":
                    days = panel["days"]
                    gain_list = []
                    for omit in days:
                        rows = [row for day, row in days.items() if day != omit]
                        if not rows:
                            ok = False
                            continue
                        ratio = sum(v[k]["n"] * v[k][m] ** 2 for v in rows) / sum(
                            v[base]["n"] * v[base][m] ** 2 for v in rows
                        )
                        gain_list.append(100 * (1 - np.sqrt(ratio)))
                    gains["worst_remove_one_" + m] = (
                        min(gain_list) if gain_list else None
                    )
                    ok &= len(gain_list) > 0 and min(gain_list) > 0
                    gains["beats_local_" + m] = (
                        bool(s[k][m] < s["local56"][m]) if "local56" in s else None
                    )
            values[band] = gains
        metrics[k] = {"control": base, "pass_vs_route": bool(ok), "bands": values}
    return metrics


def score_group(label, results, prefix, standard=True):
    december = label == "archive"
    sample = "develop" if label == "2023" else "transfer"
    raw = np.load(sample + "-inputs.npz")
    hours = 48 if december else 336
    t = raw["t"]
    from orbit import fields

    tide = fields(sample)[0]["long"][:, -1]
    archive = np.load("forecasts.npz")
    rows = {}
    available = {}
    for day, r in results.items():
        if not r:
            continue
        issue = timestamp(day) + 9 * HOUR
        j = np.searchsorted(t, issue)
        target = j + np.arange(1, hours + 1)
        assert np.all(t[target] == issue + np.arange(1, hours + 1) * HOUR)
        y = raw["obs"][:, -1]
        recent = y[j - 72 : j] - tide[j - 72 : j]
        local = (
            tide[target] + np.nanmean(recent)
            if np.isfinite(recent).sum() >= 58
            else np.full(hours, np.nan)
        )
        row = {
            **r,
            "local56": local,
            "published": raw["external"][target, -1],
            "obs": y[target],
        }
        if december:
            i = np.flatnonzero(archive["issues"] == issue).item()
            row["sfbofs"] = archive["stage"][i, 1:, -1]
            assert len(row["sfbofs"]) == hours
        available[day] = {
            "records": int(np.isfinite(row["obs"]).sum()),
            "history": int(np.isfinite(recent).sum()),
            "routed": list(r),
        }
        rows[day] = row
    if not rows:
        return {"missing": True}
    names = sorted(
        set.intersection(*[set(row.keys()) for row in rows.values()]) - {"obs"}
    )
    # A failed run is never silently replaced with a different geometry.
    all_names = sorted(set.union(*[set(row.keys()) for row in rows.values()]) - {"obs"})
    from score_strait import BANDS

    intervals = {"short": (1, 48)} if december else BANDS
    summary = {k: measure(rows, *v, names, december) for k, v in intervals.items()}
    if not december and standard:
        summary["gates"] = gates(summary, names)
    summary["support"] = available
    summary["discarded"] = sorted(set(all_names) - set(names))
    # Route-only estimates keep native observations where the comparison itself is absent.
    summary["without_comparators"] = measure(
        rows,
        1,
        hours,
        [k for k in names if k not in ("published", "local56", "sfbofs")],
        december,
    )
    traces = {
        k: np.stack([row.get(k, np.full(hours, np.nan)) for row in rows.values()])
        for k in ["obs", *all_names]
    }
    np.savez_compressed(f"{prefix}-{label}.npz", issues=np.array(list(rows)), **traces)
    return summary


def run(source_file="river"):
    assert source_file in ("river", "dwr-fixed", "dwr-daylight")
    prefix = "corridor" if source_file == "river" else source_file
    issues = list(json.loads(Path(source_file + ".json").read_text()))
    meta = {}
    records = {}
    for day in issues:
        meta[day], records[day] = routing(day, source_file=source_file)
        print(day, len(records[day]), meta[day].get("missing", ""), flush=True)
    dump(prefix + "-audit", meta)
    for label in ("2023", "2024", "archive"):
        rows = {
            k: r
            for k, r in records.items()
            if ("archive" if k.startswith("202412") else k[:4]) == label
        }
        dump(prefix + "-" + label, score_group(label, rows, prefix))


if __name__ == "__main__":
    if "probe" in sys.argv:
        routing("20230402", testing=True)
    else:
        run(sys.argv[1] if len(sys.argv) > 1 else "river")
