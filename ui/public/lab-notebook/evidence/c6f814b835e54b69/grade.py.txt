"""Hold archive clocks, water, operation history and optical samples fixed."""

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
from compare import node_report
from forms import LEGACY
from mud import SCENARIOS
from replay import DATES, REFERENCE, ROOT
from score_mud import HALVES, archive, evaluate, optics
from separate import SINGLE
from stage import MOVING


def contributions(values):
    original, first, second, both = (
        values[n] for n in ("original", "only_121", "only_264", "split")
    )
    e1 = 0.5 * ((original - first) + (second - both))
    e2 = 0.5 * ((original - second) + (first - both))
    if not np.isclose(original - both, e1 + e2):
        raise ValueError("Unclosed attribution")
    return {
        "121": e1,
        "264": e2,
        "joint_decrease": original - both,
        "overlap": original + both - first - second,
    }


def paired(stations):
    return {
        part: contributions(
            {k: y["blocks"][part]["fast_sse"] for k, y in stations.items()}
        )
        for part in stations["original"]["blocks"]
    }


def evaluate_date(date, folder, observations, modes):
    ref = json.loads(REFERENCE.read_bytes())
    prior = json.loads(LEGACY.read_bytes())[date]
    control = prior["runs"]["7"]
    ticks = np.arange(
        ref["inputs"][date]["issue"] - 99 * 900, ref["inputs"][date]["last"] + 1, 900
    )
    rows = archive(observations, date, ref)
    specs = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    instruments = [s["site"] for s in specs]
    base = {}
    fields = {}
    for s in specs:
        site = s["site"]
        y, meta = optics(s, rows, ticks)
        old = prior["sites"][site]
        if meta != old["observations"]:
            raise ValueError("Observations changed")
        base[site] = {"observations": meta, "scores": {"original": old["scores"]["7"]}}
        if meta["hold_value"] is not None:
            base[site]["hold"] = old["hold"]
        fields[site] = y
    ledger = {"original": control}
    ports = {"original": prior["flux"]}
    for mode in modes:
        name = folder / mode / (date + "-7")
        m = json.loads(name.with_suffix(".json").read_text())
        assert all(m[k] == control[k] for k in ("issue", "geometry", "water", "source"))
        assert m["closure"]["relative_error"] < 1.0e-7
        assert m["closure"]["shelf"]["test"] == mode
        ledger[mode] = m
        ports[mode] = node_report(folder / mode / (date + "-node.npz"))
        q = ports[mode]["full"]["node"]
        q0 = ports["original"]["full"]["node"]
        for port, entry in q.items():
            for field in ("enter_m3", "leave_m3", "to117_m3s", "from117_m3s"):
                if entry[field] != q0[port][field]:
                    raise ValueError("Water movement changed")
        with np.load(name.with_suffix(".npz")) as state:
            np.testing.assert_array_equal(state["times"], ticks[100:])
            assert instruments == state["sites"].tolist()
            for i, site in enumerate(instruments):
                current = evaluate(state["ssc"][:, i].astype(float), fields[site])
                base[site]["scores"][mode] = current
                if mode == "uniform":
                    for part in HALVES:
                        now = current["error"][part]
                        before = base[site]["scores"]["original"]["error"][part]
                        assert now["n"] == before["n"]
                        if now["n"]:
                            for key in ("mae", "rmse", "bias"):
                                np.testing.assert_allclose(
                                    now[key], before[key], atol=1e-6, rtol=1e-7
                                )
    if set(SINGLE).issubset(modes):
        for key, row in base.items():
            row["attribution"] = paired(row["scores"])
    return {"sites": base, "ledger": ledger, "flux": ports}


def improved(v, b):
    return (
        all(v["error"]["all"][key] < b["error"]["all"][key] for key in ("mae", "rmse"))
        and v["blocks"]["all"]["fast_sse"] < b["blocks"]["all"]["fast_sse"]
    )


def summary(data, modes):
    report = {}
    for mode in ("original", *modes):
        metrics = {}
        losses = []
        lead = []
        for part in HALVES:
            by_site = {}
            for site in next(iter(data.values()))["sites"]:
                values = []
                for d, r in data.items():
                    scores = r["sites"][site]["scores"]
                    value = scores[mode]["error"][part]
                    if value["n"] == 0:
                        continue
                    if part == "all":
                        control = scores["original"]["error"][part]
                        if any(value[k] > 1.01 * control[k] for k in ("mae", "rmse")):
                            losses.append(d + " " + site)
                        if site == "HOL" and improved(scores[mode], scores["original"]):
                            lead.append(d)
                    values.append(value)
                if values:
                    by_site[site] = {
                        k: np.mean([v[k] for v in values]) for k in ("mae", "rmse")
                    }
            metrics[part] = {
                "by_site": by_site,
                **{
                    k: np.mean([v[k] for v in by_site.values()])
                    for k in ("mae", "rmse")
                },
            }
        report[mode] = {"errors": metrics, "losses": losses, "holland_all_three": lead}
    for mode in modes:
        row = report[mode]
        row["passes_errors"] = (
            len(row["holland_all_three"]) == 3
            and not row["losses"]
            and all(
                bool(row["errors"][part][k] < report["original"]["errors"][part][k])
                for k in ("mae", "rmse")
                for part in HALVES
            )
        )
    if all(m in modes for m in ("split", "higher", "exclude_pool")):
        report["split"]["passes_overall"] = report["split"]["passes_errors"] and all(
            len(report[m]["holland_all_three"]) == 3 for m in ("higher", "exclude_pool")
        )
    return report


def show(data, report):
    for date, case in data.items():
        print(date)
        h = case["sites"]["HOL"]
        for tag, r in h["scores"].items():
            e = r["error"]["all"]
            b = r["blocks"]["all"]
            x = r["tide"]
            weight = case["flux"][tag]["full"]["node"]
            print(
                tag,
                *[
                    round(float(v), 4)
                    for v in (
                        e["mean_model"],
                        e["mae"],
                        e["rmse"],
                        b["fast_rmse"],
                        x["amplitude"],
                        x["delay_minutes"] or 0,
                    )
                ],
                *[
                    round(weight[k]["to117_kg"] / 1000, 1)
                    for k in ("121", "264", "franks_tract")
                ],
            )
    for mode, test in report.items():
        print(
            mode,
            *[
                round(float(test["errors"][p][k]), 5)
                for p in HALVES
                for k in ("mae", "rmse")
            ],
            test["holland_all_three"],
            test["losses"],
        )


if __name__ == "__main__":
    root, web, out = map(Path, sys.argv[1:4])
    modes = tuple(sys.argv[4:]) or SCENARIOS + MOVING + SINGLE
    evidence = {d: evaluate_date(d, root, web, modes) for d in DATES}
    result = summary(evidence, modes)
    (out / "results.json").write_text(
        json.dumps(evidence, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (out / "summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    show(evidence, result)
