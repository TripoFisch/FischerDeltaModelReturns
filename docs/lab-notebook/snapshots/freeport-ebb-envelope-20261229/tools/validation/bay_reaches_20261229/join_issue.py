"""Break the inflow into a river input and a tidal gauge reading. No feedback."""

import numpy as np, json, sys
from freeport import source, observations, cnrfc, center
import freeport
from meter_tides import BASIC, fit, basis, fit_ok
from unittest.mock import patch
from sherman import HERE, SCR, save
from region_review import csv_rows
import hashlib

POINTS = dict(FPOC1="11447650", VONC1="11425500")
DAY = 96


def point_read(name, t):
    with patch.object(freeport, "SITE", POINTS[name]):
        return observations(t)


def predict(name, issue):
    stamp = cnrfc.issue_time(issue)
    launch = stamp + 21600
    x, q, pub = source(issue, name)
    if not stamp <= pub <= launch:
        raise ValueError("late file")
    source_end = (x[-1] - launch) / 3600
    know = np.arange(1 - 28 * DAY - 24, 1) / 4
    t = launch + (know * 3600).astype(int)
    y, receipt = point_read(name, t)
    h = np.arange(1, 14 * DAY + 1) / 4
    timing = np.r_[know, h]
    official = np.interp(launch + h * 3600, x, q)
    out = dict(reference_hold=official)
    end_data = {}
    for lag in (0, 6):
        j = -1 - 4 * lag
        clock = know[: len(know) + j + 1]
        prior = y[: len(know) + j + 1]
        assert clock[-1] == -lag
        # Input check written as a prefix. The routine has no target vector.
        if (
            not np.isfinite(prior[-1])
            or not fit_ok(prior[-21 * DAY :])
            or not np.isfinite(prior[-100:]).all()
        ):
            end_data[lag] = {"missing": "launch data"}
            continue
        prefix = "issue" if lag else "live"
        tide = fit(prior[-21 * DAY :], clock[-21 * DAY :], BASIC)
        if tide is None:
            continue
        forecast = np.arange(1, 14 * DAY + 4 * lag + 50) / 4 - lag
        add = prior[-1] - np.interp(launch - lag * 3600, x, q)
        z = np.maximum(
            0,
            np.interp(launch + forecast * 3600, x, q)
            + add * np.maximum(0, 1 - (forecast + lag) / 24),
        )
        r = center(np.r_[prior[-100:], z])[100 + 4 * lag : -49]
        wave = basis(h, BASIC) @ tide
        out[prefix + "_raw"] = r
        out[prefix + "_last"] = np.full(len(h), prior[-1])
        out[prefix + "_tide"] = r + wave
        out[prefix + "_fade"] = r + wave * np.exp(-(h + lag) / 168)
        out[prefix + "_flow"] = r + wave * np.clip(
            np.sqrt(prior[-100:].mean() / np.maximum(r, 0.05)), 0.5, 2
        )
        info = end_data[lag] = dict(cutoff=int(t[len(prior) - 1]), join=float(add))
        early = prior[-28 * DAY : -14 * DAY]
        later = prior[-14 * DAY :]
        if fit_ok(early) and fit_ok(later):
            co = fit(early, clock[-28 * DAY : -14 * DAY], BASIC)
            anomalies = later - center(later)
            use = np.isfinite(anomalies)
            if co is not None and use.sum() >= DAY * 7:
                p = basis(clock[-14 * DAY :][use], BASIC) @ co
                base = anomalies[use]
                weight = np.clip(
                    1 - np.sum((base - p) ** 2) / max(1e-8, np.sum(base * base)), 0, 1
                )
                info["prelaunch_skill"] = float(weight)
                out[prefix + "_gate"] = r + wave * (weight > 0)
                out[prefix + "_skill"] = r + weight * wave
    assert all(len(s) == len(h) and np.isfinite(s).all() for s in out.values())
    return (
        int(launch),
        h,
        out,
        dict(
            pub=pub,
            native_h=source_end,
            history=receipt,
            ends=end_data,
            prediction={
                k: hashlib.sha256(v.astype("<f8").tobytes()).hexdigest()
                for k, v in out.items()
            },
        ),
    )


def measure(name, issue, group, rows, traces):
    start, h, fields, meta = predict(name, issue)
    # Future readings enter the verifier for the first time here.
    t = start + np.arange(-50, 14 * DAY + 51) * 900
    y, proof = point_read(name, t)
    meta.update(verification=proof, launch=start)
    windows = dict(
        whole=(0, 336),
        first=(0, 48),
        w1=(0, 168),
        w2=(168, 336),
        native=(0, meta["native_h"]),
        tail=(meta["native_h"], 336),
    )
    for target, values in [("raw", y), ("center", center(y))]:
        for shift in (-1, 0, 1):
            truth = values[51 + shift : 51 + shift + len(h)]
            if len(truth) != len(h):
                truth = np.r_[truth, np.nan]
            for band, (lo, hi) in {
                **windows,
                **{"day" + str(k + 1): (24 * k, 24 * (k + 1)) for k in range(14)},
            }.items():
                if shift and band not in ("whole", "first", "w1", "w2"):
                    continue
                test = (h > lo) & (h <= hi)
                keep = test & np.isfinite(truth)
                if not test.any() or keep.sum() < test.sum() * 0.8:
                    continue
                for arm, v in fields.items():
                    e = v[keep] - truth[keep]
                    rows.append(
                        dict(
                            point=name,
                            group=group,
                            issue=issue,
                            lag=shift * 15,
                            target=target,
                            band=band,
                            arm=arm,
                            n=len(e),
                            error=np.mean(e**2) ** 0.5,
                            bias=e.mean(),
                            direction=np.mean(v[keep] * truth[keep] > 0),
                        )
                    )
                    if (
                        target == "raw"
                        and shift == 0
                        and band.startswith("day")
                        and arm in ("live_raw", "live_tide", "live_gate", "live_flow")
                    ):
                        traces.setdefault((name, arm, int(band[3:])), []).append(
                            (start, e, group, issue)
                        )
    return meta


def intervals(traces):
    rows = []
    for (name, arm, day), entries in traces.items():
        for cutoff, e, group, issue in entries:
            if group != "transfer":
                continue
            history = [
                (start, z) for start, z, _, _ in entries if start + 14 * 86400 < cutoff
            ]
            if len(history) < 5:
                continue
            q = np.quantile(np.abs(np.concatenate([v for t, v in history])), 0.8)
            r = np.quantile([np.mean(v * v) ** 0.5 for _, v in history], 0.8)
            for typ, half in [("pooled", q), ("issue", r)]:
                rows.append(
                    dict(
                        point=name,
                        arm=arm,
                        day=day,
                        issue=issue,
                        support=len(history),
                        last_end=max(t for t, v in history) + 14 * 86400,
                        cutoff=cutoff,
                        typ=typ,
                        n=len(e),
                        covered=int((abs(e) <= half).sum()),
                        width=2 * half,
                    )
                )
    csv_rows("discharge-bands", rows)


def experiment():
    rows, ledger, traces = [], {}, {}
    groups = dict(
        development=list(json.loads((HERE / "freeport-wide.json").read_text()))[7:],
        transfer=list(json.loads((HERE / "freeport-challenge.json").read_text())),
    )
    assert len(groups["transfer"]) == 14 and len(groups["development"]) == 13
    for name in POINTS:
        for g, issues in groups.items():
            for i in issues:
                try:
                    m = measure(name, i, g, rows, traces)
                except ValueError as exc:
                    m = dict(skip=str(exc))
                ledger[name + "-" + i] = m
    save("join-support.json", ledger)
    csv_rows("join-comparison", rows)
    intervals(traces)
    print(len(rows), {k: v["skip"] for k, v in ledger.items() if "skip" in v})


if __name__ == "__main__":
    experiment()
