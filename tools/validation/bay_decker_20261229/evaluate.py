"""Prespecified masks. Keep Emmaton's mismatched QUAL support out of win counts."""

import sys
from unittest.mock import patch

import numpy as np
import paired_review as pair
import tidal_scores as ts
from sonde import REPORT

from decker_io import DATES, EMM, FR, HOME, SCRATCH, read, save

GROUPS = {
    "pier": ("memory", "pier", "bank", "upper"),
    "marsh": ("split", "tide"),
    "pressure": ("pressure", "stable", "straight"),
    "margin": ("convey", "wet"),
    "banks": ("wideflow", "widewet", "anchored"),
    "front": ("across", "deep", "combined"),
    "position": ("upstream", "downstream"),
    "counter": ("axial", "separate", "stratified"),
}
IGNORE = ("San Joaquin R at Prisoners Point", "Sacramento R at Port Chicago")
LAYERED = {
    a for s in ("pressure", "margin", "banks", "front", "counter") for a in GROUPS[s]
}


def summary(table, arm):
    """Average errors with an equal weight for each site and issue."""
    value = [r[arm] for r in table]
    gain = np.array([r["gain"] for r in value])
    pct = np.array([r["pct"] for r in value])
    med = lambda a: float(np.median(a)) if len(a) else None
    return {
        "n": len(value),
        "wins": int((gain > 0).sum()),
        "losses": int((gain < 0).sum()),
        "stable_wins": sum(r["gain"] > 0 and r["stable"] for r in value),
        "stable_losses": sum(r["gain"] < 0 and r["stable"] for r in value),
        "typical_win_pct": med(pct[gain > 0]),
        "typical_loss_pct": med(pct[gain < 0]),
        "mean_rmse": np.mean([r["rmse"] for r in value]),
        "qual_rmse": np.mean([s["qual"]["rmse"] for s in table]),
        "hold_rmse": np.mean([s["hold"]["rmse"] for s in table]),
        "beats_hold": sum(r[arm]["rmse"] < r["hold"]["rmse"] for r in table),
    }


def competitor(arms, evidence):
    out = {}
    for band in ("whole", "week2", "five"):
        row = out[band] = {}
        for group, skip in (("seven", (EMM,)), ("five", (EMM, *IGNORE))):
            tab = [
                r
                for v in evidence["pairs"].values()
                for n, r in v[band].items()
                if n not in skip
            ]
            assert len(tab) == (21 if group == "seven" else 15)
            row[group] = {a: summary(tab, a) for a in ("prior", *arms)}
            if group == "seven":
                for a, item in row[group].items():
                    assert item["wins"] == evidence["stats"][band][a]["wins"]
    return out


def mask(t, day, h, edge):
    start = np.datetime64("2026-" + day + "T00:00:00", "s").astype(int) + 3600 * h
    return (
        (t >= start) & (t < start + 86400)
        if edge == "start"
        else (t > start) & (t <= start + 86400)
    )


def daily(arm, registered=False):
    """Report both UTC boundaries. The endpoint variant is a sensitivity only."""
    out = {}
    passed = True
    for h in (7, 8):
        for edge in ("start", "end"):
            details = {}
            for c, day, *values in REPORT:
                with np.load(SCRATCH / (c + "-" + arm + ".npz")) as f:
                    select = mask(f["t"], day, h, edge)
                    y = f["register" if registered else "logs"][select, :]
                    assert len(y) == 96
                    x = y[:, [2, 5]]
                top, low = np.array(values, dtype=float).reshape(2, 3)
                true = np.array([top[1] - low[1], np.ptp(top) - np.ptp(low)])
                pred = np.array(
                    [x[:, 0].mean() - x[:, 1].mean(), np.ptp(x[:, 0]) - np.ptp(x[:, 1])]
                )
                ratio = pred / true
                details[day] = {
                    "observed": true.tolist(),
                    "predicted": pred.tolist(),
                    "signed_ratio": ratio.tolist(),
                }
            r = np.array([s["signed_ratio"] for s in details.values()])
            good = ((r >= 0.5) & (r <= 2)).sum(0)
            out[f"{h}-{edge}"] = {
                "days": details,
                "signed": ((r > 0).sum(0)).tolist(),
                "qualifying": good.tolist(),
                "median_absolute_ratio": np.median(abs(r), axis=0).tolist(),
            }
            if edge == "start":
                passed &= bool(good.min() >= 4)
    return {"passed": passed, "boundaries": out}


def identity():
    out = {}
    for h in (7, 8):
        for edge in ("start", "end"):
            row = out[f"{h}-{edge}"] = {}
            for c, day, *raw in REPORT:
                with np.load(FR / (c + "-observed.npz")) as p:
                    ok = mask(p["t"], day, h, edge)
                    assert ok.sum() == 96
                    x = p["actual"][ok, p["names"].tolist().index(EMM)]
                r = row[day] = {
                    "n": int(np.isfinite(x).sum()),
                    "expected": len(x),
                    "upper": raw[:3],
                    "lower": raw[3:],
                }
                if r["n"] == len(x):
                    obs = np.array([x.min(), x.mean(), x.max()])
                    gap = abs(obs - np.array(raw).reshape(2, 3))
                    r.update(
                        station=obs.tolist(),
                        difference=gap.tolist(),
                        all_closer_to_upper=bool((gap[0] < gap[1]).all()),
                    )
    return out


def local(rows, support, a):
    tide = support["targets"][495]["tide"]
    changes = {}
    for band in ("whole", "week2"):
        valid = [r[band][EMM] for r in rows.values() if r[band][EMM]["eligible"]]
        changes[band] = {
            "n": len(valid),
            "wins": sum(r[a]["rmse"] < r["prior"]["rmse"] for r in valid),
            "rmse": np.median([r[a]["rmse"] for r in valid]),
            "prior": np.median([r["prior"]["rmse"] for r in valid]),
            "median_relative_rmse": np.median(
                [r[a]["rmse"] / r["prior"]["rmse"] - 1 for r in valid]
            ),
            "median_relative_mae": np.median(
                [r[a]["mae"] / r["prior"]["mae"] - 1 for r in valid]
            ),
        }
    err = {
        k: [np.median([abs(v[i][k]) for v in tide.values()]) for i in (0, 1)]
        for k in ("amplitude_error", "delay")
    }
    changes.update(tide_n=len(tide), tide=err)
    changes["passed"] = bool(
        min(changes[b]["wins"] for b in ("whole", "week2")) >= 4
        and changes["whole"]["median_relative_mae"] < 0
        and len(tide) >= 4
        and all(case[1] < case[0] for case in err.values())
    )
    return changes


def evaluate(group):
    arms = GROUPS[group]
    with (
        patch.object(pair, "HERE", SCRATCH),
        patch.object(ts, "get", pair.get),
        patch.object(ts, "TARGET", pair.TARGET),
    ):
        evidence = pair.truth(arms)
        scores, checks = pair.broad(arms)
    save(group + "-paired.json", evidence)
    save(group + "-scores.json", scores)
    save(group + "-effects.json", checks)
    comp = competitor(arms, evidence)
    save(group + "-qual.json", comp)
    if group == "pier":
        save("clocks.json", identity())
    layers = {a: daily(a) for a in arms if a in LAYERED or a == "memory"}
    if group == "pier":
        layers["register"] = daily("memory", True)
    if layers:
        save(group + "-contrast.json", layers)
    answer = {}
    memory = scores if group == "pier" else read(HOME / "pier-scores.json")
    neutral = max(read(HOME / f"{c}-partition.json")["peak_difference"] for c in DATES)
    for a in arms:
        detail = checks[a]
        gates = {"regional": detail["safe"]}
        lm = local(scores, detail, a)
        gates["emmaton"] = lm["passed"]
        gates["qual"] = all(
            both[a]["wins"] >= both["prior"]["wins"]
            and both[a]["mean_rmse"] <= both["prior"]["mean_rmse"] + 1e-10
            for b in ("five", "whole")
            for both in comp[b].values()
        )
        gates["resolvable"] = abs(lm["whole"]["prior"] - lm["whole"]["rmse"]) > neutral
        if a in layers:
            gates["vertical"] = layers[a]["passed"]
        if a in ("bank", "upper"):
            gates["vertical"] = layers["register"]["passed"]
        mem_wins = sum(
            scores[c]["whole"][EMM][a]["rmse"]
            < memory[c]["whole"][EMM]["memory"]["rmse"]
            for c in DATES
            if scores[c]["whole"][EMM]["eligible"]
        )
        if group in ("banks", "front", "counter"):
            gates["memory"] = mem_wins >= 4
        if group == "position":
            gates["candidate"] = False  # Location perturbations are sensitivities only.
        answer[a] = {
            "local": lm,
            "gates": gates,
            "survives": all(gates.values()),
            "wins_vs_memory": mem_wins,
            "seven": comp["whole"]["seven"][a],
            "five": comp["whole"]["five"][a],
            "global_changes": detail["bands"]["whole-all"],
            "excluded": detail["bands"]["whole-held"],
        }
        print(
            a,
            gates,
            lm["whole"]["wins"],
            round(lm["whole"]["median_relative_rmse"] * 100, 6),
            lm["week2"]["wins"],
            round(lm["week2"]["median_relative_rmse"] * 100, 6),
            "vs memory",
            mem_wins,
        )
    save(group + "-decisions.json", answer)


if __name__ == "__main__":
    for study in sys.argv[1:]:
        evaluate(study)
