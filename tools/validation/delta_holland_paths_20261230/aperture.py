"""Measure bed exposure with the same water, then account for the pool sink."""

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
from compare import node_report
from paths import SITES
from replay import DATES, REFERENCE, ROOT
from score_mud import archive, evaluate, optics


def one(folder, orig, date, baseline, treatment):
    activation = "5" if treatment == "joint" else "7"
    d = baseline[date]
    result = {}
    for kind in ("audit", treatment):
        f = folder / kind
        a = np.load(f / (date + "-exchange.npz"))
        setting = "7" if kind == "audit" else activation
        r = json.loads((f / (date + "-" + setting + ".json")).read_bytes())
        assert (
            r["issue"] == d["runs"]["7"]["issue"]
            and r["closure"]["relative_error"] < 1e-7
        )
        row = {
            "ledger": r,
            "tau_pa": float(a["tau"]),
            "speed_mps": float(a["speed"]),
            "channels": {},
        }
        observed = a["observed"]
        assert observed[:, :, 5].min() >= -1e-8
        for i, n in enumerate(SITES):
            active, spent, peak, eroded, shear, deposit = observed[:, i].T
            # The exposure hook sees the request before the erosion veto.
            # Reverse its pre-veto contribution to both gross terms on 121.
            if n == 121 and kind == "joint":
                deposit = deposit - eroded
                eroded = np.zeros_like(eroded)
                assert deposit.min() >= -1.0e-8
            mismatch = deposit.sum() - eroded.sum() - r["stock_kg"]["net_gain"][i]
            assert abs(mismatch) < 1.0e-5
            row["channels"][n] = {
                "mean_shear_pa": shear.mean(),
                "peak_shear_pa": peak.max(),
                "fraction_active": active.mean(),
                "active_depleted": spent.mean() / active.mean()
                if active.mean() and not (n == 121 and kind == "joint")
                else None,
                "eroded_kg": eroded.sum(),
                "settled_kg": deposit.sum(),
                "closure_kg": mismatch,
            }
        row["flux"] = node_report(f / (date + "-node.npz"), a["kg"])
        if kind == "audit":
            assert row["flux"] == d["flux"]
        result["audit" if kind == "audit" else "treatment"] = row
    records = json.loads(REFERENCE.read_bytes())
    rows = archive(orig, date, records)
    t = records["inputs"][date]
    ticks = np.arange(t["issue"] - 99 * 900, t["last"] + 1, 900)
    sites = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    trap = np.load(folder / treatment / (date + "-" + activation + ".npz"))
    np.testing.assert_array_equal(trap["times"], ticks[100:])
    assert trap["sites"].tolist() == [s["site"] for s in sites]
    result["sites"] = {}
    for i, s in enumerate(sites):
        obs, meta = optics(s, rows, ticks)
        assert meta == d["sites"][s["site"]]["observations"]
        result["sites"][s["site"]] = evaluate(trap["ssc"][:, i].astype(float), obs)
    return result


def calculate(folder, orig, dest, treatment):
    base = json.loads((dest / "results.json").read_bytes())
    rows = {d: one(folder, orig, d, base, treatment) for d in DATES}
    for date, d in rows.items():
        print(date)
        for name in ("audit", "treatment"):
            p = d[name]
            print(
                name,
                "stored",
                round(p["ledger"]["closure"]["pool_retained_kg"]),
                p["flux"]["pool_relative_l1"],
            )
            print(
                "openings period net tonnes",
                {
                    s: round(v["net_kg"] / 1000.0, 2)
                    for s, v in p["flux"]["full"]["reservoir"].items()
                },
            )
            print(
                "loads toward Holland tonnes",
                {
                    s: round(v["to117_kg"] / 1000.0, 1)
                    for s, v in p["flux"]["full"]["node"].items()
                },
            )
            if name == "audit":
                for n, r in p["channels"].items():
                    print(n, *[round(float(v or 0.0), 4) for v in r.values()])
        print(
            "site",
            *[
                str(k)
                + " "
                + str(
                    (
                        round(m["error"]["all"]["mae"], 3),
                        round(m["error"]["all"]["rmse"], 3),
                    )
                )
                for k, m in d["sites"].items()
                if m["error"]["all"]["n"]
            ],
        )
    summary = {}
    for part in ("all", "early", "late"):
        means = {}
        for site in rows[DATES[0]]["sites"]:
            e = [d["sites"][site]["error"][part] for d in rows.values()]
            valid = [r for r in e if r["n"]]
            if valid:
                means[site] = {
                    key: np.mean([v[key] for v in valid]) for key in ("mae", "rmse")
                }
        summary[part] = {
            "by_site": means,
            **{k: np.mean([v[k] for v in means.values()]) for k in ("mae", "rmse")},
        }
    losses = []
    for date, d in rows.items():
        for k, m in d["sites"].items():
            b = base[date]["sites"][k]["scores"]["7"]["error"]["all"]
            if b["n"] and any(
                m["error"]["all"][metric] > 1.01 * b[metric]
                for metric in ("mae", "rmse")
            ):
                losses.append(date + " " + k)
    print("pool", summary["all"]["mae"], summary["all"]["rmse"], losses)
    (dest / ("pool.json" if treatment == "trap" else "joint.json")).write_text(
        json.dumps(
            {"dates": rows, "averages": summary, "regressions": losses},
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )


def main(root, orig, dest):
    for treatment in ("trap", "joint"):
        calculate(root, orig, dest, treatment)
    left = json.loads((dest / "pool.json").read_bytes())["dates"]
    right = json.loads((dest / "joint.json").read_bytes())["dates"]
    base = json.loads((dest / "results.json").read_bytes())
    result = {}
    for date in DATES:
        sites = {}
        for key, s in base[date]["sites"].items():
            a, b, c, d = (
                s["scores"]["7"],
                s["scores"]["5"],
                left[date]["sites"][key],
                right[date]["sites"][key],
            )
            pair = {}
            for part in a["blocks"]:
                y, z, w, v = [m["blocks"][part]["fast_sse"] for m in (a, b, c, d)]
                pair[part] = {
                    "original": y,
                    "without_121": z,
                    "stored": w,
                    "both": v,
                    "121_effect_alone": y - z,
                    "121_effect_after_trapping": w - v,
                    "overlap": y - z - w + v,
                }
            sites[key] = pair
        result[date] = sites
    (dest / "overlap.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
