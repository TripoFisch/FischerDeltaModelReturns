"""Original charts from the reported number pairs. No scanned images."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator

INK = "#15384c"
TEAL = "#007867"
SMOKE = "#71838c"
RED = "#ab422a"
BLUE = "#3976b3"

plt.rcParams.update(
    {
        "font.size": 10,
        "text.color": INK,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.edgecolor": "#c7d3db",
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "axes.grid": True,
        "grid.color": "#e3e8ec",
        "font.family": "DejaVu Sans",
    }
)


def data(key):
    return json.loads(Path(key + ".json").read_bytes())


def finish(fig, filename, title, note, axes, loc):
    h, l = axes.get_legend_handles_labels()
    fig.suptitle(title, x=0.04, y=0.985, ha="left", fontsize=14, fontweight="bold")
    fig.legend(
        h,
        l,
        loc="upper left",
        bbox_to_anchor=(0.03, 0.916),
        frameon=False,
        ncols=loc,
        fontsize=9,
    )
    fig.text(0.04, 0.018, note, ha="left", fontsize=8.8, color=SMOKE)
    fig.tight_layout(rect=(0.018, 0.048, 0.992, 0.84))
    fig.savefig(filename, dpi=155)
    plt.close(fig)


def tank():
    pack = data("aperture")
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.1), sharey=True)
    for ax, sign in zip(axes, ("flood", "ebb"), strict=True):
        ids = [i for i, p in enumerate(pack["points"]) if p["direction"] == sign]
        x = np.array([p["area_m2"] / 1000 for p in pack["points"]])
        for label, case, color in [
            ("Fixed head", "fixed", SMOKE),
            ("Storage alone", "no_inertia", BLUE),
            ("Shaped tide and inertia", "curve_increment", TEAL),
        ]:
            idx = sorted(ids, key=lambda i: x[i])
            y = pack["responses"][case]["80000"]["points"]
            ax.plot(
                x[idx], [y[i]["ratio"] for i in idx], label=label, color=color, lw=1.8
            )
        for label, method, marker, fill in [
            ("Tank discharge", "discharge", "o", INK),
            ("Tank stage proxy", "stage_rate", "^", "white"),
        ]:
            i = [k for k in ids if pack["points"][k]["method"] == method]
            ax.scatter(
                x[i],
                [pack["points"][k]["ratio"] for k in i],
                label=label,
                marker=marker,
                s=42,
                facecolor=fill,
                edgecolor=INK,
                zorder=6,
            )
        ax.set(
            xlabel="Effective opening (1,000 m²)",
            title=sign.capitalize(),
            xlim=(11, 92),
            ylim=(0.12, 1.16),
        )
    axes[0].set_ylabel("Peak discharge / pre-project peak")
    finish(
        fig,
        "aperture.png",
        "How much tide gets through a narrowing inlet?",
        "Delft M1000 laboratory points from Z88 Fig. 4.17. Lines connect calculations at the sampled openings, each normalized at 80,000 m².",
        axes[0],
        5,
    )


def propagation():
    pack = data("europoort")["stations"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)
    labels = [
        "Hoek",
        "Maassluis",
        "Vlaardingen",
        "Rotterdam",
        "Krimpen • IJssel",
        "Krimpen • Lek",
        "Spijkenisse",
    ]
    positions = np.arange(len(labels))
    for ax, key, title in zip(
        axes,
        ("amplitude_m", "lag_degrees"),
        ("M2 amplitude (m)", "M2 phase (degrees)"),
        strict=True,
    ):
        for k, color, offset, label in [
            ("physical", TEAL, -0.09, "Estuary tank"),
            ("field", INK, 0.09, "Field sensors"),
        ]:
            x = [r[k][key]["center"] for r in pack.values()]
            e = [r[k][key]["read_plus_span"] for r in pack.values()]
            ax.errorbar(
                x,
                positions + offset,
                xerr=e,
                label=label,
                elinewidth=1.3,
                capsize=4,
                color=color,
                marker="o",
                ls="none",
                markersize=4,
            )
        ax.set_yticks(positions, labels)
        ax.set_title(title)
        ax.axhline(5.5, ls="--", color=SMOKE, lw=0.85)
    axes[0].invert_yaxis()
    finish(
        fig,
        "europoort.png",
        "The Rotterdam model captured the inland delay of the lunar tide",
        "22 June 1974, Publication 249 Fig. 8. Bars show plot-reading allowance and agency spread. Spijkenisse is on the Oude Maas.",
        axes[0],
        2,
    )


def replay():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), sharey=True)
    labels = ["Roompot inside", "Stavenisse", "Marollegat", "All three"]
    names = ["oosterschelde.roompotsluis.binnen", "stavenisse", "marollegat"]
    for ax, name, title in zip(
        axes,
        ("continuous", "pia"),
        ("10 days 17 hours of ordinary tide", "60 hours around Storm Pia"),
        strict=True,
    ):
        rows = {**data(f"control-{name}-300"), **data(f"barriers-{name}-300")}
        for j, (case, label, color) in enumerate(
            [
                ("exterior", "Copy sea level", SMOKE),
                ("current", "Current model", INK),
                ("geometry", "62 spans and beam", TEAL),
                ("unit", "Also change coefficient", RED),
            ]
        ):
            rec = rows[case]
            score = [rec["stations"][site]["paired"]["rmse"] for site in names] + [
                rec["mean_rmse"]["paired"]
            ]
            ax.barh(
                np.arange(4) + (j - 1.5) * 0.19,
                100 * np.array(score),
                height=0.162,
                color=color,
                label=label,
            )
        ax.set_yticks(np.arange(4), labels)
        ax.set_title(title)
        ax.set_xlabel("Level error (cm RMS, shorter is better)")
        ax.xaxis.set_major_locator(MultipleLocator(25))
        ax.axhline(2.5, lw=0.9, ls="--", color=SMOKE)
    axes[0].invert_yaxis()
    finish(
        fig,
        "replay.png",
        "More open water helped upriver and cost accuracy at Roompot",
        "Sturgeon with measured exterior levels. Each of the three gauges has equal weight. No interior observations drove the simulation.",
        axes[0],
        4,
    )


if __name__ == "__main__":
    tank()
    propagation()
    replay()
