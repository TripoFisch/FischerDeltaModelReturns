"""Recover the exact surrounding air grid from hash-checked inputs."""

from unittest.mock import patch
import numpy as np
from air_exchange import early, read, put
from daily_weather import YEARS, WEEK, ORIGINS, archive
import noaa_air

CORNERS = ((38.0, -122.0), (38.0, -121.5), (38.5, -122.0), (38.5, -121.5))
DEFAULT = np.array([0.18, 0.72, 0.02, 0.08])


def decode(t, receipt, phases):
    result = {}
    assert receipt["start"] == t
    for h in phases:
        previous = receipt["checks"][str(h)]
        if previous["status"] != "supported":
            continue
        # Reuse the full original validation and intercept only the four
        # grid values before interpolation. The receipt includes both hashes.
        import eccodes as ec

        original = ec.codes_get_elements
        seen = []

        def record(handle, k, ids):
            assert ids == [r * 720 + c for r in (104, 103) for c in (476, 477)]
            a = original(handle, k, ids)
            seen.append(np.array(a) - 273.15)
            return a

        with patch.object(ec, "codes_get_elements", record):
            current = noaa_air.audit(t, h)
        assert current == previous and len(seen) == 1
        assert abs(float(seen[0] @ DEFAULT) - current["air"]) < 1.0e-9
        result[h] = seen[0].tolist()
    assert (len(result) == len(phases)) == receipt["complete"]
    return result


def main():
    earlier = read("air-history.json")
    info = {}
    for y in (2021, 2022, *YEARS):
        short = y < 2023
        data = earlier if short else read(f"air-daily-{y}.json")
        dates = early(y) if short else ORIGINS[y]
        out = {}
        for t in dates:
            key = archive.date(t)
            out[key] = decode(t, data[key], WEEK[:3] if short else WEEK)
        count = sum(map(len, out.values()))
        info[str(y)] = dict(n=count, days=len(out))
        put(f"native-air-{y}.json", out)
        print(y, count, len(out))
    put("native-air.json", dict(corners=CORNERS, inputs=info))


if __name__ == "__main__":
    main()
