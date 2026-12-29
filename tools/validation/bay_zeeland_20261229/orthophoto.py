"""A public 2019 orthophoto for private interpretation, never copied to Git."""

import json
from pathlib import Path
from urllib.parse import urlencode

from aerial import URL
from collect import LAB, read_one, save

LAYER = "2019_ortho25"


def photo(name, bounds, width, height):
    assert (
        LAYER in json.loads(Path("imagery-index.json").read_bytes())["candidate_layers"]
    )
    assert width <= 1800 and height <= 1400
    params = {
        "SERVICE": "WMS",
        "VERSION": "1.3.0",
        "REQUEST": "GetMap",
        "LAYERS": LAYER,
        "STYLES": "",
        "CRS": "EPSG:28992",
        "BBOX": ",".join(map(str, bounds)),
        "WIDTH": width,
        "HEIGHT": height,
        "FORMAT": "image/jpeg",
    }
    ticket = read_one(URL + urlencode(params), LAB / (name + ".jpg"), limit=4_000_000)
    save({"request": params, "ticket": ticket}, name)
    if "failure" not in ticket:
        assert "image/jpeg" in ticket["content_type"]


if __name__ == "__main__":
    photo("orthophoto", (35000, 382000, 77000, 412500), 1680, 1220)
