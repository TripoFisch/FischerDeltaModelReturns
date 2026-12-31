"""Validate the public independent-period results with the Python standard library."""
from collections import Counter
from datetime import datetime
import json
from math import isclose, sqrt
from pathlib import Path


ROOT = Path(__file__).parent


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def check(value, reason):
    if not value:
        raise ValueError(reason)


def rollup(sites, stats):
    for key in ("value", "change"):
        samples = [s[key] for s in sites.values() if "rmse" in s[key]]
        expected = stats[key]
        check(len(samples) == expected["sites"] and sum(x["n"] for x in samples) == expected["n"],
              "wrong counts")
        for i, v in enumerate(expected["rmse"]):
            rmse = sqrt(sum(x["rmse"][i]**2 for x in samples)/len(samples))
            check(isclose(v, rmse, abs_tol=6.e-7), "station RMS mismatch")
    events = stats["event"]
    for k in ("total", "events", "quiet"):
        check(events[k] == sum(s["event"].get(k, 0) for s in sites.values()), "event support")
    for k in ("misses", "within3", "false"):
        for j, count in enumerate(events[k]):
            check(count == sum(s["event"][k][j] for s in sites.values() if s["event"]["total"]),
                  "event count")


def table():
    stations = read("forecast")["stations"]
    sites = read("results")["sites"]
    out = ["# Earlier salt comparison by station", "",
           "Root mean square errors are in psu. Each observed hour counts once, using the earliest "
           "eligible restart. Bay uses only the previous Bay donors. Joined carries the incoming "
           "background with a six-hour age cutoff. Older allows the earlier tide-adjusted mean. "
           "The final two columns measure the error in a change over three hours.", "",
           "| Station | Hours | Bay | Joined | Older | Changes | Bay change | Older change |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for station in stations:
        row = [station["name"]]
        for key, indices in (("value", (1, 5, 6)), ("change", (1, 6))):
            item = sites[station["id"]][key]
            row.append(str(item["n"]))
            row.extend(f"{item['rmse'][i]:.3f}" if "rmse" in item else "—" for i in indices)
        out.append("| "+" | ".join(row)+" |")
    out.extend(["", "Each pier uses its own timestamps. The shared nearest-node result appears "
                "here. The [study](README.md) also compares separate positions within the wet "
                "triangle. Tiburon has no qualifying measurement."])
    return "\n".join(out)+"\n"


def verify():
    seal, original, score, trial, stress = map(read, ("forecast", "prior", "results", "delay", "stress"))
    check(seal["digest"] == original["front"] == score["front"] == trial["fixed"]
          and score["archive"] == original["digest"] and stress["digest"] == trial["digest"],
          "receipt chain")
    check(len(seal["starts"]) == 12 and seal["sentinels"] == 180 and trial["checks"] == 720,
          "trial panel")
    locations = list(seal["geometry"].values())
    check(len(locations) == 2 and locations[0]["elements"] == locations[1]["elements"]
          and locations[0]["weights"] != locations[1]["weights"], "pier positions")
    for site in locations:
        check(min(site["weights"]) > 0 and isclose(sum(site["weights"]), 1.), "triangle")
    valid = Counter()
    for t, data in original["starts"].items():
        anchor = datetime.fromisoformat(t).timestamp()
        for k, case in data.items():
            check(anchor-43200 <= case["cycle"] <= case["recorded"] <= case["published"] < anchor,
                  "publication")
            if case["status"] == "matched":
                check(case["cycle"]-21600 <= case["measured"] <= case["cycle"], "holding")
                valid[k] += 1
        for delay, records in trial["starts"][t].items():
            for site in records["receipts"].values():
                if "issued" in site:
                    check(site["last"] <= site["issued"] <= site["captured"] <= site["released"]
                          < anchor-int(delay)*3600, "delayed publication")
    check(valid == Counter({"SCQC1":12, "ANH":10}), "original holding availability")
    check(score["issued"]["exploratorium-seabird"]["with_hold"]["n"] == 0, "false persistence")
    rollup(score["sites"], score["unique"])
    for item in stress["results"].values():
        rollup(item["stations"], item["all"])
    check(stress["results"]["0"]["all"]["value"]["rmse"][:2] ==
          score["unique"]["value"]["rmse"][-2:], "zero-delay control")
    check(not score["absent"] and stress["results"]["6"]["lost"] == [12, 8, 0, 0],
          "real versus simulated outage")
    check(score["unique"]["change"]["graph"]["losses"][-1] == 4, "failed transfer")
    check((ROOT/"STATIONS.md").read_text(encoding="utf-8") == table(), "table")


if __name__ == "__main__":
    verify()
    print("Original clocks, pier support, aggregate scores and stress controls passed")
