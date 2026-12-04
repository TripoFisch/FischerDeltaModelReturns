"""Regenerate the conditional salinity figure from committed station-day results.

Requires matplotlib and its numpy dependency; no native solver or raw archive.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from statistics import mean
import tempfile


def draw(source: Path, output: Path, *, svg: Path | None = None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    cases = json.loads(source.read_text())["events"]
    labels = []
    for case in cases:
        date = datetime.fromtimestamp(case["origin"], timezone.utc)
        labels.append(f"{date:%b} {date.day}")
    colors = ["#146a8c", "#b87620", "#6b4fa0"]
    if len(cases) != 3:
        raise ValueError("this registered figure expects the three prespecified windows")
    names = cases[0]["configured_held_out"]
    short = {
        "Old R at Bacon Island": "Old River / Bacon Island",
        "Middle R at Middle River": "Middle River",
        "San Joaquin R at Prisoners Point": "Prisoners Point",
        "Sacramento R at Port Chicago": "Port Chicago",
        "Sacramento R at Collinsville": "Collinsville",
        "Sacramento R at Emmaton": "Emmaton",
        "San Joaquin R at Antioch": "Antioch",
        "San Joaquin R at Jersey Point": "Jersey Point",
    }
    fig, (left, right) = plt.subplots(1, 2, figsize=(13.5, 5.8),
                                      gridspec_kw={"width_ratios": [1.15, 1]})
    fig.suptitle("Conditional 14-day salinity initialization tests", fontsize=17, x=.05, ha="left", y=.98)
    fig.text(.05, .92, "Observed future boundaries • three non-overlapping windows • eight fixed withheld stations",
             fontsize=11, color="#444444")
    for case, label, color in zip(cases, labels, colors):
        if case["configured_held_out"] != names:
            raise ValueError("withheld stations differ between cases")
        rows = case["held_out_rows"]
        if {(r["gauge"], r["lead_day"]) for r in rows} != {(n, d) for n in names for d in range(14)} or len(rows) != 112:
            raise ValueError("expected 112 unique withheld station-day rows")
        # Match the original summarise() rounding, without importing the solver.
        relative = {key: [round(mean(abs(r[key] - r["measured"]) / r["measured"]
                                    for r in rows if r["lead_day"] == day and r["measured"] > 0), 4) * 100
                          for day in range(14)] for key in ("free", "assimilated")}
        left.plot(range(1, 15), relative["free"], "--", color=color, alpha=.65)
        left.plot(range(1, 15), relative["assimilated"], color=color, lw=2, label=label)
    left.set(xlabel="Lead day", ylabel="Mean absolute relative error of daily-mean EC (%)", xlim=(1, 14))
    left.set_xticks([1, 3, 5, 7, 10, 14])
    left.grid(alpha=.2)
    left.legend(title="Solid: initialized\nDashed: free", frameon=False)
    left.spines[["top", "right"]].set_visible(False)
    matrix = np.array([[100 * (1 - case["stations"][name]["assimilated_mae"] /
                                  case["stations"][name]["free_mae"]) for case in cases] for name in names])
    limit = max(100, np.ceil(np.max(abs(matrix)) / 10) * 10)
    im = right.imshow(matrix, cmap="RdBu", vmin=-limit, vmax=limit, aspect="auto")
    right.set_xticks(range(3), labels)
    right.set_yticks(range(len(names)), [short.get(name, name) for name in names])
    right.set_title("Station MAE reduction over all 14 days", fontsize=12)
    for i in range(len(names)):
        for j in range(3):
            right.text(j, i, f"{matrix[i, j]:+.0f}%", ha="center", va="center",
                       color="white" if abs(matrix[i, j]) > limit * .55 else "#222222", fontsize=11)
    bar = fig.colorbar(im, ax=right, fraction=.046, pad=.03)
    bar.set_label("Positive = lower error; negative = worse")
    fig.text(.05, .025,
             "One analysis at the origin; identical own-solver water in each pair. These tests do not score as-issued forcing uncertainty.",
             fontsize=10, color="#444444")
    fig.subplots_adjust(left=.07, right=.95, bottom=.16, top=.83, wspace=.60)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, facecolor="white")
    if svg is not None:
        svg.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(svg, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=here / "conditional-event-results.json")
    parser.add_argument("--output", type=Path,
                        default=here.parents[2] / "docs/quality/salinity-conditional-20261204.png")
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="fdmr-salinity-plot-") as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        draw(args.input, args.output, svg=args.svg)
    print(args.output.resolve())
