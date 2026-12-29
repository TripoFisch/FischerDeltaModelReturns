"""Fetch a single independent regional view to connect the fixed western gauge windows."""
from marsh import MC,sha
from fetch_labels import field
import json
URL="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.130,38.115,-122.015,38.208&bboxSR=4326&imageSR=3857&size=1460,1500&format=jpg&f=image"
WORK=MC/"registration"


if __name__=="__main__":
    path=WORK/"western-marsh.jpg"
    data=field(path,URL,4400000)
    assert data[:2]==b"\xff\xd8"
    record=dict(url=URL,bytes=len(data),sha256=sha(path))
    (WORK/"western-marsh.json").write_text(json.dumps(record))
    print(record)
