"""Official California land and hydrology catalogue discovery."""

from urllib.parse import urlencode
from field_sources import catalog

DWR = "https://gis.water.ca.gov/arcgis/rest/services/"
CNRA = "https://data.cnra.ca.gov/api/3/action/"


def candidates():
    yield (
        "crop-info.json",
        CNRA + "package_search?" + urlencode(dict(q="statewide crop mapping", rows=5)),
    )
    yield "state-themes.json", DWR + "?f=json"


if __name__ == "__main__":
    for file, r, _ in catalog(candidates()):
        if "result" in r:
            for v in r["result"]["results"]:
                print(
                    v["name"],
                    [
                        (x["name"][:75], x["url"][:120])
                        for x in v["resources"]
                        if "rest/services" in x["url"]
                    ][-10:],
                )
        else:
            print(r["folders"])
