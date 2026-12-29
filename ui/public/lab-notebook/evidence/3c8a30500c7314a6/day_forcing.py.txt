"""Use the Wednesday long files solely through lead 336. No scoring here."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

from day_archive import DAYS, LATE, source
from seasonal_inputs import SITES, air_points, lock, previous, put, read
from seasonal_weather import url


def main():
    original = read("weather")
    extra = read("additional")
    lean = read("forcing")
    key = lock("wednesday.sha256")
    out = {
        "identity": key,
        "kind": "GEFSv12 retrospective control temperature at 2 m",
        "cases": {},
    }
    coords = {s: previous(s) for s in SITES}
    for date in DAYS:
        assert not lean["cases"][date]["supported"]
        case = out["cases"][date] = {"fields": [], "supported": False}
        data = {s: {} for s in SITES}
        duplicates = []
        for period in ("1-10", LATE):
            old = date == DAYS[0] and period == "1-10"
            origin = original if old else extra
            locator = url if old else source
            addr, _p, _ = locator(date, period)
            if not any(
                item["url"] == addr and item["complete"] for item in origin["files"]
            ):
                continue
            with patch.object(air_points, "path", locator):
                meta, raw = air_points.field(date, period, coords, origin)
            lead = meta["clock"]
            assert min(lead) > 0 and min(np.diff(lead)) > 0
            assert lead[-1] == (840 if period == LATE else 240)
            case["fields"].append(meta)
            for j, h in enumerate(lead):
                if h > 336:
                    continue
                if h in data[SITES[0]]:
                    duplicates.append(h)
                    continue
                for s in SITES:
                    data[s][h] = raw[s][j].tolist()
        used = sorted(data[SITES[0]])
        case.update(lead_hours=used, overlap=duplicates)
        assert all(used == sorted(v) for v in data.values())
        case["supported"] = bool(
            used and used[-1] == 336 and max(np.diff([0, *used])) <= 6
        )
        if case["supported"]:
            case["series"] = {s: [data[s][h] for h in used] for s in SITES}
            case["day10_step_240h_to_246h_C"] = {
                s: (np.array(v[246]) - v[240]).tolist() for s, v in data.items()
            }
        print(date, len(used), case["supported"], duplicates)
    put(Path("wednesday.json"), out)


if __name__ == "__main__":
    main()
