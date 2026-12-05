"""Reproduce the diagnostic figure from evidence/results.json; no model execution."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
result = json.loads((HERE / "evidence/results.json").read_text())
keys = ["seam", "uncapped", "cap_touching", "all"]
labels = ["Join cells\n43 triangles", "Uncapped shelf\n418 triangles",
          "Touches depth cap\n1,825 triangles", "Whole carrier\n2,243 triangles"]
x = np.arange(len(keys))
fig, ax = plt.subplots(figsize=(9.8, 5.2))
for index, (branch, color, label) in enumerate((
        ("raw", "#438aab", "Remapped source, before current correction"),
        ("control", "#ce7945", "Existing corrected coastal carrier"))):
    values = [1000 * result["branches"][branch]["masks"][key]["area_weighted_rms_m_s"] for key in keys]
    bars = ax.bar(x + (index - .5) * .36, values, width=.36, color=color, label=label)
    ax.bar_label(bars, fmt="%.3f", fontsize=9, padding=3)
ax.set_xticks(x, labels)
ax.set_ylabel("RMS interval continuity residual (mm/s)")
ax.set_title("Existing correction increases the nearshore continuity residual", loc="left", pad=15)
ax.legend(frameon=False, fontsize=9)
ax.set_ylim(0, 3.7)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=.18)
ax.set_axisbelow(True)
fig.text(.09, .02, "336 exact hourly budgets · area-weighted cells · projected carrier diagnostic, not measured ocean loss\n"
         "Cap-touching cells omit deeper vertical exchange. Join and uncapped masks overlap.", fontsize=9, color="#555555")
fig.tight_layout(rect=(0, .10, 1, 1))
(HERE / "figures").mkdir(exist_ok=True)
fig.savefig(HERE / "figures/continuity-comparison.png", dpi=170)
