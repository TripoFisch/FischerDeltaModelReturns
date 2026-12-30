"""Shape of optical excursions and support from discharge at the same instrument site."""

import json
import sys
import tomllib
from pathlib import Path

import analyze
import anchor
import numpy as np
import replay

CHECKS = tomllib.loads((replay.ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
    "sediment_checks"
]
SPECS = {d["site"]: d for d in CHECKS}
KIND = ("other", "single", "short", "uncertain", "sustained")
OFFSETS = (-4, -1, 0, 1, 4)


def observations(root):
    ref = json.loads(replay.REFERENCE.read_bytes())
    for d in analyze.DATES:
        case = ref["inputs"][d]
        ticks = np.arange(case["issue"] - 99 * 900, case["last"] + 1, 900)
        rows = anchor.mud.archive(root, d, ref)
        for site, spec in SPECS.items():
            relation = spec["relation"]
            unit = spec["parameter"].split("_")[-1].upper()
            sensor = 27 if unit == "NTU" else 221
            raw, qc = analyze.screen(analyze.unpack(rows, site, sensor), ticks, unit)
            proxy = 10 ** relation["b"] * raw ** relation["a"]
            expected = ref["results"][d][site]["historical"]["optical"]["observed"]
            assert np.isfinite(raw[100:]).sum() == expected
            if sensor == 221:
                flow, qcf = analyze.screen(
                    analyze.unpack(rows, site, 20), ticks, "m3/s"
                )
            else:
                flow = None
                qcf = None
            yield (
                d,
                site,
                (ticks, raw, proxy, flow, {"optical": qc, "flow": qcf, "unit": unit}),
            )


def event(x, factor):
    """Classify consecutive quarters. Gaps are neither lows nor a bridge."""
    valid = np.isfinite(x)
    if not valid.any():
        return np.full(len(x), -1), {"observed": 0}
    med = np.median(x[valid])
    threshold = max(2 * med, med + factor * 1.4826 * np.median(abs(x[valid] - med)))
    high = x > threshold
    shift = np.diff(high.astype(int), prepend=0, append=0)
    ranges = list(
        zip(np.flatnonzero(shift > 0), np.flatnonzero(shift < 0), strict=True)
    )
    labels = np.where(valid, 0, -1)
    stats = {
        "observed": int(valid.sum()),
        "median": med,
        "max": np.nanmax(x),
        "threshold": threshold,
        "high": int(high.sum()),
        "events": len(ranges),
        "longest_quarters": max([0] + [int(b - a) for a, b in ranges]),
    }
    for a, b in ranges:
        if b - a >= 4:
            labels[a:b] = 4
        elif a == 0 or b == len(x) or not (valid[a - 1] and valid[b]):
            labels[a:b] = 3
        else:
            labels[a:b] = 1 if b - a == 1 else 2
    stats["counts"] = {name: int(np.sum(labels == i)) for i, name in enumerate(KIND)}
    assert sum(stats["counts"].values()) == valid.sum()
    return labels, stats


def occurrence(valid, high):
    return {
        "n": int(valid.sum()),
        "hits": int((high & valid).sum()),
        "fraction": float(high[valid].mean()) if valid.any() else None,
    }


def relation(flow, proxy, labels):
    if flow is None:
        return None
    valid = np.isfinite(flow + proxy)
    high = labels > 0
    # Every shift has the same clock and observations. No wrapping around edges.
    ix = np.arange(4, len(flow) - 4)
    ix = ix[
        np.isfinite(proxy[ix])
        & np.logical_and.reduce([np.isfinite(flow[ix + j]) for j in OFFSETS])
    ]
    offsets = {}
    if len(ix):
        limit = np.median(abs(flow[ix]))
        for j in OFFSETS:
            q = flow[ix + j]
            above = abs(q) > limit
            offsets[str(15 * j)] = {
                "fast": occurrence(above, high[ix]),
                "slow": occurrence(~above, high[ix]),
                "positive": occurrence(q > 0, high[ix]),
                "negative": occurrence(q < 0, high[ix]),
            }
    full = np.zeros(len(flow), bool)
    full[8:-8] = np.convolve(np.isfinite(flow).astype(int), np.ones(17), "valid") == 17
    full &= np.isfinite(proxy)
    near = np.zeros_like(full)
    for t in analyze.turns(flow):
        near[max(0, t - 6) : t + 7] = True
    flux = {}
    for name, sel in (
        ("both", valid),
        ("positive", valid & (flow > 0)),
        ("negative", valid & (flow < 0)),
    ):
        weights = abs(flow[sel]) * proxy[sel]
        s = weights.sum()
        flux[name] = {
            "n": len(weights),
            "exposure_kg_equivalent": s * 0.9,
            "peak_fraction": weights[high[sel]].sum() / s if s else None,
        }
    return {
        "timing_support": len(ix),
        "timing_hits": int(high[ix].sum()),
        "offsets_minutes": offsets,
        "flux": flux,
        "near": occurrence(near & full, high),
        "far": occurrence(~near & full, high),
    }


def errors(y, pred, labels):
    okay = np.isfinite(y)
    assert np.array_equal(okay, labels >= 0)
    if not okay.any():
        return {"n": 0}
    squares = (y - pred) ** 2
    total = squares[okay].sum()
    parts = {kind: squares[labels == i].sum() for i, kind in enumerate(KIND)}
    assert np.isclose(sum(parts.values()), total)
    return {
        "n": int(okay.sum()),
        "sse": total,
        "parts": parts,
        "rmse": np.sqrt(total / okay.sum()),
    }


def coverage(x):
    live = np.flatnonzero(np.isfinite(x))
    out = {"slots": len(x), "n": len(live)}
    if len(live):
        out.update(
            first_index=int(live[0]),
            last_index=int(live[-1]),
            last_age_min=int((len(x) - 1 - live[-1]) * 15),
        )
    return out


def aggregate(periods, site, k):
    items = {d: cases[site]["future"]["tests"][str(k)] for d, cases in periods.items()}
    out = {}
    for name in ("model", "hold"):
        results = [r[name] for r in items.values() if name in r and r[name]["n"]]
        total = sum(z["sse"] for z in results)
        if total:
            out[name] = {
                "periods": len(results),
                "n": sum(z["n"] for z in results),
                "sse_fraction": {
                    key: sum(z["parts"][key] for z in results) / total for key in KIND
                },
            }
    eligible = {}
    for d, row in items.items():
        v = row["relative"]
        if v and v["timing_hits"] >= 10:
            rates = v["offsets_minutes"].values()
            eligible[d] = all(
                r["fast"]["hits"] > 0
                and r["slow"]["n"] > 0
                and r["fast"]["fraction"] >= 2 * r["slow"]["fraction"]
                for r in rates
            )
    out["fast"] = eligible
    out["recurring"] = len(eligible) >= 3 and sum(eligible.values()) * 2 > len(eligible)
    return out


def run(archive, model):
    sim = {(d, s): (z, y) for d, s, _, z, _, y in anchor.evidence(model, archive)}
    periods = {}
    for d, s, (_, raw, proxy, flow, info) in observations(archive):
        orig = periods.setdefault(d, {})
        data = orig[s] = {"screen": info}
        for label, window in (
            ("prior", slice(100)),
            ("delay2", slice(92)),
            ("delay6", slice(76)),
            ("future", slice(100, None)),
        ):
            x, y = raw[window], proxy[window]
            q = flow[window] if flow is not None else None
            tests = {}
            data[label] = {
                "availability": coverage(x),
                "discharge": coverage(q) if q is not None else None,
                "tests": tests,
            }
            for k in (3, 6, 9):
                labels, dets = event(x, k)
                row = tests[str(k)] = {
                    "optics": dets,
                    "relative": relation(q, y, labels),
                }
                if label == "future" and (d, s) in sim:
                    truth, pred = sim[d, s]
                    np.testing.assert_array_equal(truth, proxy)
                    row["model"] = errors(y, pred, labels)
                    earlier = proxy[:100][np.isfinite(proxy[:100])]
                    if len(earlier):
                        row["hold"] = errors(y, earlier[-1], labels)
    overall = {
        site: {str(k): aggregate(periods, site, k) for k in (3, 6, 9)} for site in SPECS
    }
    return {"summary": overall, "periods": periods}


if __name__ == "__main__":
    results = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(results, allow_nan=False, indent=2) + "\n")
    for s, summary in results["summary"].items():
        print(s, summary["6"])
    for d, cases in results["periods"].items():
        print(d, cases["OH4"]["future"]["tests"]["6"]["optics"])
