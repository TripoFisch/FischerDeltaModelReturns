"""Read paired NAIP views of the western edge of the Montezuma Wetlands restoration."""
import json
from marsh import MC,sha
from fetch_labels import field

DIR=MC/"registration"
REG="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_"
TAIL="/ImageServer/exportImage?bbox=-121.906,38.065,-121.841,38.116&bboxSR=4326&imageSR=3857&size=1340,1340&format=jpg&f=image"


def main():
    receipt={}
    for year in (2022,2020):
        loc=DIR/("east"+str(year)+".jpg")
        url=REG+str(year)+TAIL
        data=field(loc,url,3500000)
        print(year,len(data))
        if not data.startswith(b"\xff\xd8"):
            print(str(data[:160]))
            continue
        receipt[loc.name]=dict(url=url,sha256=sha(loc),bytes=len(data))
    (DIR/"east-photos.json").write_text(json.dumps(receipt,indent=1))


if __name__=="__main__":
    main()
