"""Read official map-service descriptions and weed out unsuitable records."""

from urllib.parse import urlsplit, parse_qs
from official import DWR
from field_sources import CACHE, read, catalog


def roots():
    info = read(CACHE / "crop-info.json")["result"]["results"]
    (pkg,) = [v for v in info if v["name"] == "statewide-crop-mapping"]
    for item in pkg["resources"]:
        if "Map Service" not in item["name"]:
            continue
        y = item["name"].split()[0]
        if y not in ("2016", "2018", "2019", "2020", "2021", "2022", "2023"):
            continue
        parsed = urlsplit(item["url"])
        assert parsed.hostname in ("www.arcgis.com", "arcgis.com")
        p = parse_qs(parsed.query)
        key = p.get("id", p.get("layers"))[0]
        assert len(key) == 32 and key.isalnum()
        path = "https://www.arcgis.com/sharing/rest/content/items/" + key + "?f=json"
        yield "map-" + y + ".json", path
    for k in (
        "Planning",
        "InlandWaters",
        "Elevation",
        "Structure",
        "Environment",
        "Boundary",
        "Utilities",
        "UtilitiesCommunication",
    ):
        if k in read(CACHE / "state-themes.json")["folders"]:
            yield "theme-" + k + ".json", DWR + k + "?f=json"


if __name__ == "__main__":
    for file, r, _ in catalog(roots(), ("www.arcgis.com", "gis.water.ca.gov")):
        if "services" in r:
            print(
                [
                    t["name"].split("/")[-1]
                    for t in r["services"]
                    if any(
                        k in t["name"].lower()
                        for k in (
                            "crop",
                            "drain",
                            "weir",
                            "pum",
                            "irrig",
                            "bound",
                            "levee",
                            "water",
                            "canal",
                            "topo",
                            "gate",
                            "lidar",
                            "ground",
                            "terrain",
                        )
                    )
                ][:36]
            )
        else:
            print(r["title"], r["type"], r["url"])
