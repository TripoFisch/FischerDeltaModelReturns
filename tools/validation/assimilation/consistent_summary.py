"""Retain all fixed consistent-initialization outcomes and regenerate comparison plots."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def station_scores(rows, names):
    result = {}
    for name in names:
        kept = [r for r in rows if r["gauge"] == name and r["group"] == "held_out"]
        result[name] = {"days": len(kept),
            "absolute_mae": mean(abs(r["assimilated"] - r["measured"]) for r in kept) if kept else None,
            "relative_mae": mean(abs(r["assimilated"] - r["measured"]) / r["measured"]
                                 for r in kept if r["measured"] > 0) if kept else None}
    return result


def contrast(old, new):
    return {metric: {"reference": old[metric], "candidate": new[metric],
                     "percent_error_change": 100 * (new[metric] / old[metric] - 1) if old[metric] else None}
            for metric in ("absolute_mae", "relative_mae")}


def compact(directory, destination):
    plan_path = Path(__file__).with_name("consistent_plan.json")
    plan = json.loads(plan_path.read_bytes())
    suite = json.loads((directory / "suite-receipt.json").read_bytes())
    events = []
    for event, receipt in zip(plan["events"], suite["events"], strict=True):
        if event["name"] != receipt["name"]:
            raise ValueError("suite event order differs from plan")
        path = directory / (event["name"] + ".json")
        if not path.exists():
            events.append({"event": event, "interpretable": False, "receipt": receipt,
                           "failure_log": (directory / (event["name"] + ".log")).read_text(encoding="utf-8")})
            continue
        raw = json.loads(path.read_bytes())
        if raw["plan_sha256"] != digest(plan_path) or raw["trace_sha256"] != digest(path.with_suffix(".npz")):
            raise ValueError("plan or trace hash differs")
        branches = {}
        for name, branch in raw["branches"].items():
            branches[name] = {**{k: v for k, v in branch.items() if k not in ("rows", "decomposition")},
                "held_out_rows": [r for r in branch["rows"] if r["group"] == "held_out"],
                "station_daily_scores": station_scores(branch["rows"], plan["held_out"])}
        references = {name: {"aggregate": branch["aggregate"],
                             "station_daily_scores": station_scores(branch["rows"], plan["held_out"])}
                      for name, branch in raw["references"].items()}
        scores = {name: branch["aggregate"]["assimilated"] for name, branch in {**references, **branches}.items()}
        comparisons = {name: contrast(scores[old], scores[new]) for name, old, new in (
            ("full_warmup_vs_late_conversion_free", "kappa_free", "consistent_free"),
            ("analysis_on_full_warmup", "consistent_free", "consistent_once"),
            ("consistent_vs_original_ec_initialized", "ec_once", "consistent_once"),
            ("consistent_vs_late_conversion_initialized", "kappa_once", "consistent_once"))}
        events.append({**{k: v for k, v in raw.items() if k not in ("branches", "references")},
                       "interpretable": receipt["interpretable"], "physical_gates": receipt["physical_gate"],
                       "branches": branches, "references": references, "contrasts": comparisons,
                       "raw_result_sha256": digest(path)})
    result = {"schema": 1, "plan": plan, "plan_sha256": digest(plan_path), "events": events,
              "summarizer_sha256": digest(Path(__file__)),
              "interpretation": "All four events reused. Full kappa warmup uses archived HYDRO then seven days of own water. Analysis is causal EC-coordinate heuristic OI, not a kappa-noise likelihood. All harms and physical failures retained; no production change."}
    destination.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def plot(results, output):
    import matplotlib.pyplot as plt
    import numpy as np
    data = json.loads(results.read_bytes())
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8), constrained_layout=True)
    styles = [("ec", "Original EC", "#777777"), ("kappa", "κ converted at origin", "#d98b23"),
              ("consistent", "κ through warmup", "#337ca0")]
    labels = [e["event"]["name"].replace("storm_", "").replace("reserved_", "") for e in data["events"]]
    for row, treatment in enumerate(("free", "once")):
        for col, metric in enumerate(("absolute_mae", "relative_mae")):
            ax = axes[row, col]
            for index, (prefix, label, color) in enumerate(styles):
                values = []
                for event in data["events"]:
                    if not event["interpretable"]:
                        values.append(np.nan)
                        continue
                    branch = {**event["references"], **event["branches"]}[prefix + "_" + treatment]
                    values.append(branch["aggregate"]["assimilated"][metric] * (100 if col else 1))
                ax.bar(np.arange(len(labels)) + (index - 1) * .24, values, width=.23, label=label, color=color)
            ax.set_xticks(np.arange(len(labels)), labels)
            ax.set_ylabel("Daily EC MAE (µS/cm)" if col == 0 else "Daily relative EC MAE (%)")
            ax.set_title("Free origin state" if row == 0 else "Once initialized at origin")
            ax.grid(axis="y", alpha=.2)
            ax.set_axisbelow(True)
            ax.set_ylim(bottom=0)
    axes[0, 0].legend(fontsize=9)
    fig.suptitle("Consistent constituent warmup and EC-observation initialization\n"
                 "Eight fixed withheld stations; all four windows reused; conditional historical boundaries", fontsize=14)
    fig.savefig(output, dpi=180, metadata={"Description": "Generated only from " + results.name})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--results", type=Path, default=Path(__file__).with_name("consistent_results.json"))
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    if args.directory:
        compact(args.directory, args.results)
    if args.figure:
        plot(args.results, args.figure)
