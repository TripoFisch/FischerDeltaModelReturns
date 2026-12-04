"""Plot every withheld station's fixed salinity-increment attribution."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(source, output):
    data = json.loads(source.read_bytes())
    figure, axes = plt.subplots(4, 2, figsize=(13, 12), sharex=True, constrained_layout=True)
    colors = {"full": "#111111", "near_positive": "#0077bb", "near_negative": "#33bbee",
              "far_positive": "#ee7733", "far_negative": "#cc3311", "interaction": "#999999"}
    labels = {"full": "Full update", "near_positive": "Near +", "near_negative": "Near -",
              "far_positive": "Interior +", "far_negative": "Interior -", "interaction": "Interaction residual"}
    for axis, (name, station) in zip(axes.flat, data["stations"].items()):
        trace = station["hourly_trace"]
        for key, color in colors.items():
            axis.plot(np.asarray(trace["hours"]) / 24, trace[key], label=labels[key], color=color,
                      lw=1.7 if key == "full" else 1., ls="--" if key == "interaction" else "-")
        axis.axhline(0, color="#777777", lw=.5)
        axis.set_title(name, fontsize=10)
        axis.set_ylabel("EC change vs free (µS/cm)")
        axis.grid(alpha=.15)
    for axis in axes[-1]:
        axis.set_xlabel("Days after November 17, 2026 08:00 UTC")
    handles, names = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, names, loc="outside lower center", ncol=6, fontsize=9)
    figure.suptitle("How the initial EC correction travels: fixed 20 km coastal partition\n"
                    "Same own water and archived mixed-source boundaries; component branches are diagnostics", fontsize=12)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=150)
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(args.summary, args.output)
