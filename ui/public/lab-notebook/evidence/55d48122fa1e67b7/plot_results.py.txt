"""Scientific summary of the frozen complete matrix; no selection or rescoring."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def main():
    result = json.loads((ROOT / "evidence/matrix-a/comparison.json").read_text())
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    ax = axes[0, 0]
    groups = result["group_comparisons"]
    x = [r["relative_l1"]["baseline"] for r in groups]
    y = [r["relative_l1"]["candidate"] for r in groups]
    ax.scatter(x, y, s=22, alpha=.65, color="#276c9e")
    lim = max(x) * 1.05
    ax.plot([0, lim], [0, lim], color="0.5", lw=1, ls=":")
    ax.set(xlabel="Donor-cell RMS relative L1", ylabel="Limited-linear RMS relative L1",
           title="All 96 groups improve (points overlap)", xlim=(0, lim), ylim=(0, lim))
    for ax, carrier, profile in ((axes[0, 1], "constant_same", "smooth"),
                                  (axes[1, 0], "reversing_same", "hat")):
        for scheme, color in (("baseline", "#b85c1c"), ("candidate", "#276c9e")):
            for courant, linestyle in ((.002, "-"), (.2, "--")):
                cases = sorted((c for c in result[scheme]["cases"] if c["carrier"] == carrier
                                and c["target_advection_courant"] == courant), key=lambda c: c["dx_m"])
                values = [c["continuum_l1_summary"][profile + "_layer0"]["rms_over_eight_noninitial_common_times"] for c in cases]
                ax.plot([c["dx_m"] for c in cases], values, marker="o", ls=linestyle, color=color,
                        label=f"{'Donor' if scheme == 'baseline' else 'Limited'}, C={courant}")
        ax.set(xlabel="Cell length (m)", ylabel="Common-time RMS relative L1",
               title=("Constant smooth" if profile == "smooth" else "Reversing discontinuous patch") + ", layer 0",
               xticks=[125, 250, 500])
        ax.legend(fontsize=8)
    ax = axes[1, 1]
    for scheme, color in (("baseline", "#b85c1c"), ("candidate", "#276c9e")):
        cases = sorted((c for c in result[scheme]["cases"] if c["carrier"] == "reversing_same"
                        and c["target_advection_courant"] == .002), key=lambda c: c["dx_m"])
        for buffer, linestyle in (("0", "-"), ("250", "--")):
            rows = [next(r for r in c["scores"] if r["profile"] == "hat" and r["layer"] == 0 and r["time_s"] == 44712) for c in cases]
            values = np.array([r["tails"][buffer]["outside_support_mass_fraction"] for r in rows]) * 100
            ax.plot([c["dx_m"] for c in cases], values, marker="o", ls=linestyle, color=color,
                    label=f"{'Donor' if scheme == 'baseline' else 'Limited'}, +{buffer} m")
    ax.set(xlabel="Cell length (m)", ylabel="Dye outside support (%)", xticks=[125, 250, 500],
           title="After reversal: artificial spreading remains")
    ax.legend(fontsize=8)
    for ax in axes.flat:
        ax.grid(alpha=.18)
    fig.suptitle("Fixed-carrier scalar controls — no observed Gate or mixing claim", fontsize=14)
    fig.savefig(ROOT / "evidence/summary.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
