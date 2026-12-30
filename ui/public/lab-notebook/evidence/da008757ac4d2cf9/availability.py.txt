"""Are high optical readings and discharge gaps aligned on the same clock?"""

import json
import sqlite3
import sys
from contextlib import ExitStack, closing
from pathlib import Path

import analyze
import numpy as np
import prior
import replay
from river_events import OFFSETS, event, observations

FLOWS = ("OH4", "TRN", "HOL")


def mask_run(high):
    derivative = np.diff(high.astype(int), prepend=0, append=0)
    a, b = np.flatnonzero(derivative > 0), np.flatnonzero(derivative < 0)
    keep = np.ones(len(high), bool)
    if len(a):
        k = int(np.argmax(b - a))
        keep[a[k] : b[k]] = False
    return keep


def simple(event, valid, gap):
    row = {}
    for tag, filter_ in (("high", event & valid), ("ordinary", ~event & valid)):
        row[tag] = {
            "n": int(filter_.sum()),
            "gaps": int((filter_ & gap).sum()),
            "frequency": float(gap[filter_].mean()) if filter_.any() else None,
        }
    return row


def coincidence(tags, gap, remove):
    high = tags > 0
    keep = mask_run(high) if remove else np.ones_like(high)
    valid = (tags >= 0) & keep
    out = simple(high, valid, gap)
    hits = high & valid
    if not hits.any() or not ((~high) & valid).any():
        return {**out, "shift_fraction": None, "qualifies": False}
    # Cyclic FFT gives exact integer counts after rounding. The zero lag
    # identity and all-lag sum protect against a scaling or mask mistake.
    counts = np.fft.ifft(np.fft.fft(hits) * np.fft.fft(gap).conj()).real
    discrete = np.rint(counts).astype(int)
    if (
        np.max(abs(discrete - counts)) > 1e-8
        or discrete[0] != out["high"]["gaps"]
        or discrete.sum() != hits.sum() * gap.sum()
    ):
        raise ValueError("Shift count identity")
    shift = float(np.mean(discrete >= discrete[0]))
    ok = bool(
        hits.sum() >= 10
        and out["high"]["gaps"] > 0
        and shift <= 0.05
        and out["high"]["frequency"] >= 2 * out["ordinary"]["frequency"]
    )
    return {**out, "shift_fraction": shift, "qualifies": ok}


def synchrony(labels, gaps, others, other_optics):
    high = labels > 0
    valid = labels >= 0
    whole = coincidence(labels, gaps, False)
    without = coincidence(labels, gaps, True)
    idx = np.arange(4, len(valid) - 4)
    lag = {str(15 * j): simple(high[idx], valid[idx], gaps[idx + j]) for j in OFFSETS}
    return {
        "same": whole,
        "except_longest": without,
        "offsets_min": lag,
        "any_other_flow": simple(high, valid, np.any(others, axis=0)),
        "both_other_flow": simple(high, valid, np.all(others, axis=0)),
        "any_other_optics": simple(high, valid, np.any(other_optics, axis=0)),
        "passes": whole["qualifies"] and without["qualifies"],
    }


def receipts(db, site, sensor, ticks, unit):
    a = tuple(
        db.execute(
            """SELECT o.t,o.value,o.qualifier,s.unit,o.fetched_at
    FROM obs o JOIN series s ON o.series_id=s.id
    WHERE s.source='cdec' AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ?
    ORDER BY o.t""",
            (site, sensor, int(ticks[0]), int(ticks[-1])),
        )
    )
    filter_, counts = analyze.screen((row[:4] for row in a), ticks, unit)
    received = np.full(len(ticks), np.nan)
    for t, v, flag, u, time in a:
        if (
            t % 900
            or (flag or "").strip()
            or u != unit
            or v is None
            or not np.isfinite(v)
            or (u != "m3/s" and not 0 <= v <= 4000)
        ):
            continue
        i = (t - int(ticks[0])) // 900
        if not np.isfinite(filter_[i]):
            raise ValueError("Receipt screen changed")
        if time and np.isfinite(time) and time >= t:
            received[i] = time
    return filter_, received, counts


def timing(kept, received, ticks):
    out = {}
    for delay in (0, 8, 24):
        cutoff = ticks[99 - delay]
        usable = np.isfinite(kept) & (ticks <= cutoff)
        can = usable & np.isfinite(received)
        history = can & (received <= cutoff)
        row = {
            "deadline": int(cutoff),
            "n": int(usable.sum()),
            "on_time": int(history.sum()),
            "unknown": int((usable & ~can).sum()),
            "later": int((can & ~history).sum()),
            "available_at_issue": int((can & (received <= ticks[99])).sum()),
        }
        assert row["on_time"] + row["unknown"] + row["later"] == row["n"]
        out[str(delay // 4)] = row
    return out


def vintage(db, original, site, ticks, unit, raw, flow, tags):
    out = {}
    for param, units, obs in (
        ("turbidity_fnu", unit, raw),
        ("discharge", "m3/s", flow),
    ):
        # No later readings from the issue archive are used, even to count gaps.
        n = 100 if original else len(ticks)
        x, arrived, counts = receipts(db, site, param, ticks[:n], units)
        check = {"quality": counts, "overlap": analyze.overlap(x, obs[:n])}
        if original:
            check["availability"] = timing(x, arrived, ticks[:n])
        else:
            check["missing"] = simple(tags > 0, tags >= 0, ~np.isfinite(x[100:]))
        out[param] = check
    return out


def run(web, initial, backfill):
    if (
        replay.digest(initial) != prior.ARCHIVE
        or replay.digest(backfill) != analyze.ARCHIVE
    ):
        raise ValueError("Changed receipt archives")
    with ExitStack() as stack:
        old, final = [
            stack.enter_context(
                closing(
                    sqlite3.connect(
                        p.resolve().as_uri() + "?mode=ro&immutable=1", uri=True
                    )
                )
            )
            for p in (initial, backfill)
        ]
        evidence = {(d, s): values for d, s, values in observations(web) if s in FLOWS}
        reports = {}
        for d in analyze.DATES:
            reports[d] = {}
            for s in FLOWS:
                ticks, raw, _, flow, info = evidence[d, s]
                peers = [evidence[d, k] for k in FLOWS if k != s]
                for record in peers:
                    np.testing.assert_array_equal(record[0], ticks)
                tests = {}
                for k in (3, 6, 9):
                    labels = event(raw[100:], k)[0]
                    tests[str(k)] = synchrony(
                        labels,
                        ~np.isfinite(flow[100:]),
                        [~np.isfinite(t[3][100:]) for t in peers],
                        [~np.isfinite(t[1][100:]) for t in peers],
                    )
                args = (s, ticks, info["unit"], raw, flow, event(raw[100:], 6)[0])
                reports[d][s] = {
                    "coincidence": tests,
                    "initial": vintage(old, True, *args),
                    "verification": vintage(final, False, *args),
                }
    summary = {
        s: {
            k: [d for d, t in reports.items() if t[s]["coincidence"][k]["passes"]]
            for k in ("3", "6", "9")
        }
        for s in FLOWS
    }
    return {
        "initial_sha256": prior.ARCHIVE,
        "verification_sha256": analyze.ARCHIVE,
        "passes_by_period": summary,
        "measurements": reports,
    }


if __name__ == "__main__":
    out = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(out, allow_nan=False, indent=2) + "\n")
    print(out["passes_by_period"])
    for d, sites in out["measurements"].items():
        a = sites["OH4"]
        print(d, a["initial"]["turbidity_fnu"]["availability"]["0"])
        if d.startswith("11"):
            b = a["coincidence"]["6"]
            print(
                "same",
                b["same"],
                "omitted",
                b["except_longest"],
                "others",
                b["any_other_flow"],
            )
            print("final", a["verification"]["turbidity_fnu"]["overlap"])
