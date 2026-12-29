"""Station-level archived temperature and donor weather clock checks."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

from seasonal_inputs import (
    A8,
    DATES,
    SITES,
    SL,
    air_points,
    get_weather,
    lock,
    previous,
    put,
    read,
    sha,
)
from seasonal_weather import url


def main():
    key = lock("forcing.sha256")
    source = read("weather")
    assert source["bytes"] <= source["cap"] <= 350000000
    receipts = {r["private"]: r for r in source["files"]}
    result = {
        "identity": key,
        "weather": sha(Path("weather.json").read_bytes()),
        "columns": ["bilinear", "nearest"],
        "kind": "GEFSv12 retrospectively generated control member",
        "cases": {},
    }
    coords = {s: previous(s) for s in SITES}
    for date in DATES:
        case = result["cases"][date] = {"fields": [], "supported": False}
        parts = {s: {} for s in SITES}
        duplicates = {s: {} for s in SITES}
        for period in get_weather.NAMES:
            _, p, _ = url(date, period)
            if not receipts.get(p.name, {}).get("complete"):
                continue
            with patch.object(air_points, "path", url):
                meta, values = air_points.field(date, period, coords, source)
            assert min(meta["clock"]) >= 0 and np.min(np.diff(meta["clock"])) > 0
            case["fields"].append(meta)
            for site, series in values.items():
                for lead, pair in zip(meta["clock"], series, strict=True):
                    if lead > 336:
                        continue
                    if lead in parts[site]:
                        duplicates[site][str(lead)] = (
                            pair - parts[site][lead]
                        ).tolist()
                    else:
                        parts[site][lead] = pair.tolist()
        lead = sorted(parts[SL])
        assert lead == sorted(parts[A8])
        case.update(lead_hours=lead, overlap=duplicates)
        case["supported"] = bool(
            lead and max(np.diff([0, *lead])) <= 6 and lead[-1] == 336
        )
        if case["supported"]:
            case["series"] = {site: [v[h] for h in lead] for site, v in parts.items()}
            case["day10_step_240h_to_246h_C"] = {
                s: (np.array(v[246]) - v[240]).tolist() for s, v in parts.items()
            }
        print(
            date,
            "support",
            case["supported"],
            "hours",
            len(lead),
            "overlap",
            list(duplicates[A8]),
        )
    put(Path("forcing.json"), result)


if __name__ == "__main__":
    main()
