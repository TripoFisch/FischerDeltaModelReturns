"""Read only public engineering evidence for the Bradmoor design registration."""
import json
from fetch_labels import field
from marsh import MC,sha

sources={
    "project.pdf":"https://neet.ecoatlas.org/upfiles/6548/Bradmoor%20and%20Arnold%20Monitoring%20Plan_AMMP_BradArnold_January2021.pdf",
    "permit.pdf":"https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=193439",
    "orthophoto.jpg":"https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.941,38.168,-121.893,38.206&bboxSR=4326&imageSR=3857&size=895,901&format=jpg&f=image",
}


def main():
    receipt={}
    directory=MC/"registration"
    directory.mkdir(exist_ok=True)
    for name,url in sources.items():
        path=directory/name
        data=field(path,url,41000000)
        kind=b"%PDF-" if name.endswith("pdf") else b"\xff\xd8"
        good=data.startswith(kind)
        receipt[name]=dict(url=url,available=good,bytes=len(data),sha256=sha(path) if good else None)
        print(name,good,len(data))
    (directory/"receipt.json").write_text(json.dumps(receipt,indent=1))


if __name__=="__main__":
    main()
