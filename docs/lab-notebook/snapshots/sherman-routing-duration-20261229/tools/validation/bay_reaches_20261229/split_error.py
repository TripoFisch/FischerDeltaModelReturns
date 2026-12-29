"""Separate the signed transport by route and tide from mean and phase error."""

import json
import numpy as np
from region_review import (
    assembly,
    SCR,
    HERE,
    save,
    compare,
    csv_rows,
    CASES,
    SHORT,
    EMM,
)
from meter_ec import digest

TRIALS = ["baseline", "flat", "ordered"]
BINS = {"first5": (0, 120), "rest": (120, 336), "whole": (0, 336)}


def advective(c, rows, receipts):
    data = {}
    for tag in TRIALS:
        with np.load(SCR / (c + "-" + tag + "-loads.npz")) as f:
            t, q, s, keys = f["t"], f["q"], f["loads"], f["keys"]
            assert keys.tolist() == [283, 299, 284, 300, 51]
            assert np.all(np.diff(t) == 300)
            if data:
                np.testing.assert_array_equal(q, rate)
                np.testing.assert_array_equal(t, t0)
            rate, t0 = q, t
            data[tag] = s
            assert np.min(s * q) >= -1.0e-7
            receipts.append(
                dict(
                    case=c,
                    arm=tag,
                    flow=digest(q),
                    advected=digest(s),
                    residual=float(f["residual"]),
                )
            )
    h = (t - t[0] + 300) / 3600
    ebb = rate[:, 4, 0] > 0
    for name, (a, b) in BINS.items():
        bucket = (h > a) & (h <= b)
        for phase, sel in [("seaward", ebb), ("landward", ~ebb)]:
            choose = bucket & sel
            for k, channel in enumerate(keys):
                for end in (0, 1):
                    flow = rate[:, k, end]
                    for side, direction in [
                        ("forward", flow >= 0),
                        ("backward", flow < 0),
                    ]:
                        mask = choose & direction
                        x = flow[mask] * 300
                        r = dict(
                            case=c,
                            period=name,
                            phase=phase,
                            channel=channel,
                            face=end,
                            direction=side,
                            n=len(x),
                            water_m3=x.sum(),
                            gross_m3=abs(x).sum(),
                        )
                        for tag, s in data.items():
                            load = s[mask, k, end].sum()
                            r[tag] = load
                            r[tag + "_departure"] = load - r["baseline"]
                        rows.append(r)


def separate(e, h):
    labels = np.floor((h - 0.25) / 25)
    _, idx = np.unique(labels, return_inverse=True)
    mean = np.bincount(idx, e) / np.bincount(idx)
    a = mean[idx]
    b = e - a
    mean_ss = a @ a
    tide_ss = b @ b
    total = e @ e
    np.testing.assert_allclose(mean_ss + tide_ss, total, rtol=1e-12, atol=1e-8)
    return mean_ss, tide_ss


def partition(c, stats):
    h, y, _, names, model = assembly(c, TRIALS[1:])
    for period, (a, b) in BINS.items():
        for j, n in enumerate(names):
            sel = np.isfinite(y[:, j]) & (h > a) & (h <= b)
            if sel.sum() < 24:
                continue
            strict = (
                n in SHORT
                and n != EMM
                and SHORT[n] not in ("Prisoners Point", "Port Chicago")
                and c in ("oct03", "oct18", "nov02")
            )
            r = dict(
                case=c, period=period, site=n, matched_location=strict, n=int(sel.sum())
            )
            for tag, series in model.items():
                e = series[sel, j] - y[sel, j]
                x, z = separate(e, h[sel])
                r[tag] = np.sqrt((x + z) / len(e))
                r[tag + "_bg"] = x / len(e)
                r[tag + "_within"] = z / len(e)
                r[tag + "_bias"] = e.mean()
                r[tag + "_rel"] = 100 * (r[tag] / r["prior"] - 1)
            stats.append(r)


def summarize(rows, loads):
    counts = []
    for period in BINS:
        for domain in ("all", "tight"):
            r = [
                s
                for s in rows
                if s["period"] == period and (domain == "all" or s["matched_location"])
            ]
            for arm in ["flat", "ordered"]:
                avg = lambda key: np.mean([s[key] for s in r])
                delta = np.array([s[arm + "_rel"] for s in r])
                z = dict(
                    group=domain,
                    period=period,
                    arm=arm,
                    n=len(r),
                    better=int((delta < 0).sum()),
                    within_one_pct=int((abs(delta) < 1).sum()),
                    worse5=int((delta > 5).sum()),
                    mean_pct=delta.mean(),
                    largest=r[np.argmax(delta)]["site"],
                    before=avg("prior"),
                    after=avg(arm),
                    mean_component=avg(arm + "_bg") - avg("prior_bg"),
                    within_component=avg(arm + "_within") - avg("prior_within"),
                )
                counts.append(z)
                print(
                    domain,
                    period,
                    arm,
                    len(r),
                    z["better"],
                    *(
                        round(z[k], 3)
                        for k in ("mean_pct", "mean_component", "within_component")
                    ),
                )
    csv_rows("ledger-scores", counts)
    # Only parallel channels are summed. Never add an upstream and downstream face.
    q = []
    for period in BINS:
        for phase in ("landward", "seaward"):
            for route, channels in [("lake", (283, 299)), ("west", (51, 300))]:
                r = [
                    s
                    for s in loads
                    if s["phase"] == phase
                    and s["period"] == period
                    and s["channel"] in channels
                    and s["face"] == 1
                ]
                for arm in ["flat", "ordered"]:
                    diffs = [
                        sum(s[arm + "_departure"] for s in r if s["case"] == c)
                        for c in CASES
                    ]
                    q.append(
                        dict(
                            route=route,
                            period=period,
                            phase=phase,
                            arm=arm,
                            sign_positive=int((np.asarray(diffs) > 0).sum()),
                            mean_difference=np.mean(diffs),
                            mean_abs_difference=np.mean(np.abs(diffs)),
                            min=min(diffs),
                            max=max(diffs),
                        )
                    )
    csv_rows("ledger-branches", q)


if __name__ == "__main__":
    rows, loads, receipts = [], [], []
    for c in CASES:
        partition(c, rows)
        advective(c, loads, receipts)
    csv_rows("ledger-local", rows)
    csv_rows("ledger-end", loads)
    save("ledger-inputs.json", receipts)
    summarize(rows, loads)
