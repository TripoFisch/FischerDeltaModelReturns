"""Build the reader-facing score tables directly from matched evidence."""

import json

import numpy as np

from field_check import sensitivity
from replay_tide import CASES, EMM, HERE, PRIOR, save
from tidal_scores import BANDS, get, median, pairs, relative


def read(name):
    return json.loads((HERE / (name + ".json")).read_text())


def review():
    report = read("safestart-scores")
    effects = read("safestart-effects")
    read("quality-effects")["summary"]
    sample = pairs(report, "whole")
    out = {}
    lines = [
        "# Matched errors for the six Delta replays",
        "## What happens when both backup gauges drift?",
        "Average paired RMSE changes in percent across all supported gauges. Negative means lower error. The worst loss covers every eligible station, start and forecast interval. The stress tests change only the initial readings at the backup pair. An extreme shift can turn an update off.",
        "| Method | Gauge shift | Full | Week two | Largest loss | Broad checks |\n|---|---:|---:|---:|---:|---|",
    ]
    for a, label, table in [
        ("corridor", "Shared discrepancy", "initial"),
        ("front", "Recent trend", "fronts"),
        ("margin", "Calibration allowance", "safestart"),
        ("days", "Three days agree", "durable"),
    ]:
        for shift, pct in [
            ("low10", "-10%"),
            ("low3", "-3%"),
            ("", "0%"),
            ("high3", "+3%"),
            ("high10", "+10%"),
        ]:
            prefix = table
            key = a + shift
            if shift and a in ("corridor", "front"):
                stem = "" if a == "corridor" else "trend"
                key = stem + shift
                prefix = stem + "stress"
            d = read(prefix + "-effects")[key]
            b = d["bands"]
            rows = pairs(read(prefix + "-scores"), "whole")
            omitted = [
                float(np.mean([relative(r, key) for c, _, r in rows if c != omit]))
                for omit in CASES
            ]
            full = b["whole-all"]["mean"] * 100
            late = b["week2-all"]["mean"] * 100
            worst = max(v["worst"][2] for v in b.values()) * 100
            lines[-1] += (
                f"\n| {label} | {pct} | {full:+.3f} | {late:+.3f} | {worst:.2f} | {'Pass' if d['safe'] else 'Fail'} |"
            )
            out[key] = {
                "leave_one_out": omitted,
                "safe": d["safe"],
                "full": full,
                "late": late,
                "worst": worst,
            }
    for a in ("margin", "days"):
        for ch in ("106", "144"):
            row = (
                effects[a]["targets"][ch]
                if a == "margin"
                else read("durable-effects")[a]["targets"][ch]
            )
            active = [c for c in CASES if read(c + "-" + a)["active"]]
            out[a][ch] = {
                k: np.median([row[k][c] for c in active], axis=0).tolist()
                if active
                else []
                for k in ("whole", "week2")
            }
            out[a][ch]["wins"] = sum(row["whole"][c][0] < 0 for c in active)

    lines.extend(
        [
            "## Seven forecast intervals",
            "Calibration allowance compared to the earlier western Delta start. Each comparison to holding uses its own matched subset. Upper rows include every station, lower rows the eight excluded from initialization.",
            "| Stations | Interval | Pairs | With holding | Earlier wins | New wins | Mean change | Median change |\n|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for group in ("all", "held"):
        for k in BANDS:
            d = effects["margin"]["bands"][k + "-" + group]
            lines[-1] += (
                f"\n| {group} | {k} | {d['pairs']} | {d['hold']} | {d['control']} | {d['new']} | {100 * d['mean']:+.3f}% | {100 * d['median']:+.3f}% |"
            )
    lines.extend(
        [
            "## Every conductivity station",
            "Counts refer to available observations across starts. Each error is the median of the eligible full-run errors, in microsiemens per centimeter. The percent change is the mean of paired percentage changes. An asterisk identifies a station excluded from initial corrections. Missing data have no score.",
            "| Station | Readings | Missing | Starts | Earlier error | New error | Mean change | Wins over holding |\n|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    quality = read("quality-stations")
    for s, v in report[CASES[0]]["whole"].items():
        rs = [r for _, site, r in sample if site == s]
        n = sum(q[s]["n"] for q in quality.values())
        gap = sum(q[s]["missing"] for q in quality.values())
        label = s + (" *" if v["withheld"] else "")
        lines[-1] += f"\n| {label} | {n:,} | {gap:,} | {len(rs)} | "
        if not rs:
            lines[-1] += "N/A | N/A | N/A | N/A |"
            continue
        earlier, new = [median(r[a]["rmse"] for r in rs) for a in ("prior", "margin")]
        pct = np.mean([relative(r, "margin") for r in rs]) * 100
        wins = [r["margin"]["rmse"] < r["hold"]["rmse"] for r in rs if r["hold"]]
        lines[-1] += (
            f"{earlier:.2f} | {new:.2f} | {pct:+.3f}% | "
            + (f"{sum(wins)}/{len(wins)}" if wins else "N/A")
            + " |"
        )
    lines.extend(
        [
            "## Error at the four discharge stations",
            "Values are averages of the six individual RMSEs in cubic metres per second. Corrected is a station estimate. Hydraulic fluxes remain unchanged.",
            "| Station | Days | Raw | Corrected | Joint wins | Wins over holding |\n|---|---|---:|---:|---:|---:|",
        ]
    )
    for ch, r in read("flow-effects").items():
        for k in ("five", "full"):
            f = r[k]
            lines[-1] += (
                f"\n| {read('support')[ch]['name']} | {k} | {f['before']:.2f} | {f['after']:.2f} | {f['better']}/6 | {f['holdwins']}/{f['hold']} |"
            )
    (HERE / "matched.md").write_text("\n\n".join(lines) + "\n")
    save("robustness.json", out)


def paired():
    from diagnosis import tidal

    from tidal_scores import run

    run("paired", ["margin", "joint"])
    rows = read("paired-scores")
    evidence = {}
    for c in CASES:
        a = rows[c]["whole"][EMM]
        item = evidence[c] = {
            m: float(a["joint"][m] / a["margin"][m] - 1) for m in ("mae", "rmse")
        }
        with (
            np.load(PRIOR / (c + "-observed.npz")) as z,
            get(c, "margin") as base,
            get(c, "joint") as trial,
        ):
            j = z["names"].tolist().index(EMM)
            target = z["actual"][:, j]
            ok = np.isfinite(target)
            p, x = base["y"][:, j], trial["y"][:, j]
            item.update(sensitivity(target[ok], p[ok], x[ok]))
            item["tides"] = [tidal(z["t"], target, y) for y in (p, x)]
    save("bank-evidence.json", evidence)
    print(
        "Emmaton",
        np.median([[x["rmse"], x["mae"]] for x in evidence.values()], axis=0),
        sum(x["3"]["bounded"][1] < 0 for x in evidence.values()),
    )
    for k in ("delay", "amplitude_error"):
        print(
            k,
            [
                median(
                    abs(v["tides"][i][k]) for v in evidence.values() if v["tides"][i]
                )
                for i in (0, 1)
            ],
        )


if __name__ == "__main__":
    paired()
    review()
