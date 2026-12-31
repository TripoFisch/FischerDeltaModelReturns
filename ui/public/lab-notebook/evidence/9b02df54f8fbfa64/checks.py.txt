"""Check the aggregate record with the standard library and no private databases."""
import json
import math
from pathlib import Path
from statistics import median


def read(name):
    return json.loads(Path(__file__).with_name(name+".json").read_bytes())


def check(ok, message):
    if not ok:
        raise ValueError(message)


def scores(section):
    for key in ("both", "nominal", "merged", "store", "capture", "filed", "nominal_filed", "common"):
        if key not in section:
            continue
        cohort = section[key]
        methods = cohort["methods"]
        row = cohort["unique"]
        check(row["stations"] == len(row["rmse"]), "station count")
        check(row["n"] == sum(row["support"].values()), "observation count")
        check(set(row["rmse"]) == set(row["support"]) and min(row["support"].values()) >= 24,
              "station support")
        columns = list(zip(*row["rmse"].values()))
        for i, col in enumerate(columns):
            check(min(col) >= 0 and math.isclose(median(col), row["median"][i], abs_tol=.000011),
                  "station median")
            for k, baseline in row["versus"].items():
                values = [a-b for a, b in zip(columns[methods.index(k)], col)]
                check(abs(median(values)-baseline["reduction"][i]) < .000016, "paired median")
                check(sum(v > .000011 for v in values) <= baseline["wins"][i] <=
                      sum(v >= -.000011 for v in values), "win count")


def table(summary, clock):
    issued = summary["published"]["both"]["unique"]
    eligible = summary["published"]["nominal"]["unique"]
    original = summary["store"]["both"]["unique"]["support"]
    offset = clock["nominal_sensitivity"]["bias"]
    rows = [
        "# Conductivity error at each issued Delta station",
        "",
        "The first two errors compare issued models on the full published verification library. "
        "The four errors on the right cover only forecasts where an earlier published station "
        "history met the input rules. The columns headed N count unique readings. All errors "
        "are root mean squares in µS/cm. A smaller error is closer to the gauge. The last "
        "column shows how much of Sturgeon's squared error in the smaller comparison came "
        "from mean bias over the episode.",
        "",
        "A site marked recovered had insufficient coverage under the latest store's receipt "
        "timestamps. The published histories restore those measured values. See the "
        "[study notes](README.md) for the time offsets, coverage gates and limits.",
        "",
        "| Station | Receipt support | N | Sturgeon | DSM2 | N with history | Sturgeon | DSM2 "
        "| Earlier hold | Bounded tide | Mean bias share |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, (a, b) in issued["rmse"].items():
        status = "Original" if name in original else "Recovered"
        n, m = issued["support"][name], eligible["support"][name]
        x, y, z, *_, w = eligible["rmse"][name]
        fraction = offset[name]["offset_fraction"][0]
        rows.append(f"| {name} | {status} | {n} | {a:.3f} | {b:.3f} | {m} | {x:.3f} | {y:.3f} "
                    f"| {z:.3f} | {w:.3f} | {fraction:.1%} |")
    rows.extend(["", "Never compare errors across columns with different sets of readings. "
                 "These are older published builds, with no score here for the current release.", ""])
    return "\n".join(rows)


def main():
    prior, extra, summary, clock = [read(k) for k in ("prior", "other", "scores", "clock")]
    check([prior["prediction_digest"], extra["prediction_digest"]] == summary["sealed"] ==
          clock["sealed"], "forecast seals")
    check(prior["events"]["eligible_releases"] == clock["receipt_summary"]["unique_tokens"] == 68,
          "paired issues")
    check(not prior["velocities"] and not clock["receipt_summary"]["future_source"], "timing")
    check(sum(v.get("issued", 0) for v in extra["counts"].values()) ==
          prior["events"]["paired_site_issues"], "forecast support")
    check(summary["published"] == summary["late_allowed"], "verification source discrepancy")
    for name in ("published", "store", "late_allowed", "exact"):
        section = summary[name]
        check(sum(section["target_minus_measurement_s"].values()) == section["matching"]["pairs"],
              "matched time counts")
        scores(section)
    check(clock["exact"]["both"] == summary["exact"]["both"], "exact sensitivity")
    for name in ("both", "nominal"):
        issued = summary["published"][name]["unique"]
        check(clock[name]["unique"] == issued, "clock result")
        diag = clock[name+"_sensitivity"]
        check(sum(diag["times"].values()) == issued["n"], "time offsets")
        for station, row in diag["bias"].items():
            for rms, x, y in zip(issued["rmse"][station], row["offset"], row["scatter"]):
                check(abs(math.hypot(x, y)-rms) <= .000016, "error decomposition")
        for key in ("quarter", "exact", "matched"):
            check(diag[key]["nearest"]["support"] == diag[key]["aligned"]["support"],
                  "changed interpolation support")
    return table(summary, clock)


if __name__ == "__main__":
    expected = main()
    check(Path(__file__).with_name("STATIONS.md").read_text() == expected, "station table")
    print("Paired scores, clocks, biases, station support and evidence seals checked.")
