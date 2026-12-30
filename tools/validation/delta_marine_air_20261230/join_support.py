"""Recount the first-day comparisons from the public timing receipts."""

from pathlib import Path

from fetch import load
from join_report import audit


def paired(cases, method, width, field):
    rows = []
    for day, values in cases.items():
        band = values[field]["scores"][width]["day1"]
        for place, r in band["sites"].items():
            if 2 * r["n"] >= band["possible"]:
                old = r["current"]["rmse"]
                new = r[method]["rmse"]
                rows.append((new / old, place, day))
    return len(rows), sum(x < 1 for x, _, _ in rows), sum(x > 1.05 for x, _, _ in rows), max(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    audit(root)
    cases = load(root / "join-scores.json")
    for width in ("1800", "900"):
        for field in ("air_temperature", "wind_speed"):
            for method in ("raw", "short", "aligned"):
                print(width, field, method, *paired(cases, method, width, field))
