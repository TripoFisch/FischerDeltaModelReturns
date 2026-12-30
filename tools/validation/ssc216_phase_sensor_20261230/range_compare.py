"""Separate shape, level selection and feature extrapolation without fitting targets."""

import json
import sys
from pathlib import Path

import anchor
import numpy as np
import predict as p
import replay
from latency import timed

MODES = ("hold", "median", "power", "feature", "response", "neighbours", "level")


def project(history, x, delay):
    y = np.asarray(history[: 100 - delay])
    ix = np.flatnonzero(np.isfinite(y))
    if not len(ix):
        return {}, {"state": "no reading"}
    fitted, reason = timed(history, x, delay, "clock", "hold")
    a = y[ix]
    n = len(fitted)
    hold = np.full(n, a[-1])
    med = np.full(n, np.median(a))
    out = {k: hold for k in MODES}
    out["median"] = med
    meta = {"state": reason, "history": len(a), "observed_before": [a.min(), a.max()]}
    if reason != "active":
        return out, meta
    z = x[ix]
    target = x[100:]
    beyond = ((target < z.min(axis=0)) | (target > z.max(axis=0))).any(axis=1)
    high = (fitted < a.min()) | (fitted > a.max())
    out["power"] = fitted
    out["feature"] = np.where(beyond, med, fitted)
    out["response"] = np.where(high, med, fitted)
    out["level"] = med
    sd = z.std(axis=0)
    distance = np.sum(((target[:, None, :] - z[None, :, :]) / sd) ** 2, axis=-1)
    count = int(np.ceil(np.sqrt(len(z))))
    idx = np.argsort(distance, axis=1, kind="stable")[:, :count]
    out["neighbours"] = np.median(a[idx], axis=1)
    meta.update(
        outside_input=int(beyond.sum()),
        outside_response=int(high.sum()),
        forecast_levels=n,
        model_range=[fitted.min(), fitted.max()],
        neighbours=count,
        mean_abs_delta={k: np.mean(abs(v - med)) for k, v in out.items()},
    )
    return out, meta


def analysis(cases, flow, delay, q):
    data = {}
    for d, s, lab, obs, *_ in cases:
        factor = lab["ratios"].get(str(q), 1.0)
        out, meta = project(obs[:100] * factor, flow[d][s]["power"], delay)
        verify = obs[100:] * factor
        n = int(np.isfinite(verify).sum())
        info = data[d, s] = {"n": n, "prior": meta, "scores": {}}
        if not n or not out:
            continue
        info["observed_after"] = [np.nanmin(verify), np.nanmax(verify)]
        omitted = verify.copy()
        omitted[np.nanargmax(verify)] = np.nan
        for k, y in out.items():
            scores = info["scores"][k] = {
                tag: anchor.mud.errors(y[z], verify[z])
                for tag, z in anchor.mud.HALVES.items()
            }
            scores["drop_max"] = anchor.mud.errors(y, omitted)
    summary = {k: anchor.aggregate(data, k, False) for k in MODES}
    active = [
        f"{d}-{s}"
        for (d, s), v in data.items()
        if v["n"] and v["prior"]["state"] == "active"
    ]
    for k in MODES:

        def omit(skip, k=k):
            return anchor.weights(
                (s, row["scores"][k]["all"])
                for (d, s), row in data.items()
                if skip not in (d, s) and skip != f"{d}-{s}" and row["scores"]
            )

        summary[k]["omitted"] = {
            key: omit(key)
            for key in (*replay.DATES, *anchor.CODES, *[f"{d}-{s}" for d, s in data])
        }
    guards = {}
    for k in MODES[2:]:
        controls = ("median", "hold") if k == "level" else ("median", "hold", "level")
        x = summary[k]
        tests = {
            "main": all(
                x["all"][m] < summary[c]["all"][m] for m in anchor.K for c in controls
            ),
            "weeks": all(
                x[p][m] < summary[c][p][m]
                for p in ("early", "late")
                for m in anchor.K
                for c in controls
            ),
            "omissions": all(
                row[m] <= summary[c]["omitted"][skip][m]
                for skip, row in x["omitted"].items()
                for m in anchor.K
                for c in controls
            ),
            "station": all(
                v["rmse"] <= 1.01 * summary["hold"]["stations"][s]["rmse"]
                for s, v in x["stations"].items()
            ),
            "coverage": len(active) * 2 > x["all"]["periods"],
        }
        guards[k] = {"passes": all(tests.values()), **tests}
    return {
        "active": active,
        "summary": summary,
        "guards": guards,
        "records": {f"{d}-{s}": v for (d, s), v in data.items()} if q is None else {},
    }


def run(water, model, archive):
    flow = {d: p.predictors(water, d) for d in replay.DATES}
    cases = list(anchor.evidence(model, archive))
    reference = json.loads(
        (Path(__file__).resolve().parent / "latency.json").read_bytes()
    )
    out = {}
    for delay in (0, 8, 24):
        for q in (None, 25, 50, 75):
            name = f"lag_{delay // 4}_optical_{q}"
            row = out[name] = analysis(cases, flow, delay, q)
            control = reference[name]["clock_hold"]
            for k in ("hold", "median", "power"):
                if row["summary"][k]["all"] != control["scores"][k]:
                    raise ValueError("Changed station support")
            if q is None and row["active"] != control["active"]["power"]["names"]:
                raise ValueError("Changed active tests")
    return out


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for name, row in data.items():
        if name.endswith("None"):
            print(
                name,
                [
                    (k, round(v["all"]["mae"], 4), round(v["all"]["rmse"], 4))
                    for k, v in row["summary"].items()
                ],
            )
            for k in row["active"]:
                case = row["records"][k]
                r = case["prior"]
                print(
                    k,
                    r["outside_input"],
                    r["outside_response"],
                    [
                        round(float(r[v][1]), 1)
                        for v in ("observed_before", "model_range")
                    ],
                    round(case["observed_after"][1], 1),
                )
