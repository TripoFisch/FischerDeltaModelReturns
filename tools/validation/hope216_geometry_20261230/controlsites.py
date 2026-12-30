from agencies import get, urlencode

sites = {
    "levee": "FiaPA4ga0iQKduv3/arcgis/rest/services/NLD2_PUBLIC_v1",
    "rail": "GQhSReJEO6f7tsvy/arcgis/rest/services/Railroads",
    "road": "GQhSReJEO6f7tsvy/arcgis/rest/services/January2019MasterStreetInventory",
    "drain": "GQhSReJEO6f7tsvy/arcgis/rest/services/CrossDrains",
}


def service(layer):
    return "https://services2.arcgis.com/" + sites[layer] + "/FeatureServer"


def inventory():
    for name in sites:
        data = get(service(name) + "?f=json", name + "-layers.json")
        print(name, [(d["id"], d["name"]) for d in data["layers"]])


layers = {
    "levee": ("levee", 7),
    "rail": ("rail", 0),
    "road": ("road", 0),
    "drain": ("drain", 0),
    "pump": ("levee", 4),
    "gate": ("levee", 3),
    "embankment": ("levee", 10),
}


def url(key):
    name, index = layers[key]
    return (
        service(name)
        + "/"
        + str(index)
        + "/query?"
        + urlencode(
            dict(
                geometry="-121.51,38.19,-121.41,38.27",
                geometryType="esriGeometryEnvelope",
                inSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outSR=4326,
                returnGeometry="true",
                outFields="",
                f="geojson",
            )
        )
    )


def download():
    for key in layers:
        try:
            raw = get(url(key), key + ".geojson")
            print(
                key,
                len(raw["features"]),
                raw.get("properties", {}).get("exceededTransferLimit"),
                {v["geometry"]["type"] for v in raw["features"]},
            )
        except (AssertionError, OSError, ValueError) as e:
            print(key, type(e).__name__)


if __name__ == "__main__":
    inventory()
    download()
