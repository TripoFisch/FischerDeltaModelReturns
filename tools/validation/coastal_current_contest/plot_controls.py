"""Render the accepted restored-radar controls on their two distinct masks."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
panels = json.loads((HERE / "evidence/results.json").read_text())["restored_provider"]["instantaneous"]
fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.4), sharey=True)
models = [("raw_surface2m", "Raw\nWCOFS", "#438aab"),
          ("control_surface2m", "Current\ncarrier", "#ce7945"),
          ("zero_current", "Zero\ncurrent", "#839488"),
          ("observed_repeat24h", "Observed\n24 h repeat", "#5e765d")]
for ax, key, title in zip(axes, ("all_models", "repeat_common"),
                         ("All-model support", "Common support with 24 h repeat")):
    panel = panels[key]["all"]["all"]
    selected = models[:3] if key == "all_models" else models
    # Never mix score values from different masks into one panel.
    values = [panel["scores"][name]["vector_rmse_mps"] for name, _, _ in selected]
    bars = ax.bar([label for _, label, _ in selected], values, color=[c for _, _, c in selected])
    ax.bar_label(bars, fmt="%.4f", fontsize=9, padding=4)
    ax.set_title(f"{title}\n{panel['pairs']:,} matched point-hours", fontsize=11, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.18)
    ax.set_axisbelow(True)
    ax.set_ylim(0, .29)
axes[0].set_ylabel("Surface-vector RMSE (m/s; lower is better)")
fig.suptitle("Restored coverage does not yet establish better coastal currents", x=.08, ha="left", fontsize=14)
fig.text(.08, .02, "Same fixed reconstruction and coordinates; different common masks in the two panels.\n"
         "Retrospective coast-owned water only. WCOFS may assimilate related radar; no independent forecast claim.", fontsize=9, color="#555555")
fig.tight_layout(rect=(0, .11, 1, .94))
(HERE / "figures").mkdir(exist_ok=True)
fig.savefig(HERE / "figures/restored-controls.png", dpi=170)
