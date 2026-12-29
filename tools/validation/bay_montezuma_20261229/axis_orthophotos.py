"""Small read-only orthophoto inspections. Request square tiles exactly aligned to the projected axes."""
from datetime import datetime,timezone
import json
from urllib.parse import urlencode

from fetch_labels import field
from axis_dwr import ROOT
from marsh import HERE,save,sha

SERVICE="https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer"
SOURCE=HERE/"bend-memory.json"
CODES=(511,512,522,465,476,477)


def tile(k,reach):
    q=reach["levels"]["1.0"]
    p=max((q["positive"],q["negative"]),key=lambda t:abs(t["coefficient"]))
    x,y=[round(p[t]) for t in ("east","north")]
    half=500 if k not in (476,477) else 300
    bbox=[x-half,y-half,x+half,y+half]
    n=760
    url=SERVICE+"/exportImage?"+urlencode(dict(bbox=",".join(map(str,bbox)),bboxSR=26910,imageSR=26910,
                             size=f"{n},{n}",format="jpg",f="image"),safe=",")
    path=ROOT/("axis-"+str(k)+".jpg")
    data=field(path,url,3_000_000)
    ok=data[:2]==b"\xff\xd8"
    result=dict(service=SERVICE,center=p,bbox=bbox,url=url,size=n,bytes=len(data),valid=ok)
    if ok:result["sha256"]=sha(path)
    return result


def main():
    rows=json.loads(SOURCE.read_bytes())["reaches"]
    data={str(k):tile(k,rows[str(k)]) for k in CODES}
    save("axis-orthophotos.json",dict(acquired=datetime.now(timezone.utc).isoformat(),
         basis=sha(SOURCE),crs=26910,source="California Department of Fish and Wildlife, USDA NAIP 2022",tiles=data))
    for k,r in data.items():print(k,r["valid"],r["bytes"])


if __name__=="__main__":main()
