"""Request only the archived bed elevations within 50 metres of each federal catalog position."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
import json
import sys

from pyproj import Transformer

SOURCE = "https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/"
T = Transformer.from_crs(4326,26910,always_xy=True)


def get(url):
    with urlopen(Request(url,headers={"User-Agent":"Sturgeon physical map audit"}),timeout=75) as stream:
        return stream.read()


def download(folder):
    for code,key in (("SSS",39),("SUT",38)):
        point = json.loads((folder/(code+"-federal.json")).read_bytes())["geometry"]["coordinates"]
        x,y = T.transform(*point)
        box = ",".join(str(round(v,2)) for v in (x-50.,y-50.,x+50.,y+50.))
        fields = "OBJECTID,Easting_NAD83_m,Northing_NAD83_m,Elevation,UTM_Zone"
        address = SOURCE+str(key)
        params = dict(f="json",geometryType="esriGeometryEnvelope",geometry=box,inSR=26910,outSR=26910,
                      spatialRel="esriSpatialRelIntersects",outFields=fields,
                      returnGeometry="true",resultRecordCount=2000)
        for suffix,url in (("-layer",address+"?f=json"),("-point",address+"/query?"+urlencode(params))):
            path = folder/(code+suffix+".json")
            try:
                if not path.exists():
                    content = get(url)
                    record = json.loads(content)
                    if "error" in record:
                        print(record["error"])
                        continue
                    path.write_bytes(content)
                record = json.loads(path.read_bytes())
                print(code,suffix,record.get("name"),len(record.get("features",[])),
                      record.get("exceededTransferLimit",False),flush=True)
            except OSError as err:
                print(code,suffix,err,flush=True)
                continue
            if suffix!="-point":
                continue
            for step in range(1,6):
                if not record.get("exceededTransferLimit",False):
                    break
                prior = [r["attributes"]["OBJECTID"] for r in record["features"]]
                assert prior==sorted(set(prior))
                params.update(where="OBJECTID>"+str(prior[-1]),orderByFields="OBJECTID ASC")
                path = folder/(code+"-extra"+str(step)+".json")
                if not path.exists():
                    try:
                        data = get(address+"/query?"+urlencode(params))
                    except OSError as err:
                        print(code,err,flush=True)
                        break
                    assert "features" in json.loads(data)
                    path.write_bytes(data)
                record = json.loads(path.read_bytes())
                print(code,step,len(record["features"]),record.get("exceededTransferLimit",False),flush=True)


if __name__=="__main__":
    download(Path(sys.argv[1]))
