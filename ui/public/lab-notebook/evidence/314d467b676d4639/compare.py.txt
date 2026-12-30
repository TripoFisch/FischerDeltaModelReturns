"""Pair only dates and supports from the frozen historical material."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAD = HERE.with_name("flooded_ground")
SCL = HERE.with_name("water_support_20261230") / "hull-results.json"
GRID = HERE.with_name("mccormack_flood_order_20261230") / "rank.json"


def compare():
    optical = json.loads(SCL.read_bytes())["acquisitions"]
    ground = json.loads(GRID.read_bytes())
    table = (RAD / "README.md").read_text()
    historic = json.loads((RAD / "results.json").read_bytes())
    assert "Old binary-only mosaics" in table
    passes = historic["passes"]
    rows = re.findall(
        r"^\| (2025-\d\d-\d\d \d\d:\d\d) \|",
        table.split("439 cells:", 1)[1].split("\n\n", 2)[1],
        re.MULTILINE,
    )
    clock = [
        datetime.strptime(t, "%Y-%m-%d %H:%M").replace(tzinfo=UTC).timestamp()
        for t in rows
    ]
    assert historic["area"] == "mccormack_williamson"
    area = ground["meta"]["dx"] ** 2 / 1e6
    out = {
        "source_hashes": {
            p.parent.name + "/" + p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [RAD / "results.json", RAD / "README.md", SCL, GRID]
        }
    }
    out["supports"] = {
        "published_summary": len(passes),
        "published_cells": historic["block"]["cells"],
        "historical_text": len(clock),
        "historical_cells": 439,
        "historical_km2": 439 * area,
        "study_cells": ground["meta"]["cells"],
        "study_km2": area * ground["meta"]["cells"],
    }
    out["coincident_times"] = []
    for day, item in sorted(optical.items()):
        t = datetime.fromisoformat(item["time"]).timestamp()
        cell = ground["cells"][4][day]
        pairs = [p for p in passes if abs(t - p["t"]) <= 72 * 3600]
        out["coincident_times"].append(
            {
                "scene": day,
                "optical_utc": item["time"],
                "valid_cells": cell["use"],
                "unknown_cells": ground["meta"]["cells"] - cell["use"],
                "centre_majority_km2": area * cell["wet"],
                "fraction_area_km2": area * cell["wet_fraction_sum"],
                "closest_summary_hours": round(
                    min(abs(t - p["t"]) / 3600 for p in passes), 3
                ),
                "summary_within_24h": sum(abs(t - p["t"]) <= 86400 for p in pairs),
                "summary_within_72h": [p["when"] for p in pairs],
                "historical_text_within_24h": sum(abs(t - u) <= 86400 for u in clock),
                "historical_text_within_72h": sum(
                    abs(t - u) <= 3 * 86400 for u in clock
                ),
            }
        )
    out["decision"] = {
        "qualified_pairs": 0,
        "reason": "No original WTR classes and source mask receipts for either historical aggregate. Aggregate legacy scores are excluded.",
    }
    return out


if __name__ == "__main__":
    print(json.dumps(compare(), indent=1))
