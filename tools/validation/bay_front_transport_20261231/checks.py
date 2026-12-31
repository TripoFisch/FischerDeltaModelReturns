"""Check the published aggregates and rebuild the station tables with Python alone."""
from datetime import datetime
import json
from math import isclose, sqrt
from pathlib import Path


ROOT = Path(__file__).parent


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def check(valid, reason):
    if not valid:
        raise ValueError(reason)


def table():
    stations = read("receipt")["stations"]
    scores = read("clock_scores")
    recovered = read("sensitivity")["recovered"]["temperature"]
    salt = scores["salinity"]
    lines = [
        "# Where prediction changed",
        "",
        "Each site is left out in turn. Errors are root mean squares at unique measured times. "
        "The earliest eligible restart counts. A blank observation record gets no score. "
        "Pier 15 and Pier 17 shared a mesh node and both were excluded when predicting either. "
        "China Camp and Pier 15 were always excluded as donors.",
        "",
        "## Salt in psu",
        "",
        "Bay uses the earlier-receipt graph. Joined adds the Delta background under the original "
        "six-hour limit and uses the local tide phase. Slow relaxes only the background clock. "
        "Full and Renewal add the entire or partially renewed shallow-water anomaly to Slow. "
        "The last pair shows errors in the three-hour change.",
        "",
        "| Station | Hours | Bay | Joined | Slow | Full | Renewal | Change pairs | Bay change | Renewal change |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for station in stations:
        item = salt["sites"][station["id"]]
        row = [station["name"], str(item["value"]["n"])]
        for key, methods in (("value", ("graph", "background_50", "slow", "shoal", "renew")),
                             ("change", ("graph", "renew"))):
            src = item[key]
            if key == "change":
                row.append(str(src["n"]))
            for method in methods:
                i = scores["methods"].index(method)
                row.append(f"{src['rmse'][i]:.3f}" if "rmse" in src else "—")
        lines.append("| "+" | ".join(row)+" |")
    lines += [
        "",
        "## Temperature in °C",
        "",
        "All columns use the earlier-receipt comparison. Direct estimates the water temperature. "
        "Residual estimates the difference from a repeat of the preceding lunar day of the raw "
        "numerical field. Phase also rotates the donor signal by the local difference in tide phase.",
        "",
        "| Station | Hours | Direct | Residual | Phase residual | Residual change | Phase residual change |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for station in stations:
        item = recovered["sites"][station["id"]]
        row = [station["name"], str(item["value"]["n"])]
        for key, methods in (("value", ("graph", "graph_residual", "phase_residual")),
                             ("change", ("graph_residual", "phase_residual"))):
            src = item[key]
            for method in methods:
                i = scores["methods"].index(method)
                row.append(f"{src['rmse'][i]:.3f}" if "rmse" in src else "—")
        lines.append("| "+" | ".join(row)+" |")
    return "\n".join(lines)+"\n"


def verify_scores(report, methods):
    for key in ("value", "change"):
        m = report["unique"][key]
        items = [s[key] for s in report["sites"].values() if "rmse" in s[key]]
        check(len(items) == m["sites"] and sum(s["n"] for s in items) == m["n"], "count")
        for i in range(len(methods)):
            total = sqrt(sum(s["rmse"][i]**2 for s in items)/len(items))
            check(isclose(total, m["rmse"][i], abs_tol=6.e-7), "roll-up")
    for setting in report["timing"].values():
        for group in setting.values():
            check(group["quiet"]+group["events"] == group["total"], "event count")
            for a, b, c in zip(group["misses"], group["within3"], group["false"], strict=True):
                check(a+b <= group["events"] and c <= group["quiet"], "event limits")


def verify():
    receipt, earlier, joined, later = map(read, ["receipt", "recovered", "coupled", "clocks"])
    first, both, linked, final = map(read, ["timing", "sensitivity", "comparison", "clock_scores"])
    check(receipt["digest"] == first["sha256"] == earlier["original"] == both["original_digest"]
          and earlier["digest"] == both["recovered_digest"] == joined["parent"]
          and joined["digest"] == linked["digest"] == later["parent"]
          and later["digest"] == final["digest"], "receipt chain")
    check([receipt["n"]["sentinels"], earlier["n"]["sentinel_pairs"], joined["sentinels"],
           later["sentinels"]] == [330, 660, 495, 165], "substitutions")
    stations = {s["id"] for s in receipt["stations"]}
    extra = joined["geometry"]["stations"]
    check(not stations.intersection(s["site"] for s in extra), "repeated sensor")
    for start, items in earlier["extra"].items():
        anchor = datetime.fromisoformat(start).timestamp()
        check(all(s["published"] < anchor for v in items.values() for s in v), "receipt")
    for start, items in joined["starts"].items():
        anchor = datetime.fromisoformat(start).timestamp()
        for site, info in items.items():
            check(info["last"] <= info["published"] < anchor, "upstream timing")
            lag = (anchor-info["last"])/3600
            if info["reason"] == "ok":
                check(lag <= 6, "six-hour availability")
            if site in later["starts"][start]:
                check(info["reason"] == "age" and 6 < lag <= 9, "older mean")
    for inputs in ("original", "recovered"):
        for variable in ("salinity", "temperature"):
            verify_scores(both[inputs][variable], both["methods"])
    prev = both["recovered"]["salinity"]
    for results in (linked, final):
        trial = results["salinity"]
        verify_scores(trial, results["methods"])
        for key in ("value", "change"):
            expected = prev["unique"][key]["rmse"]
            check(trial["unique"][key]["rmse"][:len(expected)] == expected, "changed controls")
        prev = trial
    x = final["salinity"]["unique"]
    i = final["methods"].index("renew")
    check((x["value"]["n"], x["change"]["n"], x["event"]["events"]) == (4165, 3626, 313)
          and x["value"]["graph"]["losses5"][i] == 0 and x["change"]["graph"]["losses5"][i] == 2,
          "claim support")
    cases = list(final["antioch"].values())
    totals = [sum(r["squared_error"][j] for r in cases) for j in range(len(final["decomposition"]))]
    n = sum(r["n"] for r in cases)
    for m, total in zip(final["decomposition"], totals, strict=True):
        expected = final["salinity"]["sites"]["ANH"]["value"]["rmse"][final["methods"].index(m)]
        check(isclose(sqrt(total/n), expected, abs_tol=6.e-7), "Antioch")
    absent = [r for r in cases if r["strict"] == 0]
    fraction = sum(r["squared_error"][2] for r in absent)/totals[2]
    check(sum(r["n"] for r in absent) == 48 and round(100*fraction, 2) == 97.45, "outage")
    check((ROOT/"STATIONS.md").read_text(encoding="utf-8") == table(), "station table")


if __name__ == "__main__":
    verify()
    print("Receipts, independent gauges, timing, station tables and aggregate checks passed")
