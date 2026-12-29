"""Download bounded static aerial references. Raw scenes stay off GitHub."""

from satellite import ROOT, json, requests, hashlib
from PIL import Image

SOURCES = {
    "wildlife": (
        "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/"
        "NAIP_2022/ImageServer/exportImage",
        "-121.857,38.009,-121.746,38.066",
        "1080,705",
    ),
    "usgs": (
        "https://basemap.nationalmap.gov/arcgis/rest/services/"
        "USGSImageryOnly/MapServer/export",
        "-121.807,38.013,-121.751,38.043",
        "1152,783",
    ),
}


if __name__ == "__main__":
    records = {}
    for key, (url, box, size) in SOURCES.items():
        # Use the supplied aspect ratio for visual inspection only.
        # ArcGIS may expand the extent. No affine inference from the JPEG.
        q = url + f"?bbox={box}&bboxSR=4326&imageSR=3857&size={size}&format=jpg&f=image"
        r = requests.get(q, timeout=60)
        r.raise_for_status()
        file = ROOT / (key + ".jpg")
        if not r.content.startswith(b"\xff\xd8"):
            raise ValueError((key, r.content[:50]))
        file.write_bytes(r.content)
        img = Image.open(file)
        assert ",".join(map(str, img.size)) == size
        records[key] = dict(
            url=q, sha256=hashlib.sha256(r.content).hexdigest(), size=img.size
        )
        print(key, img.size)
        (ROOT / "aerial.json").write_text(json.dumps(records, indent=2) + "\n")
