"""Plot fixed old support beside expanded observation support; no model fitting."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NAMES = ["free", "once_initialized", "native_cadence", "persistence", "previous_24h_repeat", "preceding_25h_mean"]
LABELS = ["Free", "Once initialized", "Native cadence", "Persistence", "Previous 24-hour repeat", "Preceding 25-hour mean"]
VERSIONS = ["supplemental_preorigin_primary_s6", "original_store_capture"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--hour", choices=["09", "10", "11"], required=True)
    args = parser.parse_args()
    hour = args.hour
    source = args.package / f"evidence/results-t{hour}/plan-t05-t{hour}/comparison.json"
    data = json.loads(source.read_bytes())
    out = args.package / f"evidence/t{hour}-interpretation"
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), sharex=True, sharey=True)
    colors = ["#8fa8bf", "#174b75"]
    for ax, version, title in zip(axes, VERSIONS, ["Supplemental pre-origin baselines", "Original stored baselines — ANH only"]):
        result = data["versions"][version]
        old = result["panels"]["old_full"]["all"]
        new = result["panels"]["new_full"]["all"]
        for i, (panel, offset, label) in enumerate([(old, -0.19, "T05 original support"),
                                                   (new, 0.19, f"T{hour} available support")]):
            values = [panel["scores"][name]["mae"] for name in NAMES]
            bars = ax.barh(np.arange(6) + offset, values, height=0.34, color=colors[i], label=label)
            ax.bar_label(bars, labels=[f"{v:,.2f}" for v in values], padding=4, fontsize=8)
            for name, value in zip(NAMES, values):
                rows.append(dict(baseline_version=version, support=label, pairs=panel["pairs"], predictor=name, mae_us_cm=value))
        ax.set_title(title + f"\n{old['pairs']} initial pairs → {new['pairs']} available pairs", fontsize=11, pad=12)
        ax.set_yticks(np.arange(6), LABELS, fontsize=10)
        ax.invert_yaxis()
        ax.set_xlim(0, 1.2 * max(
            data["versions"][v]["panels"][support]["all"]["scores"][name]["mae"]
            for v in VERSIONS for support in ("old_full", "new_full") for name in NAMES))
        ax.set_xlabel("MAE (µS/cm; lower is better)")
        ax.grid(axis="x", alpha=0.2)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    # sharey means one inversion is sufficient; keep the specified top-to-bottom order.
    axes[0].set_ylim(5.6, -0.6)
    fig.suptitle("Later observations evaluate the same frozen forecasts on changing support", fontsize=14, y=0.97)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.075), ncol=2, frameon=False, fontsize=10)
    fig.text(0.5, 0.035, "Separate baseline cohorts; fixed-support, revision and loss details are retained in the companion table.\nOverlapping time series are correlated; these few hours do not establish general forecast skill.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.16, right=0.985, top=0.80, bottom=0.22, wspace=0.17)
    image = out / "fixed-and-expanded-support.png"
    fig.savefig(image, dpi=160)
    plt.close(fig)
    with (out / "fixed-and-expanded-support.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    details = {version: {key: value for key, value in data["versions"][version].items() if key != "cells"} for version in VERSIONS}
    (out / "support-and-revision-panels.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    trace_path = args.frozen / "prospective-results-s5/retrospective.npz"
    complete = json.loads((args.package / f"evidence/inputs/20261206T{hour}/complete.json").read_bytes())
    support_path = args.package / f"evidence/inputs/20261206T{hour}" / complete["attempt"] / "support.npz"
    assert sha(trace_path) == data["prediction_sha256"]
    with np.load(trace_path, allow_pickle=False) as archive:
        arrays = {name: archive[name] for name in NAMES[:3]}
    with np.load(support_path, allow_pickle=False) as archive:
        masks = {version: archive[version] for version in VERSIONS}
    witness = {"classification": "Read-only frozen-array identity witness, not a new forecast or fit",
               "array_identities": {name: {"shape": list(value.shape), "dtype": str(value.dtype),
                                            "sha256_c_order": hashlib.sha256(value.tobytes(order="C")).hexdigest()}
                                     for name, value in arrays.items()}, "native_minus_free": {}}
    difference = arrays["native_cadence"] - arrays["free"]
    for name, mask in [("complete_frozen_array", np.isfinite(difference)), *masks.items()]:
        values = difference[mask]
        witness["native_minus_free"][name] = {"cells": int(len(values)), "exact_equal_cells": int(np.count_nonzero(values == 0)),
                                               "max_absolute_difference_us_cm": float(np.max(np.abs(values))),
                                               "mean_absolute_difference_us_cm": float(np.mean(np.abs(values)))}
    (out / "frozen-branch-identity.json").write_text(json.dumps(witness, indent=2) + "\n", encoding="utf-8")
    receipt = {"created_at": datetime.now(timezone.utc).isoformat(), "source_sha256": sha(Path(__file__)),
               "inputs": {str(source.relative_to(args.package)): sha(source),
                          str(support_path.relative_to(args.package)): sha(support_path),
                          "frozen_forecast": sha(trace_path)},
               "outputs": {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()},
               "scope": "Deterministic chart of retained MAEs and raw frozen-array identity; no significance test or refit"}
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"image": str(image), "witness": witness}, indent=2))


if __name__ == "__main__":
    main()
