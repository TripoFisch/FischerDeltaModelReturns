"""Retrieve only the six historical windows. Service queries use Pacific civil labels."""
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
import json
import os

from fetch_labels import field
from marsh import CASES,sha,save,MC,HERE

ROOT=MC/"discovery"
SITES=("DBI","DBD")
CIVIL=ZoneInfo("America/Los_Angeles")
CLOCK={"aug19":(8,19,8),"sep03":(9,3,8),"oct03":(10,3,8),
       "oct18":(10,18,8),"nov02":(11,2,8),"nov19":(11,19,12)}


def main():
    ROOT.mkdir(exist_ok=True)
    output={}
    for c in CASES:
        start=int(datetime(2026,*CLOCK[c],tzinfo=timezone.utc).timestamp())
        end=start+3600*(332 if c=="nov19" else 336)
        q0,q1=[datetime.fromtimestamp(n,CIVIL).strftime("%Y-%m-%dT%H:%M") for n in (start,end)]
        for site in SITES:
            for fmt in ("JSON","CSV"):
                p=ROOT/(c+"-"+site+"."+fmt.lower())
                params=dict(Stations=site,SensorNums="1",dur_code="E",Start=q0,End=q1)
                u="https://cdec.water.ca.gov/dynamicapp/req/"+fmt+"DataServlet?"+urlencode(params)
                raw=field(p,u,2_000_000)
                output[p.name]=dict(url=u,nbytes=len(raw),sha256=sha(p) if raw else None,utc=[start,end],
                          retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
                print(p.name,len(raw))
    save("discovery-gauge-requests.json",output)


if __name__=="__main__":main()
