"""Public stage and bathymetry metadata. Six windows only, no access to protected archives."""
from datetime import datetime,timezone
import json
from urllib.parse import urlencode

from fetch_labels import field
from marsh import MC,HERE,sha,save

ROOT=MC/"tom-paine"
SURVEY="https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer"
STUDY="https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf"
DATA="https://cdec.water.ca.gov/dynamicapp/"
SITE=("TPP","TPI","TPS","TPA","TPPA")
LAYERS=(57,29,25)


def collect(where,requests):
    ROOT.mkdir(exist_ok=True)
    result={}
    for code,url in requests.items():
        path=ROOT/code
        reused=path.exists()
        value=field(path,url,25000000)
        result[code]=dict(url=url,bytes=len(value),sha256=sha(path) if value else None,reused=reused,
              checked=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(code,len(value),flush=True)
    save(where,result)
    return result


def metadata():
    urls={k+".html":DATA+"staMeta?station_id="+k for k in SITE}
    for n in LAYERS:
        urls[str(n)+".json"]=SURVEY+"/"+str(n)+"?f=json"
        urls[str(n)+"-n.json"]=SURVEY+"/"+str(n)+"/query?where=1%3D1&returnCountOnly=true&f=json"
    urls["assumptions.pdf"]=STUDY
    urls["district.pdf"]="https://www.sjlafco.org/files/01ede9790/final-msr-county-reclamation-districts.pdf"
    collect("tp-hydro-sources.json",urls)


if __name__=="__main__":metadata()
