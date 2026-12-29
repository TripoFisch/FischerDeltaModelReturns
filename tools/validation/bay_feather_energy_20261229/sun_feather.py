"""Archived six-hour downward solar forecasts over the Feather River."""

import sys
from datetime import UTC, datetime

import numpy as np
from rasterio.io import MemoryFile
from rasterio.windows import Window

from feather_inputs import CACHE, HY, WEATHER, YEARS, H, read, retrieve, save

LEADS = [24 * i + j for i in range(15) for j in (6, 12, 18)]
COORDINATES = {
    "riffle": (39.468, -121.597),
    "afterbay": (39.49, -121.64),
    "lower": (39.403, -121.62),
    "gridley": (39.367, -121.647),
}
LIMIT = 80_000_000


def original(y, d):
    assert y in YEARS[2:] and d in WEATHER
    key = str(y) + d
    if d == "0609":
        q = read("spring-inputs" if y == 2026 else "may-air-" + str(y), HY)[key]
    else:
        q = read("air-daily-" + str(y), HY)[key]
        q2 = read("air-extra-" + str(y), HY)[key]
        assert q2["source_issue"] == q["source_issue"] and q2["complete"]
        q["checks"].update(q2["checks"])
    t = int(datetime.strptime(key, "%Y%m%d").replace(hour=8, tzinfo=UTC).timestamp())
    assert q["start"] == t and q["source_issue"] == t - 20 * H and q["complete"]
    return q


def energy(path, issue, lead, probe=False):
    raw = path.read_bytes()
    assert int.from_bytes(raw[8:16], "big") == len(raw)
    with MemoryFile(raw, ext=".grb2") as data, data.open() as g:
        info = g.tags(1)
        if probe:
            print(info)
        assert g.count == 1 and g.shape == (361, 720) and g.res == (0.5, 0.5)
        assert info["GRIB_ELEMENT"] == "DSWRF"
        assert int(info["GRIB_REF_TIME"]) == issue
        assert int(info["GRIB_VALID_TIME"]) == issue + lead * H
        assert info["GRIB_UNIT"] == "[W/(m^2)]"
        r, c = g.index(-122, 40)
        band = g.read(1, window=Window(c, r, 3, 4))
        assert g.xy(r, c) == (-122, 40)

        def sample(y, x):
            iy, ix = (40 - y) * 2, (x + 122) * 2
            a, b = int(iy), int(ix)
            wx, wy = ix - b, iy - a
            return float(
                np.array([1 - wy, wy])
                @ band[a : a + 2, b : b + 2]
                @ np.array([1 - wx, wx])
            )

        fields = [sample(*v) for v in COORDINATES.values()]
        assert min(fields) >= 0 and max(fields) < 1500
        return fields


def field(day, raw, lead, probe=False):
    q = raw["checks"][str(lead)]
    assert q["lead"] == lead and q["status"] == "supported"
    p, meta = retrieve(f"i-{day}-{lead}", q["url"] + ".idx")
    assert (
        meta["sha256"] == q["index"]["sha256"]
        and meta["modified"] == q["index"]["modified"]
    )
    rows = p.read_text().splitlines()
    [j] = [i for i, text in enumerate(rows) if ":DSWRF:surface:" in text]
    assert f":{lead - 6}-{lead} hour ave fcst:" in rows[j]
    span = [int(rows[i].split(":")[1]) for i in (j, j + 1)]
    name = f"sw-{day}-{lead}"
    if not (CACHE / (name + ".bin")).exists():
        used = sum(f.stat().st_size for f in CACHE.glob("sw-*.bin"))
        if used + span[1] - span[0] > LIMIT:
            raise RuntimeError("radiation byte limit")
    source, receipt = retrieve(name, q["url"], span)
    issue = raw["source_issue"]
    assert receipt["modified"] == q["field"]["modified"]
    assert issue <= min(receipt["modified"], meta["modified"])
    assert max(receipt["modified"], meta["modified"]) <= raw["start"]
    values = energy(source, issue, lead, probe)
    return {"index": meta, "field": receipt, "descriptor": rows[j], "values": values}


def run(y, d):
    key = str(y) + d
    rows = original(y, d)
    fields = {}
    for n in LEADS:
        try:
            fields[n] = field(key, rows, n)
        except RuntimeError as exc:
            if str(exc) != "radiation byte limit" or key != "20260831":
                raise
            _, index = retrieve(f"i-{key}-{n}", rows["checks"][str(n)]["url"] + ".idx")
            octets = sum(p.stat().st_size for p in CACHE.glob("sw-*.bin"))
            assert octets <= LIMIT and len(fields) == 2
            save(
                "unsupported-" + key,
                {
                    "reason": "field byte limit",
                    "limit": LIMIT,
                    "bytes_used": octets,
                    "launch": rows["start"],
                    "cycle": rows["source_issue"],
                    "required": len(LEADS),
                    "retained": fields,
                    "unavailable_from_lead": n,
                    "last_index": index,
                },
            )
            print(
                key,
                "excluded incomplete radiation",
                len(fields),
                len(LEADS),
                flush=True,
            )
            return
    save(
        "supplied-" + key,
        {
            "locations": COORDINATES,
            "launch": rows["start"],
            "cycle": rows["source_issue"],
            "records": fields,
        },
    )
    print(
        key, len(fields), sum(v["field"]["bytes"] for v in fields.values()), flush=True
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["probe"]:
        print(field("20230701", original(2023, "0701"), 30, True)["values"])
    else:
        for d in sys.argv[2:]:
            run(int(sys.argv[1]), d)
