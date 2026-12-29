"""Compare fixed launch forecasts on exactly matched historical hours."""

import json
from pathlib import Path

import numpy as np
from score_strait import BANDS, evaluate
from score_strait import DAYS as DAILY
from support_strait import dump

from archive_shelf import COAST, DAYS, LEVELS, SITES, ST
from shelf_forecast import ATM, LEAD, REF


def targets(inputs, name="obs"):
    times = inputs["t"]
    indices = np.searchsorted(times, inputs["origin"])[:, None] + LEAD
    assert np.array_equal(times[indices], inputs["origin"][:, None] + 3600 * LEAD)
    return inputs[name][indices]


def row(y, models, names, lo, hi, shared, full):
    truth = y[:, lo - 1 : hi]
    cand = {k: p[:, lo - 1 : hi] for k, p in models.items()}
    valid = np.isfinite(truth)
    for p in cand.values():
        valid &= np.isfinite(p)
    if shared:
        valid &= valid.all(2)[:, :, None]
    needed = 0.9 * (hi - lo + 1)
    valid &= (valid.sum(1) >= needed)[:, None, :]
    n = valid.sum(1)
    ready = (n > 0).sum(0)
    eligible = ready >= 4
    support = {
        "stations": list(names),
        "eligible": eligible.tolist(),
        "complete": ready.tolist(),
        "hours": n.sum(0).tolist(),
    }
    if not (eligible.all() if shared else eligible.any()):
        return support
    sites = np.asarray(names)[eligible]
    x = np.where(valid, truth, np.nan)[:, :, eligible]
    p = {k: q[:, :, eligible] for k, q in cand.items()}
    q = evaluate(x, p, needed, sites.tolist())
    support["metrics"] = q
    if full:
        support["launch_hours"] = n.tolist()
        selected = n[:, eligible]
        count = selected.sum(0)
        keep = count - selected
        for key, u in p.items():
            delta = np.where(np.isfinite(x), u - x, 0)
            e = np.sum(delta**2, axis=1)
            omitted = np.sqrt(np.maximum(0, e.sum(0) - e) / keep).mean(1)
            q["models"][key]["omit_one"] = omitted.tolist()
            q["models"][key]["rmse_by_launch"] = [
                [float(np.sqrt(a / b)) if b else None for a, b in zip(ee, nn)]
                for ee, nn in zip(e, selected)
            ]
    return support


def comparison(report, key, ref):
    if any("metrics" not in report[b] for b in BANDS):
        return {"supported": False}
    changes = {}
    sites = None
    worse = None
    for band in BANDS:
        metric = report[band]["metrics"]
        if sites is None:
            sites = metric["stations"]
        elif sites != metric["stations"]:
            return {"supported": False, "cause": "different sites across bands"}
        trial, parent = (metric["models"][k] for k in (key, ref))
        changes[band] = trial["equal_rmse"] / parent["equal_rmse"] - 1
        for s, a, b in zip(sites, trial["rmse"], parent["rmse"]):
            ratio = a / b - 1
            if worse is None or ratio > worse["increase"]:
                worse = {
                    "site": s,
                    "period": band,
                    "candidate_m": a,
                    "reference_m": b,
                    "increase": ratio,
                }
    overall = report["whole"]["metrics"]
    a, b = [overall["models"][k] for k in (key, ref)]
    d = np.array(a["rmse"]) - np.array(b["rmse"])
    deletion = np.array(a["omit_one"]) - np.array(b["omit_one"])
    passed = bool(
        max(changes[k] for k in ("whole", "week2")) <= -0.01
        and max(changes[k] for k in ("short", "day14")) <= 0
        and worse["increase"] <= 0.05
        and max(deletion) < 0
    )
    return {
        "supported": True,
        "stations": sites,
        "gain_test": passed,
        "wins": int((d < -1e-12).sum()),
        "losses": int((d > 1e-12).sum()),
        "ties": int((np.abs(d) <= 1e-12).sum()),
        "rmse_difference_m": d.tolist(),
        "average_error_change": changes,
        "worst": worse,
        "deleting_each_launch_m": deletion.tolist(),
    }


def evaluate_panel(y, models, stations, shared=False, daily=True):
    ix = [SITES.index(k) for k in stations]
    measurements = y[:, :, ix]
    trial = {k: x[:, :, ix] for k, x in models.items()}
    summary = {
        b: row(measurements, trial, stations, a, e, shared, b == "whole")
        for b, (a, e) in BANDS.items()
    }
    tests = {
        name + "_vs_control": comparison(summary, name, "control")
        for name in models
        if name != "control"
    }
    for ref in REF:
        if ref in trial and ref != "control" and "weighted" in trial:
            tests["weighted_vs_" + ref] = comparison(summary, "weighted", ref)
    if "published_weighted" in trial:
        tests["weighted_vs_published_weighted"] = comparison(
            summary, "weighted", "published_weighted"
        )
    by_day = {}
    if daily:
        for key, (a, b) in DAILY.items():
            result = row(measurements, trial, stations, a, b, shared, False)
            data = {"hours": result["hours"], "complete": result["complete"]}
            if "metrics" in result:
                m = result["metrics"]
                data.update(
                    {
                        "stations": m["stations"],
                        "scores": {
                            k: {
                                q: values[q]
                                for q in ("equal_rmse", "rmse", "mae", "bias")
                            }
                            for k, values in m["models"].items()
                        },
                    }
                )
            by_day[str(key)] = data
    return {"bands": summary, "decisions": tests, "daily": by_day}


def run(inputs, forecasts, coast, raw):
    target = targets(inputs, "raw" if raw else "obs")
    ids = COAST if coast else LEVELS
    groups = {"principal": (*REF, *ATM), "tide": REF}
    if coast:
        groups["regional"] = (*REF, "common", "regional")
    result = {"days": DAYS, "source": "finite" if raw else "unflagged"}
    for tag, keys in groups.items():
        panel = {k: forecasts[k] for k in keys}
        result[tag] = evaluate_panel(
            target, panel, ids, daily=tag == "principal" and not raw
        )
        if tag == "principal":
            result["simultaneous"] = evaluate_panel(
                target, panel, ids, shared=True, daily=False
            )
    return result


def summary(label):
    report = {}
    years = [
        json.loads(Path(f"{label}-{tag}.json").read_bytes())
        for tag in ("primary", "delay5", "finite")
    ]
    n = 3 if label == "coast" else 7
    for grp in ("principal", "simultaneous"):
        rows = {}
        for variant in ("weighted", "slow", "instant", "linear", "common", "regional"):
            values = [r[grp]["decisions"][variant + "_vs_control"] for r in years]
            ready = all(v["supported"] and len(v["stations"]) == n for v in values)
            rows[variant] = {
                "complete": ready,
                "passes": bool(
                    ready
                    and values[0]["gain_test"]
                    and all(v["average_error_change"]["whole"] < 0 for v in values[1:])
                ),
            }
        report[grp] = rows
    dump(label + "-decision", report)


def main():
    data = dict(np.load(ST / "inputs.npz"))
    for delay, arm in ((1, "primary"), (5, "delay5"), (1, "finite")):
        candidates = dict(np.load(ST / f"forecast-{delay}.npz"))
        for region in ("bay", "coast"):
            full = run(data, candidates, region == "coast", arm == "finite")
            dump(region + "-" + arm, full)
            metrics = full["principal"]["bands"]["whole"].get("metrics")
            if metrics:
                print(
                    region,
                    arm,
                    metrics["complete"],
                    {
                        k: round(v["equal_rmse"] * 100, 3)
                        for k, v in metrics["models"].items()
                    },
                )
    for tag in ("bay", "coast"):
        summary(tag)


def test_shared_hours():
    clean = np.ones((6, 48, 2))
    trial = clean.copy()
    trial[0, :, 0] = np.nan
    clean[1, :, 1] = np.nan
    m = {"control": trial * 2, "alternative": trial * 3}
    separate = row(clean, m, ["a", "b"], 1, 48, False, True)
    common = row(clean, m, ["a", "b"], 1, 48, True, True)
    assert separate["complete"] == [5, 5] and common["complete"] == [4, 4]
    np.testing.assert_allclose(common["metrics"]["models"]["alternative"]["rmse"], 2.0)
    np.testing.assert_allclose(common["metrics"]["models"]["control"]["omit_one"], 1.0)


if __name__ == "__main__":
    main()
