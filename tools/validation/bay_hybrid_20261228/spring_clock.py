"""Issue clocks and selection sealed before testing late spring."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
import sys
import hashlib
from air_exchange import read, put
from noaa_air import H, archive, capture, audit, LEADS, HERE

FIRST = int(datetime(2026, 5, 26, 8, tzinfo=UTC).timestamp())
STARTS = [FIRST + i * 24 * H for i in range(22)]


def lock():
    s = read("weather-fortnight.json")["groups"]
    assert len(s) == 12
    assert all(c["safe"] for v in s.values() for c in v["checks"]["smooth"].values())
    names = "extended_heat.py weather-fortnight.json weather-choice.json air-weights.json weather-fits.json spring_clock.py thermal_years.py".split()
    return dict(
        method="smooth",
        starts=STARTS,
        sha256={k: hashlib.sha256((HERE / k).read_bytes()).hexdigest() for k in names},
    )


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        assert not (HERE / "spring-choice.json").exists()
        put("spring-choice.json", lock())
    else:
        assert lock() == read("spring-choice.json")
        if sys.argv[1] == "collect":
            with ThreadPoolExecutor(max_workers=5) as pool:
                for t in STARTS:
                    a = list(pool.map(lambda h: capture(t, h), LEADS))
                    print(archive.date(t), len(a), a[0])
        else:
            records = {}
            for t in STARTS:
                raw = {str(h): audit(t, h) for h in LEADS}
                records[archive.date(t)] = dict(
                    start=t,
                    source_issue=t - 20 * H,
                    checks=raw,
                    complete=all(v["status"] == "supported" for v in raw.values()),
                )
            put("spring-inputs.json", records)
            n = sum(z["complete"] for z in records.values())
            print("eligible", n)
            assert n >= 20
