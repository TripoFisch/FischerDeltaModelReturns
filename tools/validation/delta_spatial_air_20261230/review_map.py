"""Rerun the full comparison and safeguards from the public station receipts."""

import json
import math
from pathlib import Path
from statistics import mean

DEV = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
DAYS = (*DEV, "09-18")
BANDS = {"all": (0, 336), "day_1": (0, 24), "days_2_7": (24, 168), "days_8_14": (168, 336)}
TRIALS = ("I", "D", "N", "P")
MODES = ("base", "TL", "without", *TRIALS)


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


def gate(dev, extra, mode):
    ref = "without" if mode == "P" else "TL"
    rv = extra["site"]["RVB"]
    worst = max(row[mode] / row[ref] for row in dev["site"].values())
    lead = max(row[mode] / row[ref] for row in dev["lead"].values())
    checks = {
        "rio_gain": rv[mode] < rv[ref],
        "rio_safe": rv[mode] <= 1.05 * rv["base"],
        "sept_gain": extra["lead"]["all"][mode] < extra["lead"]["all"][ref],
        "six_gain": dev["lead"]["all"][mode] < dev["lead"]["all"][ref],
        "sites_safe": worst <= 1.05,
        "leads_safe": lead <= 1.05,
    }
    wins = [k for k, v in dev["start"].items() if v[mode] < v[ref]]
    return {
        "primary": mode in ("I", "P"),
        "passed": all(checks.values()),
        "checks": checks,
        "wins": wins,
        "worst_site_ratio": worst,
        "worst_lead_ratio": lead,
    }


def analyze(record):
    residual = []
    for key in DAYS:
        receipt = record["receipts"][key]
        assert set(receipt["budgets"]) == {"I0", "N0", "D0", "I1", "I2", "I3"}
        assert receipt["mapped"] == 551 and receipt["channels"] == 553
        assert receipt["minimum_distance_m"] > 0 and receipt["maximum_nearest_m"] < 120000
        assert set(receipt["stations_per_hour"]) == {"cloud_cover", "air_temperature", "dew_point"}
        for field, counts in receipt["stations_per_hour"].items():
            assert (
                len(counts) == 24 and min(counts) >= 2 and max(counts) <= (3 if field == "cloud_cover" else 4)
            )
        for values in receipt["budgets"].values():
            residual.extend([values["relative_error"], values["restart_relative"]])
        rows = record["cases"][key]
        for station, measure in rows["all"].items():
            assert measure["base"]["n"] >= 48
            assert measure["base"]["n"] == sum(
                rows[k][station]["base"]["n"] for k in BANDS if k != "all" and station in rows[k]
            )
        for rows_at_lead in rows.values():
            for row in rows_at_lead.values():
                assert set(row) - {"hold"} == set(MODES)
                assert all(
                    val["n"] == row["base"]["n"] and math.isfinite(val["rmse"]) for val in row.values()
                )
    if not all(0 <= x < 1e-7 for x in residual):
        raise ValueError("Energy accounting failed")
    dev = summarize({d: record["cases"][d] for d in DEV})
    extra = summarize({"09-18": record["cases"]["09-18"]})
    combined = summarize({d: record["cases"][d] for d in DAYS})
    return {
        "development": dev,
        "september": extra,
        "max_relative": max(residual),
        "descriptive_seven": combined["common"]["all"],
        "descriptive_n": combined["common_n"],
        "screen": {m: gate(dev, extra, m) for m in TRIALS},
    }


def report(summary):
    for k in ["development", "september"]:
        s = summary[k]
        print(k, s["n"], s["common_n"], s["lead"]["all"], s["common"]["all"], s["site"]["RVB"])
    print("Seven common", summary["descriptive_seven"])
    print("Maximum heat error", summary["max_relative"])
    for m, c in summary["screen"].items():
        print(m, c)


def verify_weights():
    data = json.loads(Path(__file__).with_name("footprint.json").read_bytes())
    for point in data["channels"].values():
        km = point["km"]
        assert set(km) == {"KSAC", "KSCK", "KSUU", "SFXC1"} and min(km.values()) > 0
        for support, examples in point["weights"].items():
            group = set(km) - ({"SFXC1"} if support == "airports" else set())
            for mode, w in examples.items():
                assert set(w) == group
                assert math.isclose(sum(w.values()), 1.0)
                nearest = min(km[s] for s in group)
                if mode == "N":
                    raw = {s: float(km[s] == nearest) for s in group}
                else:
                    raw = {s: km[s] ** (-2 if mode == "I" else -1) for s in group}
                for s in group:
                    assert math.isclose(w[s], raw[s] / sum(raw.values()), rel_tol=1e-12)
    return data["grid_sha256"]


def audit(d):
    import hashlib

    parent = Path(__file__).resolve().parents[1]
    path = parent / "delta_travel_sky_20261230/results.json"
    assert d["controls_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    original = json.loads(path.read_bytes())
    grid = json.loads((parent / "bay_montezuma_20261229/axis-dwr.json").read_bytes())["sha256"]
    assert verify_weights() == grid
    for day in DAYS:
        r = d["receipts"][day]
        o = original["receipts"][day]
        assert r["grid"] == grid
        assert all(r[k] == o[k] for k in ("issue", "full_h", "weather", "water"))
        for code, b in r["budgets"].items():
            assert b["start"] == o["budgets"][code[-1]]["start"]
        old = original["cases"][day]
        for band in BANDS:
            stations = d["cases"][day][band]
            assert set(stations) == set(old["eligible"][band])
            for site, row in stations.items():
                e = old["eligible"][band][site]
                assert row["TL"] == e["TL"] and row["base"] == e["base"] and row.get("hold") == e.get("hold")
                assert row["without"] == old["paired"][band][site]["TL"]


if __name__ == "__main__":
    d = json.loads(Path(__file__).with_name("results.json").read_bytes())
    audit(d)
    summary = analyze(d)
    assert d["summary"] == summary
    report(summary)
