"""Retrieve only published station metadata, location references and image footprints."""
from datetime import datetime,timezone
from urllib.parse import urlencode
from fetch_labels import field
from axis_dwr import ROOT
from marsh import HERE,sha,save

WORK=ROOT/"tp"
AGENCY=("https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/Available-Data/MSS_ECDataTableLinks_20240626-KT_ADA.pdf","https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Plan/Attachment-2---Point-Source-and-Ion-Sampling-Work-Plan.pdf")
LOCATION=(-121.351028,37.767284)
NWS=(-121.35,37.7672)
SOURCES={
    "station":"https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TPP",
    "stations":"https://mesonet.agron.iastate.edu/sites/networks.php?network=CA_DCP&station=APC",
    "document":AGENCY[0],"survey":AGENCY[1],
    "catalog":"https://earth-search.aws.element84.com/v1/search?"+urlencode(dict(
        collections="sentinel-2-l2a",bbox="-121.355,37.763,-121.341,37.78",
        datetime="2024-06-01T00:00:00Z/2024-08-01T00:00:00Z",limit=30)),
}


def collect(sources,file):
    WORK.mkdir(exist_ok=True)
    result={}
    for label,url in sources.items():
        path=WORK/(label+".bin")
        data=field(path,url,20_000_000)
        result[label]=dict(url=url,bytes=len(data),sha256=sha(path) if data else None,
             retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(label,len(data))
    save(file,result)


if __name__=="__main__":collect(SOURCES,"tp-map-sources.json")
