"""Archive release metadata. Only the two DEM surveys in the registered search."""

import json
import re
from xml.etree import ElementTree as ET
from surveys import ROOT, read


def files():
    data = json.loads((ROOT / "dem.json").read_bytes())
    assert data["total"] == len(data["items"]) == 4
    return {r["downloadURL"].split("/")[-1][:-4]: r for r in data["items"]}


def resources(item):
    url = item["downloadURL"]
    assert url.startswith(
        "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/"
    ) and url.endswith(".tif")
    prefix, name = url.split("/TIFF/")
    assert name.count("/") == 0 and name.endswith(".tif")
    for folder in ["metadata", "Metadata", "TIFF"]:
        yield prefix + "/" + folder + "/" + name[:-4] + ".xml"


if __name__ == "__main__":
    for name, row in files().items():
        print(name, row["boundingBox"], row["publicationDate"])
        for url in resources(row):
            try:
                xml = read(url, name + ".xml")
                root = ET.fromstring(xml)
                tags = (
                    "begdate",
                    "enddate",
                    "altunits",
                    "altdatum",
                    "caldate",
                    "begdate",
                    "enddate",
                    "altres",
                    "placekey",
                    "abstract",
                )
                for e in root.iter():
                    if e.tag.split("}")[-1] in tags and e.text and e.tag != "placekey":
                        print(e.tag, " ".join(e.text.split())[:310])
                break
            except (ValueError, KeyError, AssertionError, OSError) as e:
                print(name, type(e).__name__, getattr(e, "code", None))
    for line in (ROOT / "dem.html").read_text().splitlines():
        if re.search("delta|sacramento|joaquin", line, re.I) and "CA" in line:
            print(line[:120])
