"""Read only the two named public district polygons containing New Hope's seed."""

from agencies import get, urlencode

services = {
    "county": (
        "767bf13edd4e47cbb835e0f6bf967f9a",
        "GQhSReJEO6f7tsvy/arcgis/rest/services/ReclamationDistricts",
        "RD_NUMBER,RD_SHORT,RD_PLACE",
    ),
    "mirror": (
        "3274027f7e524136ad8bd330c6d6763f",
        "SCn6czzcqKAFwdGU/arcgis/rest/services/Reclamation_Districts_LMA_Flood_Protection",
        "LMA_Code,LMA_Name,LMA_Placename,Boundary_source,Date_Data_Applies_To",
    ),
}


def url(key):
    id, path, fields = services[key]
    return (
        "https://services2.arcgis.com/"
        + path
        + "/FeatureServer/0/query?"
        + urlencode(
            dict(
                geometry="-121.465,38.225",
                geometryType="esriGeometryPoint",
                inSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outSR=4326,
                returnGeometry="true",
                outFields=fields,
                f="geojson",
            )
        )
    )


def entries(key):
    return get(url(key), key + ".geojson")["features"]


if __name__ == "__main__":
    for label in services:
        data = entries(label)
        print(label, len(data), [r["properties"] for r in data[:3]])
