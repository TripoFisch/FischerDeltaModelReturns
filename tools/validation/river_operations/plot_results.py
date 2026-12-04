"""Render the combined validation figure from saved artifacts; no data access.

Requires numpy and matplotlib. See docs/quality/river-forecast-validation.md.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operations", type=Path, help="Directory with results.json and trajectories.npz")
    parser.add_argument("assimilation", type=Path, help="own-forecast-origin-results.json")
    parser.add_argument("output", type=Path, help="Output PNG")
    args = parser.parse_args()
    result_path = args.operations / "results.json"
    trajectory_path = args.operations / "trajectories.npz"
    operations = json.loads(result_path.read_text(encoding="utf-8"))
    assimilation = json.loads(args.assimilation.read_text(encoding="utf-8"))
    gauges = {g["site"]: g for g in operations["gauges"]}
    days = assimilation["held_out_by_day"]
    if [d["lead_day"] for d in days] != list(range(14)):
        raise ValueError("This figure requires the saved fourteen lead bins in order")
    if assimilation["forecast_hours"] != 332 or days[-1]["available_hours"] != 20:
        raise ValueError("Update the figure's horizon labels for a different experiment")
    source_hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (result_path, trajectory_path, args.assimilation)
    }
    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.labelsize": 10, "legend.fontsize": 9,
        "savefig.facecolor": "white", "font.family": "DejaVu Sans",
    })
    fig = plt.figure(figsize=(12.8, 9.2))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.08, 1), hspace=.53, wspace=.28)
    hydro = fig.add_subplot(grid[0, :])
    comparison = fig.add_subplot(grid[1, 0])
    ec = fig.add_subplot(grid[1, 1])
    blue, orange, green = "#0072B2", "#D55E00", "#009E73"
    pacific = ZoneInfo("America/Los_Angeles")
    start = datetime(2026, 4, 8, tzinfo=pacific)
    end = datetime(2026, 4, 18, tzinfo=pacific)
    styles = [
        ("release_physical_lag", orange, "--", "Release, existing lag (14.09 h)"),
        ("independent_cdfw_lag", blue, "-.", "Release, external CDFW lag (7 h 50 min)"),
        ("release_and_tributaries", green, "-", "Release + tributaries, existing lags"),
        ("observed", "#222222", "-", "Observed Bend discharge"),
    ]
    with np.load(trajectory_path, allow_pickle=False) as trajectories:
        times = trajectories["11377100_times"]
        selected = (times >= start.timestamp()) & (times < end.timestamp())
        dates = [datetime.fromtimestamp(float(t), pacific) for t in times[selected]]
        for key, color, style, label in styles:
            values = trajectories[f"11377100_{key}_m3s"][selected]
            hydro.plot(dates, values, color=color, ls=style, lw=1.6, label=label)
    hydro.set(xlim=(start, end), ylim=(150, 405), ylabel="Discharge (m³/s)")
    hydro.set_title("A  Bend release pulse · known future upstream inputs · April 2026", loc="left", pad=12)
    hydro.xaxis.set_major_locator(mdates.DayLocator(interval=1, tz=pacific))
    hydro.xaxis.set_major_formatter(mdates.DateFormatter("%b %d", tz=pacific))
    hydro.set_xlabel("Local date (PDT) · flow-wave timing does not establish solute travel time")
    handles, labels = hydro.get_legend_handles_labels()
    hydro.legend([handles[i] for i in (3, 0, 1, 2)], [labels[i] for i in (3, 0, 1, 2)],
                 loc="lower right", ncol=2, framealpha=.96)

    sites = [("11389500", "Colusa"), ("11390500", "Wilkins"),
             ("11425500", "Verona"), ("11447650", "Freeport")]
    x = np.arange(len(sites))
    width = .19
    groups = [
        ("release_pulse", "persistence", blue, "Pulse: persistence", False),
        ("release_pulse", "release_and_tributaries", blue, "Pulse: release + tributaries", True),
        ("later_storm", "persistence", orange, "Storm: persistence", False),
        ("later_storm", "release_and_tributaries", orange, "Storm: release + tributaries", True),
    ]
    for i, (window, method, color, label, filled) in enumerate(groups):
        values = [gauges[site]["windows"][window]["hourly_or_quarter_hour"][method]["rmse_m3s"]
                  for site, _ in sites]
        comparison.bar(x + (i - 1.5) * width, values, width, label=label,
                       facecolor=color if filled else "white", edgecolor=color,
                       linewidth=1.2, hatch=None if filled else "//")
    tick_labels = []
    for site, name in sites:
        windows = gauges[site]["windows"]
        pulse_n = windows["release_pulse"]["matched_pairs"]
        storm_n = windows["later_storm"]["matched_pairs"]
        tick_labels.append(f"{name}\n{pulse_n} / {storm_n}")
    comparison.set_xticks(x, tick_labels)
    comparison.set(ylabel="Paired discharge RMSE (m³/s)", ylim=(0, 660),
                   xlabel="Gauge · paired quarter-hours: pulse / storm")
    comparison.set_title("B  Downstream known-input hindcast", loc="left", pad=12)
    comparison.legend(loc="upper left", frameon=False)
    comparison.text(.02, -.28, "Pulse: Apr 8–17; storm: Apr 20–25 (PDT).\n"
                    "Storm NSE is negative at Verona and Freeport.",
                    transform=comparison.transAxes, fontsize=9, va="top")

    lead = np.array([d["lead_day"] + 1 for d in days])
    free = np.array([d["free_rel_error"] for d in days]) * 100
    initialized = np.array([d["assimilated_rel_error"] for d in days]) * 100
    ec.axvspan(13.5, 14.5, color="#EFE3C6", zorder=0)
    ec.plot(lead, free, "o--", color="#666666", ms=4, lw=1.7, label="Free start")
    ec.plot(lead, initialized, "o-", color=green, ms=4, lw=1.7, label="Initialized once at origin")
    ec.set(xlim=(.6, 14.5), ylim=(0, 45), xticks=[1, 2, 4, 6, 8, 10, 12, 14],
           ylabel="Mean absolute relative EC error (%)", xlabel="Lead-day bin (day 14: 20 h only)")
    ec.set_title("C  Own-water EC forecast · Nov 19 origin", loc="left", pad=12)
    ec.legend(loc="lower right", frameon=False)
    ec.annotate("Final bin: 4.4% error reduction\n2 of 8 stations improve",
                xy=(14, initialized[-1]), xytext=(6.1, 42), fontsize=9,
                arrowprops={"arrowstyle": "-", "color": "#777777"}, va="top")
    ec.text(.02, -.28, "Daily-mean EC; 7 withheld stations on day 1, then 8.\n"
            "Forecast ends at +332 h; all earlier bins contain 24 h.",
            transform=ec.transAxes, fontsize=9, va="top")
    for ax in (hydro, comparison, ec):
        ax.grid(axis="y", color="#DEDEDE", linewidth=.6)
        ax.set_axisbelow(True)
    fig.suptitle("River and salinity validation: separate experiments, separate limits",
                 fontsize=15, weight="bold", y=.977)
    fig.subplots_adjust(left=.075, right=.98, top=.90, bottom=.20)
    fig.text(.075, .025, "April uses measured future releases and tributaries; November tests salinity initialization on archived forcing.\n"
             "Neither panel establishes a complete, calibrated fourteen-day joint forecast.", fontsize=9, color="#444444")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=180, metadata={"Description": json.dumps(source_hashes, sort_keys=True)})
    plt.close(fig)
    print(json.dumps({"output": str(args.output), "source_sha256": source_hashes}, indent=2))


if __name__ == "__main__":
    main()
