"""Retrieve the public June 2024 vegetation interpretation for the registered air photo."""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import hashlib
import json
import os

SOURCE="https://services2.arcgis.com/Uq9r85Potqm3MfRV/arcgis/rest/services/biosds3221_fpu/FeatureServer/0/query"
BOUNDS="-121.941,38.168,-121.893,38.206"
DATA=Path(os.environ["MC"])/"vegetation"


def request(name,**kw):
    url=SOURCE+"?"+urlencode(dict(f="json",**kw))
    path=DATA/name
    if not path.exists():
        with urlopen(url,timeout=45) as f:
            raw=f.read(40000000)
        assert len(raw)<40000000 and "error" not in json.loads(raw),raw[:150]
        path.write_bytes(raw)
    raw=path.read_bytes()
    return json.loads(raw),dict(src=url,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))


def run():
    DATA.mkdir(exist_ok=True)
    q=dict(geometry=BOUNDS,inSR=4326,geometryType="esriGeometryEnvelope",
           spatialRel="esriSpatialRelIntersects",where="1=1")
    ids,initial=request("ids.json",**q,returnIdsOnly="true")
    ids=sorted(ids["objectIds"])
    assert 0<len(ids)<=5000
    print("n",len(ids))
    receipts={"ids.json":initial}
    for j in range(0,len(ids),80):
        batch=ids[j:j+80]
        name="island-%04d.json"%j
        rows,receipts[name]=request(name,objectIds=",".join(map(str,batch)),outSR=26910,
                 outFields="OBJECTID,MapCode,MapClass,MCVName,Habitat,Ortho_NAIP_Year,CalVegType",
                 returnGeometry="true",geometryPrecision=2,maxAllowableOffset=1)
        assert sorted(r["attributes"]["OBJECTID"] for r in rows["features"])==batch
        assert rows["spatialReference"].get("latestWkid",rows["spatialReference"]["wkid"])==26910
        print(name,len(batch),receipts[name]["bytes"])
    (DATA/"receipt.json").write_text(json.dumps(receipts,indent=1))


if __name__=="__main__":
    run()
