"""One public station record and one public USDA orthophoto."""

from urllib.parse import urlencode
from fetch_labels import field
from sherman import SCR, save
import hashlib
from datetime import datetime, timezone

bbox = [582200, 4222850, 583500, 4224150]
service = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage"
query = urlencode(
    dict(
        bbox=",".join(map(str, bbox)),
        bboxSR=26910,
        imageSR=26910,
        size="1080,1080",
        format="jpg",
        f="image",
    ),
    safe=",",
)


def obtain():
    out = dict(bbox=bbox, crs=26910, date=datetime.now(timezone.utc).isoformat())
    for file, url in [
        ("hunter.jpg", service + "?" + query),
        ("hun.html", "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HUN"),
    ]:
        data = field(SCR / file, url, 4500000)
        out[file] = dict(
            url=url, length=len(data), sha256=hashlib.sha256(data).hexdigest()
        )
        print(file, len(data), data[:12])
    save("hunter-sources.json", out)


if __name__ == "__main__":
    obtain()
