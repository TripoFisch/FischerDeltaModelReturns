"""Rerun the full comparison and safeguards from the public station receipts."""

import json
import math
from pathlib import Path
from statistics import mean

DEV = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
DAYS = (*DEV, "09-18")
BANDS = {"all": (0, 336), "day_1": (0, 24), "days_2_7": (24, 168), "days_8_14": (168, 336)}
TRIALS = ("W", "S", "A")
MODES = ("base", "TL", *TRIALS)


def summarize(rows):
    all_rows = [r for d in rows.values() for r in d["all"].values()]
    n = sum(r["base"]["n"] for r in all_rows)
    sites = sorted({s for d in rows.values() for s in d["all"]})

    def by_band(band, paired):
        groups = [[r for r in d[band].values() if not paired or "hold" in r] for d in rows.values()]
        models = (*MODES, "hold") if paired else MODES
        return {k: mean(mean(r[k]["rmse"] for r in g) for g in groups) for k in models}

    return {
        "n": n,
        "common_n": sum(r["hold"]["n"] for r in all_rows if "hold" in r),
        "lead": {b: by_band(b, False) for b in BANDS},
        "common": {b: by_band(b, True) for b in BANDS},
        "site": {
            s: {m: mean(r["all"][s][m]["rmse"] for r in rows.values() if s in r["all"]) for m in MODES}
            for s in sites
        },
        "start": {
            day: {m: mean(r[m]["rmse"] for r in row["all"].values()) for m in MODES}
            for day, row in rows.items()
        },
        "pooled_bias": {m: sum(r[m]["n"] * r[m]["bias"] for r in all_rows) / n for m in MODES},
    }


def gate(dev, extra, mode, supported):
    rv = extra["site"]["RVB"]
    worst = max(row[mode] / row["TL"] for row in dev["site"].values())
    lead = max(row[mode] / row["TL"] for row in dev["lead"].values())
    checks = {
        "rio_gain": rv[mode] < rv["TL"],
        "rio_safe": rv[mode] <= 1.05 * rv["base"],
        "sept_gain": extra["lead"]["all"][mode] < extra["lead"]["all"]["TL"],
        "six_gain": dev["lead"]["all"][mode] < dev["lead"]["all"]["TL"],
        "sites_safe": worst <= 1.05,
        "leads_safe": lead <= 1.05,
        "supported": supported,
    }
    wins = [k for k, v in dev["start"].items() if v[mode] < v["TL"]]
    return {
        "primary": mode == "W",
        "passed": all(checks.values()),
        "checks": checks,
        "wins": wins,
        "worst_site_ratio": worst,
        "worst_lead_ratio": lead,
    }


def analyze(record):
    support = {k: True for k in TRIALS}
    residual = []
    dates = {}
    for key in DAYS:
        receipt = record["receipts"][key]
        assert set(receipt["budgets"]) == set(MODES) - {"base"}
        for values in receipt["budgets"].values():
            residual.extend([values["relative_error"], values["restart_relative"]])
        for stations in receipt["stations"].values():
            for obs in stations.values():
                assert obs["last"] is None or obs["last"] <= receipt["issue"]
                assert 0 <= obs["hours"] <= 168 and 0 <= obs["slots"] <= 24
        dates[key] = {}
        for m in TRIALS:
            group = receipt["contrast"]["W" if m == "A" else m]
            relevant = ("air_temperature",) if m == "A" else tuple(group)
            if any(not group[x]["supported"] for x in relevant):
                support[m] = False
            dates[key][m] = {f: group[f]["supported"] for f in relevant}
        rows = record["cases"][key]
        for station, measure in rows["all"].items():
            assert measure["base"]["n"] >= 48
            assert measure["base"]["n"] == sum(
                rows[k][station]["base"]["n"] for k in BANDS if k != "all" and station in rows[k]
            )
        for rows_at_lead in rows.values():
            for row in rows_at_lead.values():
                assert all(
                    val["n"] == row["base"]["n"] and math.isfinite(val["rmse"]) for val in row.values()
                )
    if max(residual) >= 1e-7:
        raise ValueError("Energy accounting failed")
    dev = summarize({d: record["cases"][d] for d in DEV})
    extra = summarize({"09-18": record["cases"]["09-18"]})
    combined = summarize({d: record["cases"][d] for d in DAYS})
    return {
        "development": dev,
        "september": extra,
        "supported_slots": dates,
        "max_relative": max(residual),
        "descriptive_seven": combined["common"]["all"],
        "descriptive_n": combined["common_n"],
        "screen": {m: gate(dev, extra, m, support[m]) for m in TRIALS},
    }


def report(summary):
    for k in ["development", "september"]:
        s = summary[k]
        print(k, s["n"], s["common_n"], s["lead"]["all"], s["common"]["all"], s["site"]["RVB"])
    print("Seven common", summary["descriptive_seven"])
    print("Maximum heat error", summary["max_relative"])
    for m, c in summary["screen"].items():
        print(m, c)


if __name__ == "__main__":
    d = json.loads(Path(__file__).with_name("results.json").read_bytes())
    summary = analyze(d)
    assert d["summary"] == summary
    report(summary)
