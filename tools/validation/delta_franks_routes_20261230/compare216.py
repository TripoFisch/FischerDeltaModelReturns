"""Hold archive clocks, water, operation history and optical samples fixed."""

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
from compare import node_report
from forms import LEGACY
from grade import summary
from replay import DATES, REFERENCE, ROOT
from score_mud import archive, evaluate, optics
from transfer216 import CASES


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
    control_fields = {}
    ledger = {"original": control}
    ports = {"original": prior["flux"]}
    for name0 in ("control", *modes):
        mode = "original" if name0 == "control" else name0
        name = folder / name0 / (date + "-7")
        m = json.loads(name.with_suffix(".json").read_text())
        assert all(m[k] == control[k] for k in ("issue", "geometry", "water", "source"))
        assert m["closure"]["relative_error"] < 1.0e-7
        if mode == "original":
            if m != control:
                raise ValueError("Full control changed")
        else:
            log = json.loads((folder / name0 / (date + "-routes.json")).read_text())
            assert log["case"] == mode
            m["route"] = log
        ledger[mode] = m
        baseline = ports["original"]
        ports[mode] = node_report(folder / name0 / (date + "-node.npz"))
        q = ports[mode]["full"]["node"]
        q0 = baseline["full"]["node"]
        for port, entry in q.items():
            for field in ("enter_m3", "leave_m3", "to117_m3s", "from117_m3s"):
                if entry[field] != q0[port][field]:
                    raise ValueError("Water movement changed")
        with np.load(name.with_suffix(".npz")) as state:
            np.testing.assert_array_equal(state["times"], ticks[100:])
            assert instruments == state["sites"].tolist()
            assert np.isfinite(state["ssc"]).all() and state["ssc"].min() >= 0.0
            for i, site in enumerate(instruments):
                current = evaluate(state["ssc"][:, i].astype(float), fields[site])
                if mode == "original":
                    control_fields[site] = state["ssc"][:, i].astype(float)
                    assert current == base[site]["scores"]["original"]
                else:
                    delta = np.abs(
                        state["ssc"][:, i].astype(float) - control_fields[site]
                    )
                    paired = delta[np.isfinite(fields[site])]
                    if paired.size:
                        current["absolute_change_mg_l"] = dict(
                            zip(
                                ("median", "p95", "maximum"),
                                np.quantile(paired, [0.5, 0.95, 1.0]).tolist(),
                                strict=True,
                            )
                        )
                base[site]["scores"][mode] = current
    return {"sites": base, "ledger": ledger, "flux": ports}


def others(row):
    other = [r for n, r in row["errors"]["all"]["by_site"].items() if n != "HOL"]
    if len(other) != 4:
        raise ValueError("The comparison lacks a station")
    return {k: float(np.mean([v[k] for v in other])) for k in ("mae", "rmse")}


def grade(data):
    metrics = summary(data, CASES)
    baseline = others(metrics["original"])
    metrics["original"]["other_four"] = baseline
    for mode in CASES:
        change = {}
        for d, r in data.items():
            for site, record in r["sites"].items():
                a = record["scores"]["original"]["error"]["all"]
                b = record["scores"][mode]["error"]["all"]
                if a["n"] != b["n"]:
                    raise ValueError("Unpaired comparison")
                if a["n"]:
                    change[d + " " + site] = {
                        k: float(100.0 * (b[k] / a[k] - 1.0)) for k in ("mae", "rmse")
                    }
        row = metrics[mode]
        row["changes_percent"] = change
        row["stations_better_both"] = sum(
            max(r.values()) < 0.0 for r in change.values()
        )
        row["stations_worse_both"] = sum(min(r.values()) > 0.0 for r in change.values())
        row["other_four"] = others(row)
        row["all_errors_pass"] = row["passes_errors"] and all(
            row["other_four"][k] < v for k, v in baseline.items()
        )
    return metrics


def compare_all(runs, observations, out):
    data = {d: evaluate_date(d, runs, observations, CASES) for d in DATES}
    metrics = grade(data)
    for mode, row in metrics.items():
        h = [
            r["sites"]["HOL"]["scores"][mode]["error"]["all"]["rmse"]
            for r in data.values()
        ]
        short = [
            r["sites"]["HOL"]["scores"][mode]["blocks"]["all"]["fast_rmse"]
            for r in data.values()
        ]
        print(
            mode,
            "HOL",
            np.round(h, 5),
            "fast",
            np.round(short, 5),
            "five",
            row["errors"]["all"]["mae"],
            row["errors"]["all"]["rmse"],
            "other",
            row["other_four"],
            row.get("stations_better_both"),
            row.get("stations_worse_both"),
            row.get("passes_errors"),
            row.get("all_errors_pass"),
        )
        if mode != "original":
            print(
                "max loss",
                max(
                    (q, k, m)
                    for k, r in row["changes_percent"].items()
                    for m, q in r.items()
                ),
            )
    (out / "summary.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n"
    )
    (out / "results.json").write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    compare_all(*map(Path, sys.argv[1:4]))
