"""Pair activated beds with the same frozen optical checks and audit node 102."""

import itertools
import json
import sys
import tomllib
from pathlib import Path

import numpy as np
from node import PORTS
from paths import BRANCH, LEGACY
from replay import DATES, REFERENCE, ROOT
from score_mud import archive, evaluate, optics


def attribution(errors):
    """All six orders of putting back the three sources. Keys are activation bits."""
    effects = np.zeros((6, 3))
    for row, order in enumerate(itertools.permutations(range(3))):
        active = 0
        for i in order:
            after = active | (1 << i)
            effects[row, i] = errors[after] - errors[active]
            active = after
    np.testing.assert_allclose(effects.sum(axis=1), errors[7] - errors[0], atol=1e-8)
    return {
        str(n): {
            "average": effects[:, i].mean(),
            "minimum": effects[:, i].min(),
            "maximum": effects[:, i].max(),
            "last": errors[7] - errors[7 ^ (1 << i)],
        }
        for i, n in enumerate(BRANCH)
    }


def ratio(x, y):
    return x / y if y > 0 else None


def signed(row, seconds):
    enter, leave, load, outload = row[:4]
    return {
        "enter_m3": enter,
        "leave_m3": leave,
        "enter_kg": load,
        "leave_kg": outload,
        "net_m3s": (enter - leave) / seconds,
        "net_kg": load - outload,
        "in_mg_l": ratio(load * 1000, enter),
        "out_mg_l": ratio(outload * 1000, leave),
    }


def routed(row, seconds, gross, load):
    fwd, kg, back, rkg = row[4:]
    return {
        **signed(row, seconds),
        "to117_m3s": fwd / seconds,
        "to117_kg": kg,
        "from117_m3s": back / seconds,
        "from117_kg": rkg,
        "net_to117_m3s": (fwd - back) / seconds,
        "net_to117_kg": kg - rkg,
        "volume_share": ratio(fwd, gross),
        "mass_share": ratio(kg, load),
        "to117_mg_l": ratio(1000.0 * kg, fwd),
    }


def node_report(path, removed=None):
    a = np.load(path)
    t = a["t"]
    assert np.all(np.diff(t) == 300)
    mouths = a["mouth"]
    pool = a["pool"]
    nodes = a["nodes"].tolist()
    i = nodes.index(102)
    np.testing.assert_allclose(
        mouths[:, 4, :4], pool[:, i, [1, 0, 3, 2]], rtol=1e-10, atol=1.0e-8
    )
    # At the junction in and out are balanced to the water solver's precision.
    totals = mouths.sum(axis=1)
    delta = totals[:, [0, 2]] - totals[:, [1, 3]]
    raw = pool.sum(axis=1)
    inventory = a["stock"].copy()
    # step() snapshots are before settling. Move them to the end and close
    # the post-settling budget with the separately retained mass.
    if removed is None:
        removed = np.zeros(len(t))
    inventory[1:, 1] -= removed
    reservoir_error = np.diff(inventory, axis=0) - raw[:, [0, 2]] + raw[:, [1, 3]]
    reservoir_error[:, 1] += removed
    result = {
        "records": len(t),
        "max_inflow_mismatch": a["peaks"].tolist(),
        "node_peak_m3_kg": np.abs(delta).max(axis=0).tolist(),
        "node_cumulative_m3_kg": delta.sum(axis=0).tolist(),
        "node_relative_l1": (
            np.abs(delta).sum(axis=0) / totals[:, [0, 2]].sum(axis=0)
        ).tolist(),
        "pool_initial_m3_kg": inventory[0].tolist(),
        "pool_final_m3_kg": inventory[-1].tolist(),
        "pool_net_mismatch_m3_kg": reservoir_error.sum(axis=0).tolist(),
        "pool_peak_mismatch_m3_kg": np.abs(reservoir_error).max(axis=0).tolist(),
        "pool_relative_l1": (
            np.abs(reservoir_error).sum(axis=0) / raw[:, [0, 2]].sum(axis=0)
        ).tolist(),
    }
    for name, idx in {
        "full": slice(None),
        "early": slice(0, 2016),
        "late": slice(2016, None),
    }.items():
        secs = len(t[idx]) * 300
        p = mouths[idx].sum(axis=0)
        target = p[0, [1, 3]]
        np.testing.assert_allclose(p[:, [4, 5]].sum(axis=0), target, rtol=1e-10)
        result[name] = {
            "node": {
                k: routed(v, secs, *target) for k, v in zip(PORTS, p, strict=True)
            },
            "reservoir": {
                str(k): signed(v, secs)
                for k, v in zip(nodes + ["other"], pool[idx].sum(axis=0), strict=True)
            },
        }
    return result


def evaluate_date(folder, raw, date):
    ref = json.loads(REFERENCE.read_bytes())
    earlier = json.loads(LEGACY.read_bytes())[date]
    issue = ref["inputs"][date]["issue"]
    ticks = np.arange(issue - 99 * 900, ref["inputs"][date]["last"] + 1, 900)
    records = archive(raw, date, ref)
    specs = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    concentrations = {}
    runs = {}
    for i in range(1, 8):
        path = folder / (date + "-" + str(i))
        a = np.load(path.with_suffix(".npz"))
        runs[i] = json.loads(path.with_suffix(".json").read_bytes())
        r = runs[i]
        assert (
            r["issue"] == earlier["ledger"]["both"]["issue"]
            and r["closure"]["relative_error"] < 1e-7
        )
        assert r["source"] == ref["inputs"][date]["input_sha256"]
        assert r["water"] == ref["inputs"][date]["water_sha256"]
        np.testing.assert_array_equal(a["times"], ticks[100:])
        assert [s["site"] for s in specs] == a["sites"].tolist()
        concentrations[i] = a["ssc"].astype(float)
    runs[0] = earlier["ledger"]["omit_end_alone"]
    assert runs[7]["channel_hash"] == earlier["ledger"]["both"]["channel_hash"]
    assert runs[0]["issue"] == runs[7]["issue"]
    stations = {}
    for j, spec in enumerate(specs):
        site = spec["site"]
        obs, details = optics(spec, records, ticks)
        old = earlier["sites"][site]
        assert details == old["observations"]
        scores = {i: evaluate(y[:, j], obs) for i, y in concentrations.items()}
        scores[0] = old["scores"]["omit_end_alone"]
        assert scores[7] == old["scores"]["both"]
        row = {"observations": details, "scores": scores}
        if "hold" in old["scores"]:
            row["hold"] = old["scores"]["hold"]
        if scores[7]["error"]["all"]["n"]:
            row["attribution"] = {
                "full_sse": attribution(
                    {
                        i: v["error"]["all"]["rmse"] ** 2 * details["measured"]
                        for i, v in scores.items()
                    }
                )
            }
            for part in scores[7]["blocks"]:
                row["attribution"][part] = attribution(
                    {i: v["blocks"][part]["fast_sse"] for i, v in scores.items()}
                )
        stations[site] = row
    return {
        "sites": stations,
        "runs": runs,
        "flux": node_report(folder / (date + "-node.npz")),
    }


def collect(data):
    rows = {}
    for i in range(8):
        grouped = {}
        worse = []
        for part in ("all", "early", "late"):
            by_site = {}
            for site in data[DATES[0]]["sites"]:
                station = [d["sites"][site] for d in data.values()]

                def mean(metric, stations=station, i=i, part=part):
                    a = [u["scores"][i]["error"][part] for u in stations]
                    a = [v[metric] for v in a if v["n"]]
                    return np.mean(a) if a else None

                if mean("mae") is not None:
                    by_site[site] = {m: mean(m) for m in ("mae", "rmse")}
                if part == "all":
                    for date, u in zip(DATES, station, strict=True):
                        b = u["scores"][7]["error"]["all"]
                        c = u["scores"][i]["error"]["all"]
                        if b["n"] and any(c[m] > 1.01 * b[m] for m in ("mae", "rmse")):
                            worse.append(date + " " + site)
            grouped[part] = {
                "by_site": by_site,
                **{
                    m: np.mean([s[m] for s in by_site.values()])
                    for m in ("mae", "rmse")
                },
            }
        rows[i] = {"grouped": grouped, "losses": worse}
    leads = {}
    for i, n in enumerate(BRANCH):
        solo = 7 ^ (1 << i)
        passes = []
        for date, d in data.items():
            a = d["sites"]["HOL"]
            eff = a["attribution"]["all"][str(n)]
            b = a["scores"][7]["error"]["all"]
            c = a["scores"][solo]["error"]["all"]
            if (
                eff["average"] > 0
                and eff["last"] > 0
                and all(c[m] < b[m] for m in ("mae", "rmse"))
            ):
                passes.append(date)
        leads[str(n)] = {"days": passes, "lead": len(passes) == 3}
    return {"comparisons": rows, "lead": leads}


def show(data, summary):
    for d, r in data.items():
        h = r["sites"]["HOL"]
        print(
            d, "balances", r["flux"]["node_relative_l1"], r["flux"]["pool_relative_l1"]
        )
        for key, row in r["flux"]["full"]["node"].items():
            print(
                key,
                *[
                    f"{(row[k] or 0):.4f}"
                    for k in (
                        "net_m3s",
                        "net_kg",
                        "to117_m3s",
                        "to117_kg",
                        "net_to117_kg",
                        "to117_mg_l",
                        "volume_share",
                        "mass_share",
                    )
                ],
            )
        for k, m in h["attribution"]["all"].items():
            print(k, *[round(float(x), 1) for x in m.values()])
        for i in (7, 6, 5, 3, 0):
            a = h["scores"][i]
            print(
                i,
                *[
                    round(float(x), 3)
                    for x in (
                        a["error"]["all"]["mae"],
                        a["error"]["all"]["rmse"],
                        a["blocks"]["all"]["fast_rmse"],
                        a["tide"]["amplitude"],
                        a["tide"]["delay_minutes"] or 0,
                    )
                ],
            )
    for i in (7, 6, 5, 3, 0):
        v = summary["comparisons"][i]
        print(i, v["losses"], v["grouped"]["all"]["mae"], v["grouped"]["all"]["rmse"])
    print(summary["lead"])


if __name__ == "__main__":
    root, observations, target = map(Path, sys.argv[1:])
    study = {d: evaluate_date(root, observations, d) for d in DATES}
    summary = collect(study)
    (target / "results.json").write_text(
        json.dumps(study, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (target / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    show(study, summary)
