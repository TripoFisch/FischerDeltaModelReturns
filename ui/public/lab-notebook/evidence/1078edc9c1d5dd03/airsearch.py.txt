"""What independent topographic projects support this target?"""

from io import BytesIO
from urllib.parse import urlencode
from zipfile import ZipFile
import shapefile
from field_sources import ARCHIVE, read, HERE, public, sha, emit

TNM = "https://tnmaccess.nationalmap.gov/api/v1/products?"
INDEX = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/CA_Sacramento_DEM_2017_9368/tileindex_CA_Sacramento_DEM_2017.zip"
EXT = (-121.661, 38.667, -121.652, 38.672)


def run():
    frame = read(HERE / "frame.json")
    assert all(
        EXT[0] < x < EXT[2] and EXT[1] < y < EXT[3]
        for x, y in frame["positions"]["geo"]
    )
    path = ARCHIVE / "index.zip"
    with ZipFile(path) as z:
        assert sum(i.file_size for i in z.infolist()) < 1000000
        group = {
            i.rsplit(".", 1)[1]: BytesIO(z.read(i))
            for i in z.namelist()
            if i.endswith((".dbf", ".shp", ".shx"))
        }
    with shapefile.Reader(**group) as db:
        noaa = dict(
            url=INDEX,
            sha256=sha(path),
            count=len(db),
            extent=list(db.bbox),
            reaches_south_edge=db.bbox[3] >= EXT[1],
        )
    inventories = {}
    for key, ds in [
        ("dem", "Digital Elevation Model (DEM) 1 meter"),
        ("laser", "Lidar Point Cloud (LPC)"),
    ]:
        url = TNM + urlencode(
            dict(
                datasets=ds,
                bbox=",".join(str(v) for v in EXT),
                max=100,
                outputFormat="JSON",
            )
        )
        body, receipt = public(
            url, "edge-" + key + ".json", 1800000, ("tnmaccess.nationalmap.gov",)
        )
        assert body["total"] == len(body["items"]) < 100
        entries = [
            {
                k: r[k]
                for k in ("title", "publicationDate", "downloadURL", "boundingBox")
            }
            for r in body["items"]
        ]
        inventories[key] = dict(receipt, total=len(entries), items=entries)
    return dict(noaa=noaa, products=inventories, extent=EXT)


if __name__ == "__main__":
    r = run()
    print(r["noaa"])
    for k, v in r["products"].items():
        print(k, v["total"], [i["title"] for i in v["items"]][:14])
    emit(r, "survey")
