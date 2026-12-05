"""Publication plots from retained results; no model runs or fitted thresholds.

Requires NumPy and Matplotlib (``python -m pip install numpy matplotlib``).
Supply either input independently, or both; at least one is required::

    python tools/validation/transport_review_plots.py \
        --restart-audit particle-restart-independent-audit.json \
        --coastal-comparison comparison.json --output-dir figures
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def configure_style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold", "savefig.dpi": 160})
    return ["#667584", "#cf8a28", "#187b83"]


def plot_restart(audit_path: Path, output_dir: Path):
    colors = configure_style()
    audit = json.loads(audit_path.read_bytes())
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.8), gridspec_kw={"width_ratios": [1.4, 1.25]})
    cm = next(r for r in audit["rows"] if r["reference_s"] == "3.75" and r["candidate"] == "adaptive_1cm")
    mm = next(r for r in audit["rows"] if r["reference_s"] == "3.75" and r["candidate"] == "adaptive_1mm")
    x, width = np.arange(3), 0.24
    for offset, values, color, label in zip((-1, 0, 1),
        ([r["baseline_endpoint_m"] for r in cm["windows"]], [r["candidate_endpoint_m"] for r in cm["windows"]],
         [r["candidate_endpoint_m"] for r in mm["windows"]]), colors,
        ("Legacy 60 s", "Adaptive 1 cm budget", "Adaptive 1 mm budget")):
        bars = axes[0].bar(x + offset*width, values, width, label=label, color=color)
        axes[0].bar_label(bars, labels=[f"{v:.3f}" for v in values], fontsize=8, padding=3)
    axes[0].set_xticks(x, [f"Restart at {r['restart_h']} h" for r in cm["windows"]])
    axes[0].set_ylabel("Six-hour endpoint distance (m)")
    axes[0].set_title("Against the 3.75 s numerical reference", fontsize=11)
    axes[0].set_ylim(0, 3.65)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    context = {row["arm"]: row for row in audit["fixed_step_context"]}
    arms = ("legacy60", "legacy15", "legacy7p5", "adaptive_1cm", "adaptive_1mm")
    pooled = [context[arm]["endpoint_rms_m"] for arm in arms]
    pooled_colors = [colors[0], "#9aa8b5", "#3e617b", colors[1], colors[2]]
    bars = axes[1].bar(np.arange(5), pooled, color=pooled_colors, width=0.65)
    axes[1].bar_label(bars, labels=[f"{v:.3f} m" for v in pooled], fontsize=9, padding=4)
    axes[1].set_xticks(np.arange(5), ["Legacy\n60 s", "Fixed\n15 s", "Fixed\n7.5 s", "Adaptive\n1 cm", "Adaptive\n1 mm"], fontsize=9)
    axes[1].set_title("RMS over the same three endpoints", fontsize=11)
    axes[1].set_ylim(0, 2.3)
    fig.suptitle("Fixed 7.5 s is closest to the 3.75 s reference here", x=0.06, ha="left", fontsize=14)
    fig.text(0.06, 0.025,
             "Fixed 7.5 s is closer to the 3.75 s reference here than either adaptive setting; neither fixed step is truth.\n"
             "Descriptive comparison after outcomes, using retained windows; admission gates are unchanged. Each adaptive setting worsens at 4 of 18 hourly checkpoints.",
             fontsize=8, linespacing=1.5)
    fig.tight_layout(rect=(0.02, 0.11, 1, 0.93))
    fig.savefig(output_dir / "restart-endpoints.png", facecolor="white")
    plt.close(fig)


def plot_coastal(comparison_path: Path, output_dir: Path):
    colors = configure_style()
    data = json.loads(comparison_path.read_bytes())["rows"]

    def time_of(row):
        parts = row["label"].split("_")
        return float(parts[1]) + (float(parts[2]) if len(parts) == 3 else 0)

    data.sort(key=time_of)
    x = np.arange(len(data))
    fig, ax = plt.subplots(figsize=(10.4, 4.5))
    ax.axhline(2, color="#b34448", linestyle="--", linewidth=1.2, label="Unchanged acceptance limit")
    ax.scatter(x - 0.12, [r["old_gradient_ratio"] for r in data], color=colors[0], s=40, label="Earlier P2 energy objective")
    ax.scatter(x + 0.12, [r["new_gradient_ratio"] for r in data], color=colors[1], marker="D", s=35, label="Single regularized objective")
    ax.set_xticks(x, [f"{time_of(r):g}" for r in data], rotation=45, ha="right", fontsize=8)
    ax.set_xlabel("Retained test times, hours after origin (equally spaced categories)")
    ax.set_ylabel("Maximum gradient / control maximum")
    ax.set_title("Coastal regularization moves four failures; it does not remove them", loc="left", fontsize=13)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    ax.set_ylim(0, 2.9)
    fig.text(0.08, 0.025, "8 times improve, 8 worsen. Conservation passes; the candidate is rejected. No observation or forecast-skill improvement is claimed.", fontsize=8)
    fig.tight_layout(rect=(0.02, 0.075, 1, 1))
    fig.savefig(output_dir / "gradient-comparison.png", facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restart-audit", type=Path)
    parser.add_argument("--coastal-comparison", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.restart_audit is None and args.coastal_comparison is None:
        parser.error("supply --restart-audit, --coastal-comparison, or both")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.restart_audit is not None:
        plot_restart(args.restart_audit, args.output_dir)
        print(f"Wrote {args.output_dir / 'restart-endpoints.png'}")
    if args.coastal_comparison is not None:
        plot_coastal(args.coastal_comparison, args.output_dir)
        print(f"Wrote {args.output_dir / 'gradient-comparison.png'}")


if __name__ == "__main__":
    main()
