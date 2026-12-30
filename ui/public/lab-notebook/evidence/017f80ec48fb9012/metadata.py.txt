"""Read ground metadata only from the source archive."""

import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from xml.etree import ElementTree


def candidates(v):
    u = v["downloadURL"]
    assert u.startswith("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/")
    prefix, name = u.split("/TIFF/")
    for folder in ("metadata", "Metadata", "TIFF"):
        yield prefix + "/" + folder + "/" + name.replace(".tif", ".xml")
    yield "https://prd-tnm.s3.amazonaws.com/?" + urlencode(
        {
            "list-type": 2,
            "prefix": prefix.split(".com/")[1] + "/",
            "delimiter": "/",
            "max-keys": 30,
        }
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    root = Path(sys.argv[1])
    x = json.loads((root / "dem.json").read_bytes())["items"][0]
    print(x["urls"] if "urls" in x else list(x))
    for i, u in enumerate(candidates(x)):
        p = root / ("metadata" + str(i) + ".xml")
        try:
            if not p.exists():
                with urlopen(u, timeout=5) as r:
                    b = r.read(2000000)
                assert len(b) < 2000000
                with p.open("xb") as f:
                    f.write(b)
            a = ElementTree.fromstring(p.read_bytes())
            for e in a.iter():
                if e.tag.split("}")[-1] in (
                    "altdatum",
                    "altunits",
                    "begdate",
                    "enddate",
                    "altres",
                    "Prefix",
                    "altenc",
                    "altunit",
                    "vertdef",
                ):
                    print(e.tag, e.text)
            print(u, p.stat().st_size)
            break
        except OSError as e:
            print(i, type(e).__name__)
