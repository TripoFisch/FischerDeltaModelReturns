"""Private optical-equivalent station prediction under causal tidal coordinates."""

import json
import pickle
import sys
import tomllib
from pathlib import Path

import anchor
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq

HYPOTHESES = ("orbit", "power", "excursion")
STATS = ("hold", "median", "mean")
MODES = (*STATS, "channel", "gated", *HYPOTHESES)


def signals(u, h):
    if not np.isfinite(u + h).all() or min(h) <= 0:
        raise ValueError("Invalid hydraulic inputs")
    omega = 2 * np.pi / (745 * 60)
    response = abs(u) ** 3
    pulse = response.copy()
    x = np.zeros(len(u))
    du = np.zeros(len(u))
    du[12:] = (u[12:] - u[:-12]) / (omega * 3600.0)
    alpha = -np.expm1(-300 * omega)
    tau = h / 0.00025
    for i in range(1, len(u)):
        pulse[i] = pulse[i - 1] + alpha * (response[i] - pulse[i - 1])
        x[i] = x[i - 1] + (-np.expm1(-300 / tau[i])) * (u[i] * tau[i] - x[i - 1])
    return {
        k: np.column_stack(pair)
        for k, pair in zip(
            HYPOTHESES, ((u, du), (response, pulse), (u, x)), strict=True
        )
    }


def predictors(water, d):
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    path = (water if d == "11-19" else water / d) / "network.pickle"
    if d not in replay.DATES or replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Unknown origin")
    with path.open("rb") as f:
        g, w, ch, z = pickle.load(f)
    geometry = oq.surface_exchange.sections(ch, z, w)
    clock = oq.clock_of(g, w)
    idx = (clock > ref["issue"] - 25 * 3600) & (clock % 900 == 0)
    np.testing.assert_array_equal(
        clock[idx], np.arange(ref["issue"] - 99 * 900, ref["last"] + 1, 900)
    )
    specs = tomllib.loads((replay.ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    out = {}
    for s in specs:
        k = g.channel_ids.index(s["channel"])
        length = g.net.length[k]
        loc = 0.3048 * s["distance"] / length
        if not 0 <= loc <= 1:
            raise ValueError("Sensor outside section")
        u = (
            ((1 - loc) * w.flow[:, k, 0] + loc * w.flow[:, k, 1])
            * length
            / w.volume[:, k]
        )
        h = w.volume[:, k] / geometry.surface[:, k]
        out[s["site"]] = {key: f[idx] for key, f in signals(u, h).items()}
    return out


def estimate(x, y, selection, steps):
    training = x[selection]
    mean = training.mean(axis=0)
    scale = training.std(axis=0)
    if not np.isfinite(scale).all() or min(scale) <= 0:
        raise ValueError("Unidentifiable features")
    row = (x - mean) / scale
    design = np.column_stack((np.ones(len(x)), row))
    beta, _, rank, _ = np.linalg.lstsq(design[selection], y[selection], rcond=None)
    if rank != 3:
        raise ValueError("Aliased signal")
    predicted = design[steps] @ beta
    if not np.isfinite(predicted).all() or np.min(predicted) <= 0:
        raise ValueError("Inadmissible concentration")
    return predicted


def predict(past, features, delay):
    if len(past) != 100 or len(features) <= 100 or delay not in (0, 8, 24):
        raise ValueError("Invalid support")
    kept = np.flatnonzero(np.isfinite(past[: 100 - delay]))
    if len(kept) == 0:
        raise ValueError("No history")
    flat = np.full(len(features) - 100, np.median(past[kept]))
    halves = (kept[kept < 50], kept[kept >= 50])
    if min(map(len, halves)) < 32:
        return flat, "history"
    try:
        wins = []
        for train, test in (halves, halves[::-1]):
            pred = estimate(features, past, train, test)
            base = np.median(past[train]) - past[test]
            e = pred - past[test]
            wins.append(np.mean(abs(e)) < np.mean(abs(base)) and e @ e < base @ base)
        if not all(wins):
            return flat, "cross_validation"
        return estimate(features, past, kept, slice(100, None)), "active"
    except ValueError as exc:
        return flat, str(exc)


def evaluate(cases, flow, delay, quant):
    data = {}
    active = {k: 0 for k in HYPOTHESES}
    for d, site, lab, z, warm, future in cases:
        ratio = lab["ratios"].get(str(quant), 1.0)
        y = z * ratio
        pred, history = anchor.anchor(y[:100], warm, future, delay)
        valid = y[100:]
        n = int(np.count_nonzero(np.isfinite(valid)))
        row = data[d, site] = {
            "n": n,
            "multiplier": ratio,
            "prior": history,
            "scores": {},
        }
        if not n or not pred:
            row["channel_only"] = anchor.mud.errors(future, valid)
            continue
        reasons = row["choice"] = {}
        pred["mean"] = np.full(len(valid), np.nanmean(y[: 100 - delay]))
        for k in HYPOTHESES:
            pred[k], reasons[k] = predict(y[:100], flow[d][site][k], delay)
            active[k] += int(reasons[k] == "active")
        omit = valid.copy()
        omit[np.nanargmax(valid)] = np.nan
        for k in MODES:
            errors = row["scores"][k] = {
                p: anchor.mud.errors(pred[k][i], valid[i])
                for p, i in anchor.mud.HALVES.items()
            }
            errors["drop_max"] = anchor.mud.errors(pred[k], omit)
    rows = {k: anchor.aggregate(data, k, False) for k in MODES}
    guards = {}
    for key in HYPOTHESES:
        r = rows[key]
        checks = {
            "controls": all(
                r["all"][m] < rows[c]["all"][m] for m in anchor.K for c in STATS
            ),
            "weekly": all(
                r[p][m] <= rows["hold"][p][m]
                for m in anchor.K
                for p in ("early", "late")
            ),
            "station": all(
                t["n"]
                and t["rmse"]
                <= 1.01 * min(rows[c]["stations"][s]["rmse"] for c in STATS)
                for s, t in r["stations"].items()
            ),
            "active": active[key] * 2 > r["all"]["periods"],
        }
        guards[key] = {
            "fits": active[key],
            "criteria": checks,
            "passes": all(checks.values()),
        }
    if quant is not None:
        for row in data.values():
            row.pop("scores")
    return {
        "guards": guards,
        "scores": rows,
        "sites": {f"{d}-{s}": v for (d, s), v in data.items()},
    }


def run(water, model, archive):
    flow = {d: predictors(water, d) for d in replay.DATES}
    cases = list(anchor.evidence(model, archive))
    return {
        f"lag_{lag // 4}_optical_{q}": evaluate(cases, flow, lag, q)
        for lag in (0, 8, 24)
        for q in (None, 25, 50, 75)
    }


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for key, r in data.items():
        if key.endswith("None"):
            print(
                key,
                r["scores"]["hold"]["all"]["n"],
                {
                    k: [round(float(v["all"][m]), 4) for m in anchor.K]
                    for k, v in r["scores"].items()
                },
                r["guards"],
            )
