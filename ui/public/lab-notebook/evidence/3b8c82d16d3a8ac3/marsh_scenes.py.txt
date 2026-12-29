"""Re-use the exact source bands, with a new crop near Jersey Island."""

from pathlib import Path
import os, json
import satellite as s

BOX = (-121.746, 37.984, -121.610, 38.039)
BASE = Path(os.environ["SCR"])
FOLDER = BASE / "jersey"

if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    sources = json.loads((BASE / "scenes.json").read_text())
    features = []
    for key, f in sources["selected"].items():
        fields = {
            k: {"href": m["url"], "raster:bands": [m["metadata"]]}
            for k, m in f["fields"].items()
        }
        features.append(
            dict(
                id=key,
                properties={"datetime": f["time"], "eo:cloud_cover": f["cover"]},
                assets=fields,
            )
        )
    s.AREA = BOX
    s.ROOT = FOLDER
    s.pull(dict(features=features))
