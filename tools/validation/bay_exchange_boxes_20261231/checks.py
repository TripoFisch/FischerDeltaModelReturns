"""Verify public aggregates. No local station data or numerical package needed."""
from datetime import datetime
import json
from pathlib import Path


ROOT = Path(__file__).parent


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def when(text):
    return datetime.fromisoformat(text).timestamp()


def audit():
    a, b, c, d = (read(k) for k in ("issued", "history", "supply", "prism"))
    grid, q, x, y, volume = (read(k) for k in ("grid", "verification", "response", "return", "volume"))
    check(when(a["sealed"]) < when(a["through"]), "prospective clock")
    check(a["sha256"] == q["issued"] and
          b["sha256"] == q["history"] == volume["sha256"] == c["original"] and
          c["sha256"] == x["seal"] == y["prior"] and d["sha256"] == y["seal"], "receipt chain")
    check(a["n"] == dict(withhold=33, prospective=33, prospective_corrected=33)
          and b["n"]["archive"] == 363 and not a["excluded"] and not b["excluded"], "cases")
    check(set(q["archive"]["5000"]) == set(a["stations"])-{"BDL"}, "excluded sites")
    for key in ("archive", "withhold", "prospective", "prospective_corrected"):
        for radius, sites in q[key].items():
            for site, results in sites.items():
                patch = grid[site][radius]
                check(patch["usable"] and patch["ratio"] >= 1.5, "geometry")
                z = results["balance"]
                check(max(z[p] for p in ("water_error", "content_error", "outside")) < 1.e-9
                      and min(z["min_water"]) > 0., "volume or concentration")
                check((z["flagged"] > 0) == (radius == "8000" and site == "CLL"),
                      "large transport adjustment")
                if key.startswith("prospective"):
                    check(set(results) == {"balance"}, "premature score")
    for name, item in x["cases"].items():
        check(max(item["audit"]["closure"], item["audit"]["heat_closure"]) < 1.e-9, "heat")
        for field in ("temperature", "salinity"):
            if field not in item:
                continue
            first = item[field]["all"]
            other = y["fresh"][name][field]["all"]
            check(len(first["rmse"]) == len(c[field])+1 and
                  len(other["rmse"]) == len(d["methods"])+1, "method labels")
            check(first["unique"] == other["unique"] and first["rmse"][:8] == other["rmse"][:8],
                  "shared controls")
    for key in ("fresh", "delayed"):
        for site, record in y[key].items():
            check(record["audit"]["max_error"] < 1.e-9 and
                  record["audit"]["oldest_h"] <= (6 if key == "fresh" else 72), "prism")
    check(sum(r["temperature"]["all"]["rmse"][11] < r["temperature"]["all"]["rmse"][7]
              for r in y["fresh"].values()) == 8, "return score")
    z = x["cases"]["SCQC1"]["audit"]
    check(all(need > index > 0 for _, need, index in z["fresh_vs_dto"]), "freshwater")
    check(volume["5000"]["n"] == q["archive"]["5000"]["SCQC1"]["rise"]["unique"] == 263,
          "depth support")
    return table(a, q, x, y)


def render(values):
    return " | ".join(f"{v:.3f}" for v in values)


def table(receipt, scores, response, wave):
    lines = [
        "# Water-quality errors by location",
        "",
        "The [study](README.md) uses the earliest eligible restart for each measured time. "
        "Errors are root mean squares, so smaller numbers are closer to the gauge. "
        "The two Port Chicago rows are distinct gauges. BDL did not meet the depth contrast "
        "test. Pier 15 requires two surrounding forecast hours to match its clock.",
        "",
        "## Earlier raw water fields",
        "",
        "Temperatures are in °C and salinities in psu. The last column uses the contemporaneous "
        "source field as a hindsight check. It was withheld from the forecast.",
        "",
        "| Site | Quantity | Readings | Hold node | Repeat node | Hold box | Repeat box "
        "| Storage | Counterflow | Projected | Hindsight |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for site, entry in scores["archive"]["5000"].items():
        for what in ("temperature", "salinity"):
            info = entry[what]
            if "station" not in info:
                continue
            value = info.get("bracket", info["station"])["all"]
            label = receipt["stations"][site]["name"]
            lines.append(f"| {site} · {label} | {what} | {value['unique']} | "
                         f"{render(value['rmse'])} |")
    lines.extend([
        "", "## Recent receipts", "",
        "The station mean and latest reading controls use only an earlier published record. "
        "The adjusted repetition, supply, and both return rules share the same shift or ratio. "
        "The last column is the heat test for temperature and the freshwater substitution for "
        "salinity. Pier 15 has no eligible recent history.", "",
        "| Station | Quantity | Readings | Earlier mean | Last reading | Adjusted repeat "
        "| Adjusted exchange | Latest parcel first | Net return | Heat or freshwater |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for site, entry in wave["fresh"].items():
        for what in ("temperature", "salinity"):
            if what not in entry:
                continue
            item = entry[what]["all"]
            vals = [item["rmse"][i] for i in (3, 4, 6, 7, 10, 11)]
            vals.append(response["cases"][site][what]["all"]["rmse"][8])
            lines.append(f"| {site} | {what} | {item['unique']} | {render(vals)} |")
    lines.extend(["", "## Delayed reports", "",
                  "This check allows older inputs at each station. Compare rows only within "
                  "each test since missing reports change support.", "",
                  "| Station | Quantity | Readings | Earlier mean | Last reading | Adjusted "
                  "repeat | Adjusted exchange | Latest parcel first | Net return |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|"])
    for site, entry in wave["delayed"].items():
        for what in ("temperature", "salinity"):
            if what not in entry:
                continue
            item = entry[what]["all"]
            vals = [item["rmse"][i] for i in (3, 4, 6, 7, 10, 11)]
            lines.append(f"| {site} | {what} | {item['unique']} | {render(vals)} |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    check(audit() == (ROOT/"STATIONS.md").read_text(), "station table")
    print("Receipts, volumes, budgets, common methods, sensors and station table passed.")
