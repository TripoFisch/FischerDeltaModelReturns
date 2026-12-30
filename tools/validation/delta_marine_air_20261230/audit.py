"""Aggregate independent station score receipts without access to the raw records."""

import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from fetch import DAYS, load, request, stamp

BANDS = {"all": (0, 336), "day1": (0, 24), "days2_7": (24, 168), "second_week": (168, 336)}
CANDIDATES = ("M", "B", "G", "U")
SURFACE = ("air_temperature", "dew_point", "cloud_cover")


def averages(rows, field="rmse"):
    if not rows:
        return {}
    codes = sorted(set.intersection(*(set(x) for x in rows)) - {"n", "times"})
    return {k: mean(x[k][field] for x in rows) for k in codes}


def combine(rows):
    if not rows:
        return {}
    common = sorted(set.intersection(*(set(r) for r in rows)))
    return {k: mean(r[k] for r in rows) for k in common}


def scores(cases, field, width, band):
    by_site = defaultdict(list)
    observed = {}
    contrasts = []
    held = {}
    totals = []
    omitted = []
    for day in DAYS:
        group = cases[day][field]["scores"][width][band]
        accepted = []
        for site, row in group["sites"].items():
            if row["n"] * 2 < group["possible"]:
                omitted.append([day, site, row["n"]])
                continue
            accepted.append(row)
            by_site[site].append(row)
        if accepted:
            observed[day] = averages(accepted)
            totals.append(accepted)
        h = [r for r in accepted if "hold" in r]
        if h:
            held[day] = averages(h)
        if "contrasts" in group and group["contrasts"]["times"] * 2 >= group["possible"]:
            contrasts.append(group["contrasts"])
    n = sum(r["n"] for rows in totals for r in rows)
    out = {
        "n": n,
        "site_periods": sum(len(s) for s in totals),
        "omitted": omitted,
        "starts": observed,
        "sites": {site: averages(rows) for site, rows in by_site.items()},
        "mean": combine(list(observed.values())),
        "bias": combine([averages(s, "bias") for s in totals]),
        "mae": combine([averages(s, "mae") for s in totals]),
    }
    if field == "east":
        out["sign"] = combine([averages(s, "direction_agreement") for s in totals])
    else:
        out["with_hold"] = combine(list(held.values()))
        out["held_n"] = sum(r["n"] for rows in totals for r in rows if "hold" in r)
        out["contrast_rmse"] = averages(contrasts)
        out["contrast_points"] = sum(c["n"] for c in contrasts)
    return out


def screen(fields, mode):
    checks = {}
    detail = {}
    for name in ("air_temperature", "dew_point"):
        summary = fields[name]["all"]
        diff = {k: v["I"] - v[mode] for k, v in summary["starts"].items()}
        sites = summary["sites"]
        whole = summary["mean"]
        guard = max(v[mode] / v["I"] for v in sites.values())
        lead = max(x["mean"][mode] / x["mean"]["I"] for x in fields[name].values())
        wins = sum(value > 0 for value in diff.values())
        stability = (
            min(mean(g for key, g in diff.items() if key != d) for d in diff) if len(diff) > 1 else None
        )
        checks[name] = {
            "gain": whole[mode] < whole["I"],
            "support": set(diff) == set(DAYS) and set(sites) == {"KSUU", "KSAC", "KSCK", "SFXC1"},
            "wins": wins >= 4,
            "site": guard <= 1.05,
            "lead": lead <= 1.05,
            "stable": stability is not None and stability > 0,
        }
        detail[name] = {
            "wins": wins,
            "worst_site_ratio": guard,
            "worst_lead_ratio": lead,
            "smallest_omit_one_gain": stability,
        }
    cloud = fields["cloud_cover"]["all"]["mean"]
    checks["cloud_cover"] = {"cloud": cloud[mode] <= 1.05 * cloud["I"]}
    return {"passed": all(all(c.values()) for c in checks.values()), "checks": checks, "detail": detail}


def summary(cases):
    out = {}
    for width in ("1800", "900"):
        fields = {name: {b: scores(cases, name, width, b) for b in BANDS} for name in (*SURFACE, "east")}
        out[width] = {"variables": fields, "checks": {m: screen(fields, m) for m in CANDIDATES}}
    return out


def audit(folder):
    raw = load(folder / "scores.json")
    frozen = load(folder / "forecasts.json")
    src = load(folder / "sources.json")
    assert raw["frozen_sha256"] == stamp(folder / "forecasts.json")
    assert frozen["source_receipt"] == stamp(folder / "sources.json")
    assert raw["verification_sha256"] != frozen["issue_archive"]
    assert set(raw["cases"]) == set(DAYS) == set(src) == set(frozen["runs"])
    nchecks = 0
    for day, items in raw["cases"].items():
        init, origin, prior, url = request(day)
        site = src[day]
        assert (
            site["url"] == url and site["issue"] == origin.isoformat() and site["cycle"] == init.isoformat()
        )
        assert (
            site["latest_noaa"] == prior["last_noaa_receipt"]
            and datetime.fromisoformat(site["latest_surface"]) < origin
        )
        assert site["surface_objects"] == 228 and site["hours"] == 112
        assert site["served"]["KSUU"] == site["served"]["SFXC1"] and 0 <= site["average_mix"] <= 1
        for check in site["wind_audit"]:
            nchecks += 1
            assert abs(check["error_ms"]) < 0.2
        packet = frozen["runs"][day]
        assert packet["issue"] == origin.timestamp()
        for slots in packet["held"].values():
            assert all(v is None or 0 <= v["lag_s"] <= 5400 for v in slots.values())
        for name, details in items.items():
            for key, receipt in details["availability"].items():
                if receipt["bounds"]:
                    assert (
                        origin.timestamp()
                        < receipt["bounds"][0]
                        <= receipt["bounds"][1]
                        <= origin.timestamp() + 336 * 3600
                    )
                for width, groups in details["scores"].items():
                    audit = receipt[width]
                    assert (audit["max_offset_s"] or 0) <= int(width) and audit["reports"] <= receipt[
                        "raw_count"
                    ]
                    assert groups["all"]["possible"] == 112
                    assert (
                        audit["matched"]
                        == groups["all"]["sites"][key]["n"]
                        == sum(g["sites"][key]["n"] for k, g in groups.items() if k != "all")
                    )
                    for g in groups.values():
                        row = g["sites"][key]
                        assert 0 <= row["n"] <= g["possible"]
                        if not row["n"]:
                            continue
                        if name == "east":
                            assert set(row) == {"n", "center", "site"}
                        else:
                            assert set(row) - {"hold"} == {"n", "center", "site", "L", "I", *CANDIDATES}
                            assert ("hold" in row) == (packet["held"][name][key] is not None)
                        for mode, v in row.items():
                            if mode == "n":
                                continue
                            assert (
                                math.isfinite(v["rmse"])
                                and abs(v["bias"]) <= v["mae"] + 1e-10
                                and v["mae"] <= v["rmse"] + 1e-10
                            )
    assert nchecks == 8
    result = summary(raw["cases"])
    assert result == load(folder / "summary.json")
    return result


if __name__ == "__main__":
    results = audit(Path(__file__).resolve().parent)
    for width, section in results.items():
        for field, values in section["variables"].items():
            row = values["all"]
            print(
                width, field, row["n"], row["site_periods"], {k: round(v, 5) for k, v in row["mean"].items()}
            )
        print("Candidates passing", [k for k, v in section["checks"].items() if v["passed"]])
