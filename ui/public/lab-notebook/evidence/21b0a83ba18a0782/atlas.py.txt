"""Make registry omissions explicit. Offline replay never renews a failed response."""

from datetime import datetime, timezone
from field_sources import CACHE, HERE, sha, emit, read
from official import candidates as begin
from directories import roots
from layers import candidates as layers


def run():
    all_records = {}
    for fn in (begin, roots, layers):
        for key, uri in fn():
            p = CACHE / key
            if not p.exists():
                assert key in ("map-2019.json", "map-2018.json", "map-2016.json")
                all_records[key] = dict(
                    url=uri, unavailable="metadata did not pass source checks"
                )
                continue
            raw = read(p)
            entry = all_records[key] = dict(url=uri, sha256=sha(p))
            if key.startswith("theme-"):
                entry["services"] = len(raw["services"])
            if key.startswith("map-"):
                entry["service"] = raw["title"]
                entry["registered"] = datetime.fromtimestamp(
                    raw["created"] / 1000.0, timezone.utc
                ).isoformat()
                entry["before"] = entry["registered"][:10] < "2023-02-13"
            if key.startswith("paddock-"):
                entry["units"] = raw.get("geometryType")
                entry["revision"] = raw["name"]
            if key.startswith("crops-"):
                entry["epsg"] = raw["spatialReference"]["latestWkid"]
    network = read(HERE / "controls.json")["source"]
    return dict(
        agency=all_records,
        observations=sha(HERE / "controls.json"),
        controls={k: v["count"] for k, v in network.items() if k.startswith("county-")},
        previous=sha(HERE / "land.json"),
    )


if __name__ == "__main__":
    out = run()
    print(out["controls"])
    print("unavailable", [n for n, v in out["agency"].items() if "unavailable" in v])
    emit(out, "atlas")
