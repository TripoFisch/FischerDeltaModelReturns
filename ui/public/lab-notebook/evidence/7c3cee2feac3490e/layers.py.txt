"""Read only map service and layer metadata for DWR crop maps."""

from field_sources import CACHE, read, catalog

YEARS = range(2020, 2024)


def available():
    for y in YEARS:
        item = read(CACHE / f"map-{y}.json")
        path = item["url"]
        assert item["access"] == "public" and item["type"] == "Map Service"
        assert path.endswith("/Planning/i15_Crop_Mapping_" + str(y) + "/MapServer")
        assert path.startswith(
            "https://utility.arcgis.com/usrsvcs/servers/"
            + item["id"]
            + "/rest/services/"
        )
        yield y, path


def candidates():
    for year, path in available():
        yield f"crops-{year}.json", path + "?f=json"
        file = CACHE / f"crops-{year}.json"
        if not file.exists():
            continue
        for layer in read(file)["layers"][:3]:
            if layer.get("subLayerIds"):
                continue
            k = layer["id"]
            yield f"paddock-{year}-{k}.json", path + "/" + str(k) + "?f=json"


if __name__ == "__main__":
    for file, r, _ in catalog(candidates(), ("utility.arcgis.com",)):
        if "layers" in r:
            print(
                r["spatialReference"], [(k["id"], k["name"]) for k in r["layers"][:8]]
            )
        else:
            print(r["name"], r["geometryType"], [k["name"] for k in r["fields"]][:32])
