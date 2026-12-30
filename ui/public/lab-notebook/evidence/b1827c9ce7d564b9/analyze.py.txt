"""Station-level timing and proxy concentration checks. Reads only frozen inputs."""

import hashlib
import json
import sqlite3
import sys
import tomllib
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATES = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
ARCHIVE = "5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da"
PST = timezone(-timedelta(hours=8))


def metrics(delta):
    if not len(delta):
        return {"n": 0}
    return {
        "n": len(delta),
        "mae": float(abs(delta).mean()),
        "rmse": float(np.sqrt((delta**2).mean())),
    }


def repeat_indices(count):
    """Map leads 1..count to clock phases within the preceding 100 quarters."""
    lead = np.arange(1, count + 1) * 900
    wrapped = lead - ((lead + 89399) // 89400) * 89400
    return 99 + np.rint(wrapped / 900).astype(int)


def optical(series):
    initial, target = series[:100], series[100:]
    live = np.flatnonzero(np.isfinite(initial))
    repeated = initial[repeat_indices(len(target))]
    paired = np.isfinite(repeated + target)
    ok = len(live) >= 90 and live[-1] >= 95 and paired.mean() >= 0.75
    out = {
        "initial": len(live),
        "observed": int(np.isfinite(target).sum()),
        "full": len(target),
        "age_minutes": int(15 * (99 - live[-1])) if len(live) else None,
        "common": int(paired.sum()),
        "eligible": bool(ok),
    }
    if not ok:
        return out
    for name, section in (
        ("all", slice(None)),
        ("early", slice(None, 672)),
        ("late", slice(672, None)),
    ):
        mask = paired[section]
        truth = target[section][mask]
        m = {
            "clock": metrics(repeated[section][mask] - truth),
            "last": metrics(initial[live[-1]] - truth),
            "mean": metrics(initial[live].mean() - truth),
        }
        m["win"] = all(
            m["clock"][metric] < m[hold][metric]
            for metric in ("mae", "rmse")
            for hold in ("last", "mean")
        )
        out[name] = m
    return out


def turns(q):
    """First tick with a new flow direction. No interpolation across gaps."""
    s = np.sign(q)
    return (
        np.flatnonzero(
            (s[:-3] == s[1:-2]) & (s[1:-2] * s[2:-1] < 0) & (s[2:-1] == s[3:])
        )
        + 2
    )


def reversal(model, measured):
    recorded = np.isfinite(measured)
    visible = np.full(len(model), False)
    if len(model) >= 16:
        visible[8:-7] = np.convolve(recorded.astype(int), np.ones(16), "valid") == 16
    obs, sim = turns(measured), turns(model)
    scorable = [i for i in obs if visible[i]]
    pairs = sorted((abs(i - j), i, j) for i in scorable for j in sim if abs(i - j) <= 6)
    a, b, lag = set(), set(), []
    for _, i, j in pairs:
        if i not in a and j not in b:
            a.add(i)
            b.add(j)
            lag.append(int((j - i) * 15))
    return {
        "observed_quarters": int(recorded.sum()),
        "observed": len(obs),
        "modeled": len(sim),
        "eligible": len(scorable),
        "matched": len(lag),
        "absolute_lag_minutes": float(np.median(np.abs(lag))) if lag else None,
        "signed_lag_minutes": float(np.median(lag)) if lag else None,
    }


def blocks(sed, proxy, flow):
    index = turns(flow)
    near = np.zeros(len(flow), bool)
    for event in index:
        near[max(0, event - 6) : event + 7] = True
    stats = []
    for start in range(0, len(flow) - 99, 100):
        end = start + 100
        okay = np.isfinite(sed[start:end] + proxy[start:end])
        if okay.sum() < 90:
            continue
        m, p = sed[start:end][okay], proxy[start:end][okay]
        d, n = m - p, near[start:end][okay]
        mean = len(d) * d.mean() ** 2
        residue = ((d - d.mean()) ** 2).sum()
        assert np.isclose((d * d).sum(), mean + residue)
        stats.append(
            {
                "start": start,
                "n": len(d),
                "mean": mean,
                "fast": residue,
                "flat": ((m.mean() - p) ** 2).sum(),
                "near": int(n.sum()),
                "near_sse": (d[n] ** 2).sum(),
                "other_sse": (d[~n] ** 2).sum(),
            }
        )
    result = {
        "supported": len(stats),
        "available": len(flow) // 100,
        "paired": int(np.isfinite(sed + proxy).sum()),
    }
    for name, group in (
        ("all", stats),
        ("early", [x for x in stats if x["start"] + 50 <= 672]),
        ("late", [x for x in stats if x["start"] + 50 > 672]),
    ):
        if group:
            v = Counter()
            for x in group:
                v.update(x)
            n, near_count = v["n"], v["near"]
            sse = v["mean"] + v["fast"]
            result[name] = {
                "n": n,
                "blocks": len(group),
                "rmse": np.sqrt(sse / n),
                "average_fraction": v["mean"] / sse if sse else None,
                "gain_over_flat": 1 - sse / v["flat"] if v["flat"] else None,
                "flat_rmse": np.sqrt(v["flat"] / n),
                "near": near_count,
                "near_rmse": np.sqrt(v["near_sse"] / near_count)
                if near_count
                else None,
                "other_rmse": np.sqrt(v["other_sse"] / (n - near_count))
                if n > near_count
                else None,
            }
    return result


def phase(model, measured):
    """Descriptive only. The shortest signed delay of a single fixed component."""
    paired = np.isfinite(model + measured)
    if paired.mean() < 0.75:
        return None
    a, b = model[paired], measured[paired]
    if not a.std() or not b.std() or abs(np.corrcoef(a, b)[0, 1]) < 0.3:
        return None
    period = 745.0
    basis = np.exp(-2j * np.pi * np.flatnonzero(paired) * 15 / period)
    sim = 2 * np.dot(a - a.mean(), basis) / len(a)
    gauge = 2 * np.dot(b - b.mean(), basis) / len(b)
    if not abs(gauge * sim):
        return None
    lag = -np.angle(sim * np.conjugate(gauge)) * period / (2 * np.pi)
    return {
        "delay_minutes": lag,
        "model_amplitude": abs(sim),
        "observed_amplitude": abs(gauge),
    }


def investigate(model, measured):
    """Exploratory side check. Keep the registered matches and scores unchanged."""
    shared = np.isfinite(model + measured)
    if not shared.any():
        return None
    observed, simulated = turns(measured), turns(model)
    full = np.full(len(model), False)
    full[14:-13] = np.convolve(shared.astype(int), np.ones(28), "valid") == 28
    distances = [
        int(np.min(np.abs(simulated - i), initial=len(model)))
        for i in observed
        if full[i]
    ]
    a, b = model[shared], measured[shared]
    return {
        "shared": len(a),
        "component": phase(model, measured),
        "observed_on_window": len(distances),
        "simulated_on_window": int(full[simulated].sum()),
        "near": sum(x <= 6 for x in distances),
        "delayed_or_early": sum(6 < x <= 12 for x in distances),
        "absent": sum(x > 12 for x in distances),
        "model_quantiles": np.percentile(a, [10, 50, 90]).tolist(),
        "gauge_quantiles": np.percentile(b, [10, 50, 90]).tolist(),
        "concurrent_correlation": (
            float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else None
        ),
    }


def archived(db, station, parameter, grid):
    return db.execute(
        """
        SELECT o.t, o.value, o.qualifier, s.unit FROM obs o JOIN series s ON o.series_id=s.id
        WHERE s.source='cdec' AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ?
        ORDER BY o.t
    """,
        (station, parameter, int(grid[0]), int(grid[-1])),
    )


def unpack(rows, site, code):
    for r in rows:
        if r["stationId"] == site and r["durCode"] == "E" and r["SENSOR_NUM"] == code:
            dt = datetime.strptime(r["date"], "%Y-%m-%d %H:%M").replace(tzinfo=PST)
            u, v = r["units"].strip(), r["value"]
            if v in (-9997, -9998, -9999):
                v = None
            if u == "CFS":
                u, v = "m3/s", None if v is None else v * 0.028316846592
            yield int(dt.timestamp()), v, r["dataFlag"], u


def screen(rows, ticks, unit):
    a = np.full(len(ticks), np.nan)
    counts = Counter()
    for t, v, flag, u in rows:
        if t < ticks[0] or t > ticks[-1]:
            continue
        if u != unit:
            counts["unit"] += 1
        elif t % 900:
            counts["off_clock"] += 1
        elif (flag or "").strip():
            counts["flag"] += 1
        elif v is None or not np.isfinite(v) or (unit != "m3/s" and not 0 <= v <= 4000):
            counts["invalid"] += 1
        else:
            i = (t - ticks[0]) // 900
            if np.isfinite(a[i]):
                raise ValueError("Duplicated quarter")
            a[i] = v
            counts["kept"] += 1
    counts["missing_or_rejected"] = len(ticks) - counts["kept"]
    return a, counts


def overlap(left, right):
    mask = np.isfinite(left + right)
    return {
        "common": int(mask.sum()),
        "different": int(
            (~np.isclose(left[mask], right[mask], rtol=1e-5, atol=1e-5)).sum()
        ),
    }


def run(archive, folder):
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != ARCHIVE:
            raise ValueError("Changed archive")
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    cfg = tomllib.loads(
        (HERE.parents[2] / "regions/sf-bay-delta/dsm2.toml").read_text()
    )
    sites = cfg["sediment_checks"]
    receipts, inputs, report = {}, {}, {}
    for date in DATES:
        inputs[date] = json.loads((folder / (date + ".json")).read_bytes())
        blob = np.load(folder / (date + ".npz"))
        issue = int(blob["issue"])
        times = blob["times"]
        i = int(np.searchsorted(times, issue))
        ticks = times[i - 99 :]
        assert (
            ticks[99] == issue and np.all(np.diff(ticks) == 900) and len(ticks) <= 1444
        )
        assert [s["site"] for s in sites] == blob["sites"].tolist()
        rows = []
        for group in ("RVB", "HOL"):
            key = date + "-" + group + ".json"
            path = folder / "web" / key
            receipt = json.loads(path.with_suffix(".json.meta").read_bytes())
            payload = path.read_bytes()
            if (
                receipt["status"] != 200
                or receipt["sha256"] != hashlib.sha256(payload).hexdigest()
            ):
                raise ValueError("Missing public vintage")
            receipts[key] = receipt
            rows.extend(json.loads(payload))
        report[date] = {}
        for k, spec in enumerate(sites):
            station, parameter, rel = spec["site"], spec["parameter"], spec["relation"]
            unit = parameter.split("_")[-1].upper()
            o, q = {}, {}
            station_report = {"unit": unit}
            flow = blob["flows"][i + 1 :, k]
            for vendor in ("frozen", "historical"):
                if vendor == "frozen":
                    optics = archived(db, station, parameter, ticks)
                    discharges = archived(db, station, "discharge", ticks)
                else:
                    optics = unpack(rows, station, 27 if unit == "NTU" else 221)
                    discharges = unpack(rows, station, 20)
                turb, a = screen(optics, ticks, unit)
                discharge, b = screen(discharges, ticks, "m3/s")
                o[vendor], q[vendor] = turb, discharge
                case = {
                    "optical": optical(turb),
                    "turbidity_coverage": a,
                    "discharge_coverage": b,
                    "flow": reversal(flow, discharge[100:]),
                    "diagnostic": investigate(flow, discharge[100:]),
                }
                if "ssc" in blob:
                    proxy = 10 ** rel["b"] * turb[100:] ** rel["a"]
                    case["sediment"] = blocks(
                        blob["ssc"][i + 1 :, k].astype(float), proxy, flow
                    )
                station_report[vendor] = case
            station_report["optical_overlap"] = overlap(*o.values())
            station_report["discharge_overlap"] = overlap(*q.values())
            report[date][station] = station_report
    db.close()
    return {
        "archive_sha256": ARCHIVE,
        "receipts": receipts,
        "inputs": inputs,
        "results": report,
    }


if __name__ == "__main__":
    output = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
