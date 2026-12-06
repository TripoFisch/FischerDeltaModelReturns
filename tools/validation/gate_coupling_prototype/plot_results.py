"""Plot the declared sensitivity controls; all inputs are retained results."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def final(root, matrix, case, owner):
    path = root / matrix / "results" / case / "results.json"
    row = json.loads(path.read_text())
    assert row["status"] == "completed"
    return row["summary"]["final_dye_kg"][owner]


def draw(root, output):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.7), layout="constrained")
    fig.suptitle("Layered strait prototype: what improves, and what remains unresolved", fontsize=16)
    ax = axes[0]
    def salt_errors(path):
        cases, _ = json.JSONDecoder().raw_decode(path.read_text().lstrip())
        return [cases[k]["final_water_salt"][1] - cases[k]["initial_water_salt"][1]
                + sum(p[3] - p[2] for p in cases[k]["integrated_port_totals"])
                for k in ("full_drain", "fan_out")]
    old = salt_errors(root / "baseline/baseline-output.txt")
    repaired = salt_errors(root / "matrix-b/candidate-baseline.txt")
    ax.bar([0, 1], old, width=.36, color="#bd493c", label="Old solver")
    ax.scatter([.38, 1.38], repaired, color="#126b64", s=70, marker="D", label="Repaired solver", zorder=3)
    ax.set_xticks([.19, 1.19], ["Full drain", "Four outflows"])
    ax.set_ylabel("Unexplained salt content (PSU m³)")
    ax.set_title("Donor-budget defect repaired", fontsize=12)
    ax.set_ylim(-3, 47)
    for x, y in enumerate(old):
        ax.text(x, y + 1, f"{y:+g}", ha="center")
    ax.legend(loc="upper left", frameon=False)
    ax = axes[1]
    values = [final(root, "matrix-c", "tide_dt15-l4-dt15", "coast"),
              final(root, "matrix-f", "tide_dx250-l4-dt15", "coast"),
              final(root, "matrix-f", "tide_dx125-l4-dt15", "coast")]
    ax.plot([500, 250, 125], values, "o-", color="#126b64", linewidth=2)
    ax.set_xticks([125, 250, 500])
    ax.set_xlim(550, 80)
    ax.set_ylim(0, 17)
    for x, y in zip([500, 250, 125], values, strict=True):
        ax.annotate(f"{y:.2f} kg", (x, y), xytext=(0, 8), textcoords="offset points", ha="center")
    ax.set_xlabel("Cell length (m); 15 s coupling, 4 layers")
    ax.set_ylabel("Dye in coastal storage after two cycles (kg)")
    ax.set_title("Strong grid sensitivity remains", fontsize=12)
    ax = axes[2]
    steps = [60, 30, 15, 7.5]
    values = [final(root, m, f"tide_dx125-l4-dt{dt}", "coast")
              for m, dt in zip(["matrix-c", "matrix-c", "matrix-f", "matrix-f"], steps, strict=True)]
    ax.plot(steps, values, "o-", color="#bd493c", label="Native Courant 0.70")
    tighter = [final(root, "matrix-g", f"tide_dx125-l4-dt{dt}", "coast") for dt in [30, 15]]
    ax.plot([30, 15], tighter, "s--", color="#126b64", label="Native Courant 0.35")
    ax.set_xticks(steps)
    ax.set_xlim(65, 2)
    ax.set_ylim(0, 9.5)
    ax.set_xlabel("Coupling step (s); 125 m cells, 4 layers")
    ax.set_ylabel("Final coastal dye inventory (kg)")
    ax.set_title("A timestep interaction is exposed", fontsize=12)
    ax.legend(frameon=False, loc="upper left")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
    fig.supxlabel("Synthetic controls, not Gate forecasts • Transport panels start with 100 kg of passive dye", fontsize=10)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extracted_evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw(args.extracted_evidence, args.output)
