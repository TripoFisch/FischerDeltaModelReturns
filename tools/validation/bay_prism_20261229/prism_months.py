"""Describe unsupported bins, issues, monthly risks and stale launch inputs."""

import csv
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from prism_mesh import dump


def inputs():
    report = {}
    for path in sorted(Path.cwd().glob("levels-*.json")):
        body = json.loads(path.read_bytes())
        out = report[path.stem] = {}
        for clock in ("inputs", "earlier"):
            ok = np.array(body[clock]["accepted"])
            age = np.array(body[clock]["age_h"])
            lag = 1 if clock == "inputs" else 5
            assert np.all(age[ok] >= lag)
            out[clock] = {}
            for j, site in enumerate(body["sites"]):
                live = age[ok[:, j], j]
                out[clock][site] = {
                    "requested": len(age),
                    "accepted": len(live),
                    "oldest_h": int(live.max()),
                    "stale_count": int((live > lag).sum()),
                }
    for path in sorted(Path.cwd().glob("vector-*.json")):
        body = json.loads(path.read_bytes())
        out = report[path.stem] = {}
        for key in ("1", "5"):
            rows = body[key]["audit"]
            ages = []
            for row in rows:
                if "conditions" not in row:
                    continue
                lag = datetime.fromisoformat(row["day"]) - datetime.fromisoformat(
                    row["last"]
                )
                ages.append(lag.total_seconds() / 3600)
            assert not ages or min(ages) >= int(key)
            out[key] = {
                "requested": len(rows),
                "projected": len(ages),
                "oldest_h": max(ages, default=None),
                "older_than_one_extra_hour": sum(a >= int(key) + 1 for a in ages),
            }
    dump("ages", report)


def flags():
    catalog = json.loads(Path("issue-sums.json").read_bytes())
    data = dict(np.load(catalog["file"]))
    output = {}
    with Path("by-month.csv").open("w", newline="") as file:
        write = csv.writer(file, lineterminator="\n")
        write.writerow(
            [
                "utc_issue_month",
                "site_bin",
                "trial",
                "eligible_starts",
                "paired_hours",
                "vector_RMSE_cm_s",
                "reference_RMSE_cm_s",
                "difference_wrong",
                "period_ratio",
                "week2_ratio",
                "first48_ratio",
                "day14_ratio",
                "primary_check",
            ]
        )
        for label in catalog["reports"]:
            if not label.startswith("vector"):
                continue
            key = label.split("-", 2)[2]

            def get(k, label=label):
                return data[label + "_" + k]

            month = np.array(
                [
                    datetime.fromtimestamp(int(t), UTC).strftime("%Y-%m")
                    for t in get("dates")
                ]
            )
            names = list(get("models"))
            ref = names.index("mixed")
            for stamp in np.unique(month):
                chosen = month == stamp
                valid = all(
                    (get(b + "_n")[chosen] > 0).sum() >= 4 for b in catalog["bands"]
                )
                n = get("whole_n")[chosen]
                total = int(n.sum())
                count = int(np.count_nonzero(n))
                place = output.setdefault(
                    label, {"insufficient": [], "covered": [], "local_passes": []}
                )
                if not valid:
                    place["insufficient"].append(stamp)
                    write.writerow(
                        [stamp, key, "all", count, total] + [""] * 7 + ["insufficient"]
                    )
                    continue
                place["covered"].append(stamp)
                faults = get("whole_wrong")[chosen].sum(0)
                rmse = {
                    b: 100
                    * np.sqrt(
                        get(b + "_squared")[chosen].sum(0) / get(b + "_n")[chosen].sum()
                    )
                    for b in catalog["bands"]
                }
                for i, name in enumerate(names):
                    if name in ("control", "hold", "mixed"):
                        continue
                    ratios = [
                        rmse[b][i] / rmse[b][ref]
                        for b in ("whole", "week2", "short", "day14")
                    ]
                    change = int(faults[i] - faults[ref])
                    passed = (
                        max(ratios[:2]) <= 0.99
                        and max(ratios[2:]) <= 1.0
                        and change <= 0
                    )
                    if passed:
                        place["local_passes"].append([stamp, str(name)])
                    numbers = [rmse["whole"][i], rmse["whole"][ref], change, *ratios]
                    write.writerow(
                        [
                            stamp,
                            key,
                            name,
                            count,
                            total,
                            *[f"{v:.7g}" for v in numbers],
                            "pass" if passed else "miss",
                        ]
                    )
    dump("months", output)
    print(
        "Supported UTC issue month/bins:",
        sum(len(q["covered"]) for q in output.values()),
    )
    print(
        "Insufficient month/bins:", sum(len(q["insufficient"]) for q in output.values())
    )
    print(
        "Local comparisons passing primary criteria:",
        sum(len(q["local_passes"]) for q in output.values()),
    )


if __name__ == "__main__":
    inputs()
    flags()
