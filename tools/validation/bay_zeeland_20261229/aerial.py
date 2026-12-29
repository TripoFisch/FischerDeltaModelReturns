"""Public orthophoto identity and an independent, private visual check."""

from urllib.parse import urlencode
from xml.etree import ElementTree

from collect import LAB, read_one, save

URL = "https://service.pdok.nl/hwh/luchtfotorgb/wms/v1_0?"


def index():
    target = LAB / "aerial.xml"
    result = read_one(
        URL + urlencode({"service": "WMS", "request": "GetCapabilities"}),
        target,
        limit=1_000_000,
    )
    if result.get("failure"):
        save(result, "imagery-index")
        return
    catalog = ElementTree.fromstring(target.read_bytes())
    names = [s.text for s in catalog.findall(".//{*}Layer/{*}Name")]
    result["candidate_layers"] = [v for v in names if "2019" in v or "2020" in v]
    save(result, "imagery-index")
    print(result["candidate_layers"])


if __name__ == "__main__":
    index()
