"""Check public comparisons, receipt timing and source flags with Python alone."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path


ROOT = Path(__file__).parent
PIER = "exploratorium-seabird"


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def check(valid, reason):
    if not valid:
        raise ValueError(reason)


def verify():
    initial = read("issued")
    first = read("comparison")
    alternate = read("shape")
    final = read("second")
    after = final["forecasts"]
    source = read("request")
    evidence = read("support")
    direct = evidence["direct"]
    check(initial["digest"] == first["digest"] == alternate["parent"]
          and alternate["digest"] == after["digest"], "comparison chain")
    check(source == direct["request"] and source["utc"] >= datetime.fromisoformat(
        initial["sealed"]).timestamp(), "independent pressure acquisition")
    check(direct["sea_water_pressure"]["flags"] == {"3":27, "4":165}, "flag support")
    for field in ("sea_water_temperature", "sea_water_practical_salinity"):
        check(direct[field]["flags"] == {"1":192} and direct[field]["pass"]["rmse"] == 0,
              "source mismatch")
    check(direct["sea_water_pressure"]["all"]["tide"]["pairs"] == 192
          and not direct["sea_water_pressure"]["all"]["tide"]["variation_supported"]
          and final["pressure"]["pairs"] == 192 and final["pressure"]["correlation"] > .999,
          "pressure test")
    check(evidence["salinity"]["common"] == evidence["water_temperature"]["common"] == 187,
          "pier time matches")
    count = 0
    for site, starts in initial["cases"].items():
        support = Counter()
        for date, row in starts.items():
            anchor = datetime.fromisoformat(date).timestamp()
            current = row["issue"]
            check(current["issued"] == anchor <= current["captured"] <= current["published"],
                  "issue timing")
            if site == PIER:
                check(row["holding"] == "missing", "invented hold")
            for record in [row["past"], *row.get("delta", {}).values()]:
                if record.get("latest") is None:
                    continue
                check(record["latest"] <= record["issued"] <= record["captured"]
                      <= record["published"] < anchor, "late observation")
                age = anchor-record["latest"]
                if record["status"] == "recent":
                    check(age <= 21600, "primary age")
                if record["status"] == "stale":
                    check(21600 < age <= 90000, "older age")
            support[row["past"]["status"]] += 1
        a, b = first["sites"][site], after["sites"][site]
        check(a["support"] == b["support"] == support, "coverage count")
        for minute in a.keys()-{"support"}:
            for cohort, group in a[minute].items():
                other = b[minute][cohort]
                count += group["issues"]
                for segment in ("overall", "early", "late", "hours1_6", "hours7_24"):
                    for key in ("unique", "overlapping", "with_holding"):
                        x = group["ordinary"][segment][key]
                        y = other["ordinary"][segment][key]
                        check(x["n"] == y["n"] and x["distinct"] == y["distinct"], "support changed")
                        check(("rmse" in x) == ("rmse" in y) == (x["distinct"] >= 24), "threshold")
                        if "rmse" in x:
                            check(x["rmse"][:2] == y["rmse"][:2], "earlier scores")
                            if key == "with_holding":
                                check(site != PIER and x["rmse"][-1] == y["rmse"][-1], "persistence")
    check(count == alternate["checked"] == 66, "exact forecast series")
    targets = after["sites"]
    check(targets["ANH"]["15"]["recent"]["curvature"]["late"]["unique"]["distinct"] == 21,
          "unsupported comparison")
    check(targets["SCQC1"]["15"]["recent"]["ordinary"]["overall"]["unique"]["rmse"][2] >
          targets["SCQC1"]["15"]["recent"]["ordinary"]["overall"]["unique"]["rmse"][1],
          "China Camp salinity decision")


if __name__ == "__main__":
    verify()
    print("Clock bounds, immutable controls, instrument flags and score support verified")
