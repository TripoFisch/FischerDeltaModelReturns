"""Cache the local public USGS geometry only on the research guest."""

from fdmr_adapters import nhd
import json
from pathlib import Path
import hashlib
import sys
from urllib.request import urlopen


def inspect(root):
    records = {}
    box = (-121.432, 38.231, -121.415, 38.247)

    def cache(url):
        key = hashlib.sha256(url.encode()).hexdigest()
        path = root / (key + ".geojson")
        if not path.exists():
            with urlopen(url, timeout=105) as f:
                raw = f.read(24_000_000)
                assert len(raw) < 24_000_000
                assert "features" in json.loads(raw)
                path.write_bytes(raw)
        raw = path.read_bytes()
        records[key] = dict(
            url=url,
            sha256=hashlib.sha256(raw).hexdigest(),
            features=len(json.loads(raw)["features"]),
        )
        return json.loads(raw)

    parts = nhd.water_areas(box, cache)
    river = nhd.flowlines(["Mokelumne River"], box, cache)
    return records, river, parts


if __name__ == "__main__":
    records, line, parts = inspect(Path(sys.argv[1]))
    print(len(line), len(parts))
    Path(__file__).with_name("survey.json").write_text(
        json.dumps(records, indent=2) + "\n"
    )
