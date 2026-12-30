"""Old River inventory and earlier optical-bottle support. All loads are conditional."""

import json
import pickle
import sys
from pathlib import Path

import anchor
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import KIND, SPECS, event, observations


def neighbours(target, optics, bottles):
    """Return support and two stress estimates. Never impute a missing measured sample."""
    valid = np.isfinite(target)
    supported = np.zeros(len(target), dtype=bool)
    outside = np.zeros(len(target), dtype=bool)
    count = np.zeros(len(target), dtype=int)
    med = np.full(len(target), np.nan)
    minimum = med.copy()
    if len(optics):
        outside = valid & ((target > max(optics)) | (target < min(optics)))
        for i in np.flatnonzero(valid & (target > 0)):
            dist = abs(np.log(optics / target[i]))
            count[i] = int(np.sum(dist <= np.log(1.25) + 1e-12))
            nearest = np.argsort(dist, kind="stable")[:5]
            if len(optics) >= 10 and count[i] >= 3 and not outside[i]:
                med[i] = np.median(bottles[nearest])
                minimum[i] = np.min(bottles[nearest])
                supported[i] = True
    return supported, outside, count, med, minimum


def moments(estimate, y, q, mask):
    paired = mask & np.isfinite(q + y + estimate)
    result = {"available": int(mask.sum()), "n": int(paired.sum())}
    if not paired.any():
        return result
    for kind, take in (("positive", q > 0), ("negative", q < 0)):
        ix = paired & take
        a = abs(q[ix]) * 0.9
        result[kind] = {
            "n": int(ix.sum()),
            "inferred_kg": a @ estimate[ix],
            "modeled_kg": a @ y[ix],
            "difference_kg": a @ (estimate[ix] - y[ix]),
        }
    u = result["positive"]["difference_kg"]
    v = result["negative"]["difference_kg"]
    result.update(gross_difference_kg=u + v, signed_difference_kg=u - v)
    return result


def local_water(water, sources, d, times):
    if d not in replay.DATES:
        raise ValueError("Unsupported time")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    folder = water if d == "11-19" else water / d
    path = folder / "network.pickle"
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Changed hydraulic states")
    with path.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    ch = g.channel_ids.index(90)
    clock = oq.clock_of(g, w)
    ix = np.searchsorted(clock, times)
    np.testing.assert_array_equal(clock[ix], times)
    length = g.net.length[ch]
    k = SPECS["OH4"]["distance"] * 0.3048 / length
    assert 0 <= k <= 1 and SPECS["OH4"]["channel"] == 90
    flow = w.flow[ix, ch, 0].astype(float) * (1 - k) + k * w.flow[ix, ch, 1].astype(
        float
    )
    report = json.loads((sources / f"{d}-both.json").read_bytes())
    if report["channel_hash"] != ref["sediment"]["channel_sha256"]:
        raise ValueError("Changed control")
    with np.load(sources / f"{d}-both.npz") as state:
        trace = state["trace"]
        np.testing.assert_array_equal(times, state["times"])
        y = state["ssc"][:, state["sites"].tolist().index("OH4")].astype(float)
    volume = w.volume[ix, ch].astype(float)
    # Independent archive volumes are stored with finite precision.
    relative = abs(volume * y / 1000 - trace[2::3, 4]) / np.maximum(trace[2::3, 4], 1.0)
    if relative.max() > 1e-5 or len(trace) != 3 * len(y) or volume.min() <= 0:
        raise ValueError("Channel volume is inconsistent with suspended mass")
    return y, flow, volume, trace, relative.max()


def peak_inventory(estimate, y, volume, trace, mask):
    high = mask & np.isfinite(estimate)
    if not high.any():
        return {"n": 0}
    residual = np.where(high, np.maximum(estimate - y, 0.0) * volume * 0.001, -1.0)
    ix = np.argmax(residual)
    sl = np.repeat(mask, 3)
    peak = residual[ix]
    bed = trace[3 * ix + 2, 2]
    return {
        "n": int(high.sum()),
        "at_quarter": int(ix) + 1,
        "additional_kg": peak,
        "tenth_kg": 0.1 * peak,
        "bed_kg": bed,
        "suspended_kg": trace[3 * ix + 2, 4],
        "above_bed": bool(peak > bed),
        "tenth_above_bed": bool(0.1 * peak > bed),
        "episode_erosion_kg": trace[sl, 0].sum(),
        "episode_deposition_kg": trace[sl, 1].sum(),
    }


def compare(z, labels, y, flow, modeled, volume, trace):
    rows = {}
    for tag, mask in (("high", labels > 0), ("sustained", labels == 4)):
        rows[tag] = {
            "measured": moments(z, y, flow, mask),
            "matched": moments(z, y, modeled, mask & np.isfinite(flow)),
            "all": moments(z, y, modeled, mask),
        }
    changes = np.diff((labels == 4).astype(int), prepend=0, append=0)
    windows = zip(np.flatnonzero(changes > 0), np.flatnonzero(changes < 0), strict=True)
    i = np.arange(len(y))
    rows["episodes"] = [
        peak_inventory(z, y, volume, trace, (i >= a) & (i < b)) for a, b in windows
    ]
    return rows


def run(web, water, sources, samples):
    field = anchor.field.read_samples()
    data = {}
    checks = {}
    for d, site, (ticks, raw, proxy, q, _) in observations(web):
        if d not in replay.DATES:
            continue
        lab = anchor.sample_support(field, SPECS[site], ticks[99])
        keep = [
            r
            for r in field[anchor.CODES[site]]
            if r["cdec"]
            and not r["lower"]
            and r["unit"] == lab["unit"]
            and r["analyzed"]
            and r["day"] <= r["analyzed"] < lab["cutoff_exclusive"]
        ]
        assert len(keep) == lab["days"]
        prior = anchor.field.column(keep, "cdec")
        sample = anchor.field.column(keep, "ssc")
        support, outside, n, med, low = neighbours(raw[100:], prior, sample)
        labels = event(raw[100:], 6)[0]
        row = data.setdefault(d, {})[site] = {
            "history": lab,
            "range": [min(prior), max(prior)] if len(prior) else None,
        }
        base = proxy[100:]
        estimates = {
            "regional": base,
            "median_bottle": med,
            "min_bottle": low,
            **{"ratio" + k: base * r for k, r in lab["ratios"].items()},
        }
        with np.load(samples / f"{d}-samples.npz") as z:
            np.testing.assert_array_equal(z["times"], ticks[100:])
            upper = z[site].max(axis=1)
        groups = {name: labels == i for i, name in enumerate(KIND)}
        groups["high"] = labels > 0
        for key, mask in groups.items():
            detail = {
                "n": int(mask.sum()),
                "outside": int(outside[mask].sum()),
                "few": int((n[mask] < 3).sum()),
                "supported": int(support[mask].sum()),
            }
            detail["above_all_cells"] = {
                k: int((z[mask] > upper[mask]).sum()) for k, z in estimates.items()
            }
            row[key] = detail
        if site != "OH4":
            continue
        y, sim, v, tr, volume_check = local_water(water, sources, d, ticks[100:])
        row["volume_relative"] = volume_check
        row["conditional"] = {
            k: compare(z, labels, y, q[100:], sim, v, tr) for k, z in estimates.items()
        }
        if row["sustained"]["n"]:
            peak = row["sustained"]
            high = row["high"]
            old = row["conditional"]["regional"]
            checks[d] = {
                "support": high["supported"] >= 0.8 * high["n"],
                "direct": old["high"]["measured"]["n"] >= 0.8 * high["n"],
                "bounds": all(
                    peak["above_all_cells"].get(k, 0) > 0.5 * peak["n"]
                    for k in ("ratio25", "min_bottle")
                ),
                "exceeds_bed": all(a["above_bed"] for a in old["episodes"]),
            }
    return {
        "details": data,
        "checks": checks,
        "supported": len(checks) >= 2 and all(all(v.values()) for v in checks.values()),
    }


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:5]))
    Path(sys.argv[5]).write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    print(result["checks"])
    for d, v in result["details"].items():
        z = v["OH4"]
        a = z["conditional"]["regional"]
        print(d, z["range"], z["history"], z["high"])
        print(
            "peaks",
            [(round(x["additional_kg"]), round(x["bed_kg"])) for x in a["episodes"]],
        )
        print(
            "estimated differences",
            [
                (
                    k,
                    a["high"][k]["n"],
                    a["high"][k].get("gross_difference_kg"),
                    a["high"][k].get("signed_difference_kg"),
                )
                for k in ("measured", "matched", "all")
            ],
        )
