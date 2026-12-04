"""Compact the complete fixed-window comparisons and regenerate their figure."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compact(directory, output):
    plan_path = Path(__file__).with_name("transport_followup_plan.json")
    plan = json.loads(plan_path.read_bytes())
    events = []
    for event in plan["events"]:
        path = directory / (event["name"] + ".json")
        raw = json.loads(path.read_bytes())
        if raw["plan_sha256"] != digest(plan_path) or raw["trace_sha256"] != digest(path.with_suffix(".npz")):
            raise ValueError("plan or raw trace hash differs")
        branches = {}
        for name, branch in raw["branches"].items():
            held = [r for r in branch["rows"] if r["group"] == "held_out"]
            kept = {k: v for k, v in branch.items() if k not in ("rows", "decomposition")}
            kept["held_out_rows"] = held
            kept["station_daily_scores"] = {station: {
                "days": sum(r["gauge"] == station for r in held),
                "absolute_mae": mean(abs(r["assimilated"] - r["measured"]) for r in held if r["gauge"] == station),
                "relative_mae": mean(abs(r["assimilated"] - r["measured"]) / r["measured"]
                                     for r in held if r["gauge"] == station and r["measured"] > 0)}
                for station in plan["held_out"]}
            branches[name] = kept
        events.append({**{k: v for k, v in raw.items() if k != "branches"}, "branches": branches,
                       "raw_result_sha256": digest(path)})
    result = {"schema": 1, "plan": plan, "plan_sha256": digest(plan_path), "events": events,
              "summarizer_sha256": digest(Path(__file__)),
              "interpretation": "Post-origin constituent attribution with identical original EC origin states and water. Kappa is an empirical conservative conductance proxy, not kg salt. Reused events and legacy overlap are disclosed. No production promotion or full consistently initialized kappa forecast is established."}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def plot(result_path, output):
    import matplotlib.pyplot as plt
    import numpy as np
    result = json.loads(result_path.read_bytes())
    names = result["plan"]["held_out"]
    short = ["Bacon Island", "Middle River", "Prisoners Pt", "Port Chicago", "Collinsville", "Emmaton", "Antioch", "Jersey Pt"]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
    colors = {"free": "#337ca0", "once": "#d98b23"}
    extent = 5.
    for ax, event in zip(axes.flat, result["events"]):
        branches = event["branches"]
        for label, shift in (("free", -.18), ("once", .18)):
            original = branches["ec_" + label]["station_daily_scores"]
            changed = branches["kappa_" + label]["station_daily_scores"]
            pct = [100 * (changed[n]["absolute_mae"] / original[n]["absolute_mae"] - 1) for n in names]
            extent = max(extent, max(abs(v) for v in pct))
            ax.barh(np.arange(len(names)) + shift, pct, height=.34, color=colors[label], label=label)
        ax.set_yticks(np.arange(len(names)), short)
        ax.invert_yaxis()
        ax.axvline(0, color="#333333", lw=.8)
        ax.grid(axis="x", alpha=.2)
        ax.set_axisbelow(True)
        ax.set_title(event["event"]["name"].replace("_", " "))
        ax.set_xlabel("Change in matched daily EC MAE (%) — negative improves")
    for ax in axes.flat:
        ax.set_xlim(-extent * 1.08, extent * 1.08)
    axes[0, 0].legend(title="Origin state", loc="best")
    fig.suptitle("Conservative conductance transport: all eight withheld stations\n"
                 "Same water and original EC origin state; fixed chemistry conversion; conditional archive replay", fontsize=14)
    fig.savefig(output, dpi=180, metadata={"Description": "Generated only from " + result_path.name})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--results", type=Path, default=Path(__file__).with_name("transport_followup_results.json"))
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    if args.directory:
        compact(args.directory, args.results)
    if args.figure:
        plot(args.results, args.figure)
