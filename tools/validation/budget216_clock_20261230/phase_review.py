"""Check sampling phase and short excursions without censoring or altering target records."""

from __future__ import annotations

import json
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, START, STEP, forecast, sources
from arrival_cases import prepare
from ledger_cases import receipt
from receipts import save
from source_case import connect, digest, epoch, frame, issues, records, source_keys

ROOT = Path(__file__).resolve().parents[1]
SITE = SITES["vernalis"]
LEVELS = (0.05, 0.10, 0.20)
PHASES = ("15", "30", "45", "00")


def anomalous(values, level, max_width):
    """Flag possible excursions. No interpolation, exclusion or sensor diagnosis."""
    selected = np.zeros(len(values), dtype=bool)
    excursion = np.zeros(len(values))
    for n in range(1, max_width + 1):
        windows = np.lib.stride_tricks.sliding_window_view(values, n + 2)
        a = windows[:, 0]
        b = windows[:, -1]
        middle = windows[:, 1:-1]
        d = middle - 0.5 * (a + b)[:, None]
        min_dev = np.min(abs(d), axis=1)
        limit = np.maximum(1.0, level * np.maximum(abs(a), abs(b)))
        found = (
            ((middle[:, 0] - a) * (b - middle[:, -1]) < 0)
            & (min_dev > limit)
            & (abs(a - b) < 0.25 * min_dev)
        )
        found &= np.isfinite(windows).all(axis=1) & (
            (d > 0).all(axis=1) | (d < 0).all(axis=1)
        )
        for j in np.flatnonzero(found):
            idx = slice(j + 1, j + 1 + n)
            selected[idx] = True
            excursion[idx] = np.maximum(excursion[idx], abs(d[j]))
    return selected, excursion


def summary(y, h, z):
    valid = np.isfinite(y)
    err = h[valid] - y[valid]
    alt = z[valid] - y[valid]
    if not len(err):
        return {"n": 0}
    return {
        "n": len(err),
        "rmse": np.sqrt(np.mean(err**2)),
        "mae": np.mean(abs(err)),
        "med": np.median(abs(err)),
        "bias": err.mean(),
        "ss": err @ err,
        "trial_ss": alt @ alt,
        "gain": 100 * (1 - np.linalg.norm(alt) / np.linalg.norm(err))
        if err @ err
        else None,
    }


def aggregate(y, h, z):
    common = np.isfinite(y.reshape(-1, 4)).all(axis=1)
    whole = summary(y, h, z)
    scores = {}
    for label, mask in (
        ("available", np.ones(len(common), dtype=bool)),
        ("complete", common),
    ):
        scores[label] = {}
        for j, phase in enumerate(PHASES):
            scores[label][phase] = summary(y[j::4][mask], h[j::4][mask], z[j::4][mask])
    return {"all": whole, "phases": scores}


def audit(site, signals, raw, t, h, z, r):
    y = signals[site]
    squared = (h - y) ** 2
    indexes = np.flatnonzero(np.isfinite(y))
    peak = indexes[np.argmax(squared[indexes])]
    tag = lambda i: str(raw[site][int(t + (i + 1) * STEP)][1])
    out = {
        "qualifier": Counter(tag(i) for i in indexes),
        "max_error_at": epoch(t + (int(peak) + 1) * STEP),
        "max_abs_error": np.sqrt(squared[peak]),
        "phase": PHASES[peak % 4],
        "max_flag": tag(peak),
        "share_largest": squared[peak] / np.nansum(squared)
        if np.nansum(squared) > 0
        else None,
    }
    checks = {}
    for level in LEVELS:
        variants = {}
        for width in (1, 4):
            flags = {k: anomalous(v, level, width) for k, v in signals.items()}
            chosen, dev = flags[site]
            other = {}
            for k, m in r["dist_m"].items():
                mask = flags[k][0]

                def hits(delay, offset, marked=mask, selection=chosen):
                    events = np.flatnonzero(marked)
                    return sum(
                        np.any(abs(events + delay - i) <= offset)
                        for i in np.flatnonzero(selection)
                    )

                other[k] = {
                    "samples": int(mask.sum()),
                    "coincident": int(hits(0.0, 0.0)),
                    "delay_aligned": int(hits(m / STEP, 4.0)),
                }
            idx = np.flatnonzero(chosen)
            variants[str(width)] = {
                "samples": len(idx),
                "duration_hours": len(idx) / 4,
                "ss": squared[chosen].sum(),
                "ss_share": squared[chosen].sum() / np.nansum(squared)
                if np.nansum(squared) > 0
                else None,
                "trial_ss": np.sum((z[chosen] - y[chosen]) ** 2),
                "flags": Counter(tag(i) for i in idx),
                "greatest_departure": np.max(dev),
                "max_time": epoch(t + (int(np.argmax(dev)) + 1) * STEP)
                if len(idx)
                else None,
                "upstream": other,
            }
        checks[str(level)] = variants
    out["screens"] = checks
    return out


def subset(db, t, d, sites, meta, source):
    keys = source_keys()
    data = {}
    for s in sites:
        z = records(db, s, keys[s], t)
        if digest(z) != meta[source]["metrics"][d][s]["digest"]:
            raise ValueError("Unmatched archive")
        data[s] = {
            stamp: (q, tag, read) for stamp, q, tag, read, _ in z if q is not None
        }
    return data


def run(op, ref):
    meta = receipt()
    r = meta["network"]["routes"]["vernalis"]
    sites = [SITE, *r["dist_m"]]
    old = json.loads((ROOT / "budget216_duration_20261230/results.json").read_bytes())
    base = json.loads((ROOT / "budget216_inlets_20261230/results.json").read_bytes())
    full = []
    by = {}
    with closing(connect(Path(op))) as db0, closing(connect(Path(ref))) as db1:
        for d, t in issues().items():
            nominal = subset(db0, t, d, sites, meta, "operating")
            raw = subset(db1, t, d, sites, meta, "verification")
            if nominal != raw:
                raise ValueError("Observation copies disagree")
            quarter = frame(raw, t, STEP)
            prefix = {k: q[: ORIGIN - 3] for k, q in quarter.items()}
            p = prepare("vernalis", r, {s: q[::4] for s, q in prefix.items()})
            forecasts, _ = forecast("vernalis", r, t, 1, prefix, sources()[SITE])
            h = forecasts["hold"]
            z = forecasts["plateau"]
            future = {s: q[START:] for s, q in quarter.items()}
            y = future[SITE]
            h0 = np.full_like(h, p.y[-1])
            previous = summary(y[3::4], h0[3::4], z[3::4])
            archived = old["rows"]["vernalis"][d]["methods"]["hold"]["rmse"][-1]
            if not np.isclose(previous["rmse"], archived, rtol=1.0e-9):
                raise ArithmeticError("Hourly target changed")
            phase = aggregate(y, h, z)
            latest = base["cases"]["vernalis"]["1"][d]["metrics"]["hold"]["full"][
                "rmse"
            ]
            if not np.isclose(phase["all"]["rmse"], latest, rtol=1.0e-9):
                raise ArithmeticError("Quarter targets changed")
            by[d] = {
                "anchor_delta": h[0] - p.y[-1],
                "original_hourly": previous,
                "source": audit(SITE, future, raw, t, h, z, r),
                "phase": phase,
                "days": [
                    aggregate(y[i : i + 96], h[i : i + 96], z[i : i + 96])
                    for i in range(0, len(y), 96)
                ],
            }
            full.append((y, h, z, h0))
    y, h, z, h0 = [np.concatenate(vals) for vals in zip(*full, strict=True)]
    return {
        "overall": aggregate(y, h, z),
        "hourly": summary(y[3::4], h0[3::4], z[3::4]),
        "cases": by,
    }


if __name__ == "__main__":
    out = run(sys.argv[1], sys.argv[2])
    save(out, sys.argv[3])
    print("references", out["hourly"]["rmse"], out["overall"]["all"]["rmse"])
    for mode, ph in out["overall"]["phases"].items():
        print(
            mode,
            [
                (k, v["n"], round(float(v["rmse"]), 3), round(float(v["gain"]), 2))
                for k, v in ph.items()
            ],
        )
    for d, v in out["cases"].items():
        s = v["source"]
        print(
            d,
            v["anchor_delta"],
            s["max_error_at"],
            round(float(s["max_abs_error"]), 3),
            s["max_flag"],
            [
                (
                    j,
                    r["samples"],
                    round(float(r["ss_share"]), 3),
                    round(float(r["greatest_departure"]), 3),
                )
                for j, r in s["screens"]["0.1"].items()
            ],
        )
    for lev in LEVELS:
        print(
            lev,
            [
                sum(
                    z["source"]["screens"][str(lev)][str(width)]["samples"]
                    for z in out["cases"].values()
                )
                for width in (1, 4)
            ],
        )
