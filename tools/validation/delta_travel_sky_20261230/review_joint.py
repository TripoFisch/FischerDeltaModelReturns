"""Recompute the balanced comparisons with the standard library from station errors."""

import json
from pathlib import Path
from statistics import mean

SIX = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
DAYS = (*SIX, "09-18")
BANDS = {"all": (0, 336), "day_1": (0, 24), "days_2_7": (24, 168), "days_8_14": (168, 336)}
MODES = ("base", "T", "L", "TL")
ARMS = ("eligible", "paired")


def summarize(periods):
    stations = sorted({k for d in periods.values() for k in d["all"]})

    def average(lead, shared):
        support = [[r for r in d[lead].values() if not shared or "hold" in r] for d in periods.values()]
        assert all(support)
        return {
            m: mean(mean(r[m]["rmse"] for r in day) for day in support)
            for m in ((*MODES, "hold") if shared else MODES)
        }

    full = [r for d in periods.values() for r in d["all"].values()]
    n = sum(r["base"]["n"] for r in full)
    return {
        "n": n,
        "common_n": sum(r["hold"]["n"] for r in full if "hold" in r),
        "pooled_bias": {m: sum(r[m]["bias"] * r[m]["n"] for r in full) / n for m in MODES},
        "by_lead": {k: average(k, False) for k in BANDS},
        "common": {k: average(k, True) for k in BANDS},
        "by_station": {
            s: {m: mean(d["all"][s][m]["rmse"] for d in periods.values() if s in d["all"]) for m in MODES}
            for s in stations
        },
        "by_start": {
            k: {m: mean(r[m]["rmse"] for r in d["all"].values()) for m in MODES} for k, d in periods.items()
        },
    }


def compare(dev, extra, ref):
    rows = dev["by_start"]
    wins = [k for k, row in rows.items() if row["TL"] < row[ref]]
    omit = {k: mean(row["TL"] - row[ref] for d, row in rows.items() if d != k) for k in rows}
    site = max(row["TL"] / row[ref] for row in dev["by_station"].values())
    lead = max(row["TL"] / row[ref] for row in dev["by_lead"].values())
    improved = dev["by_lead"]["all"]["TL"] < dev["by_lead"]["all"][ref]
    transfer = extra["by_lead"]["all"]["TL"] < extra["by_lead"]["all"][ref]
    return {
        "wins": wins,
        "omitted_mean_difference": omit,
        "max_site_ratio": site,
        "max_lead_ratio": lead,
        "six_pass": improved and len(wins) >= 4 and max(omit.values()) < 0 and max(site, lead) <= 1.05,
        "extra_pass": transfer,
    }


def compute(report):
    result = {}
    skipped = []
    errors = []
    applied = 0
    for k in DAYS:
        meta = report["receipts"][k]
        assert meta["cycle"] < meta["issue"] and meta["last_donor"] <= meta["issue"]
        assert set(meta["updates"]) == {"0", "1", "2", "3"}
        withheld = []
        for f, item in meta["updates"].items():
            if f != "0":
                assert set(item["targets"]).isdisjoint(item["sources"])
                withheld.extend(item["targets"])
            if "skipped" in item["analysis"]:
                skipped.append([k, f, item["analysis"]["skipped"]])
            else:
                applied += 1
                assert item["analysis"]["peak"] <= 3.0
                errors.append(item["analysis"]["relative_update_error"])
                errors.append(meta["budgets"][f]["restart_relative"])
        assert sorted(withheld) == sorted(meta["updates"]["0"]["targets"])
        errors.extend(b["relative_error"] for b in meta["budgets"].values())
        for lead in BANDS:
            first, second = (report["cases"][k][s][lead] for s in ARMS)
            assert first.keys() == second.keys()
            for site, row in first.items():
                for ref in ("base", "L", "hold"):
                    assert row.get(ref) == second[site].get(ref)
                for entry in (row, second[site]):
                    assert all(r["n"] == row["base"]["n"] for r in entry.values())
    assert max(errors) < 1e-7
    for mode in ARMS:
        dev = summarize({k: report["cases"][k][mode] for k in SIX})
        extra = summarize({"09-18": report["cases"]["09-18"][mode]})
        checks = {r: compare(dev, extra, r) for r in ("base", "T", "L")}
        rv = extra["by_station"]["RVB"]
        all_ok = all(c["six_pass"] and c["extra_pass"] for c in checks.values())
        result[mode] = {
            # Descriptive only, calculated after all selection rules.
            "descriptive_seven": summarize({k: report["cases"][k][mode] for k in DAYS}),
            "development": dev,
            "september": extra,
            "checks": checks,
            "extra_rio_ratio": rv["TL"] / rv["base"],
            "passes": all_ok and rv["TL"] <= 1.05 * rv["base"],
        }
    return {
        "arms": result,
        "applied": applied,
        "skipped": skipped,
        "max_relative": max(errors),
        "passes": all(r["passes"] for r in result.values()),
    }


def show(summary):
    print({k: v for k, v in summary.items() if k != "arms"})
    for name, arm in summary["arms"].items():
        print(name, "passes", arm["passes"], "rio", round(arm["extra_rio_ratio"], 4))
        for period in ("development", "september"):
            item = arm[period]
            print(period, item["n"], item["common_n"], item["by_lead"]["all"], item["common"]["all"])
            print("bands", [(k, round(v["TL"], 4), round(v["hold"], 4)) for k, v in item["common"].items()])
        descriptive = arm["descriptive_seven"]
        print("Descriptive seven", descriptive["common_n"], descriptive["common"]["all"])
        for ref, case in arm["checks"].items():
            print(
                ref,
                len(case["wins"]),
                round(case["max_site_ratio"], 4),
                round(case["max_lead_ratio"], 4),
                case["six_pass"],
                case["extra_pass"],
            )


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("results.json").read_bytes())
    recomputed = compute(data)
    assert data["summary"] == recomputed
    show(recomputed)
