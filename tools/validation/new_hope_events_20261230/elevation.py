"""Modern USGS 3DEP surface, requested at square angular pixels."""

import json
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
import sys
import hashlib

ROOT = Path(sys.argv[1])
HERE = Path(__file__).parent
BBOX = (-121.51, 38.19, -121.41, 38.27)
BASE = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
params = dict(
    bbox=",".join(map(str, BBOX)),
    bboxSR=4326,
    imageSR=4326,
    size="1000,800",
    format="tiff",
    pixelType="F32",
    noData=-9999.0,
    interpolation="RSP_BilinearInterpolation",
    f="image",
)
url = BASE + "?" + urlencode(params)
path = ROOT / "terrain.tif"
if __name__ == "__main__":
    if not path.exists():
        with urlopen(url, timeout=60) as fd:
            raw = fd.read(12_000_000)
            assert len(raw) < 12_000_000 and raw[:2] in {b"II", b"MM"}
        path.write_bytes(raw)
    report = dict(url=url, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(report)
    (HERE / "elevation.json").write_text(json.dumps(report, indent=2) + "\n")
