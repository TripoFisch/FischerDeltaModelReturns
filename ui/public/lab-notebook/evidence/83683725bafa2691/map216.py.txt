import sys
from sources216 import HERE

sys.path.append(str(HERE.parent / "hope216_geometry_20261230"))
from agencies import get, urlencode as urlencode

schema = "https://mapservices.weather.noaa.gov/eventdriven/rest/services/water/riv_gauges/MapServer"
county = "https://services2.arcgis.com/RETsakmE0SJfZXCd/arcgis/rest/services/Flood_Mapping_OES/FeatureServer"


def layer_info():
    for suffix, url in [
        ("n0", schema + "/0?f=json"),
        ("n2", schema + "/2?f=json"),
        ("yolo", county + "?f=json"),
    ]:
        try:
            x = get(url, "mapschema-" + suffix + ".json")
            print(
                suffix,
                x.get("name", ""),
                [y["name"] for y in x.get("fields", [])][:66],
                [(y["id"], y["name"][:39]) for y in x.get("layers", [])][:20],
            )
        except (OSError, ValueError, AssertionError) as e:
            print(type(e).__name__, getattr(e, "code", None))


if __name__ == "__main__":
    layer_info()
