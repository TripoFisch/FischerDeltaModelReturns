"""Windowed gauge requests and count-only survey service preflight."""
from urllib.parse import urlencode
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from tp_hydro_sources import collect,DATA,LAYERS,SURVEY,ROOT
from discovery_fetch import CLOCK,CIVIL

def stage():
    requests={}
    for c,moment in CLOCK.items():
        start=int(datetime(2026,*moment,tzinfo=timezone.utc).timestamp())
        end=start+3600*(332 if c=="nov19" else 336)
        left,right=[datetime.fromtimestamp(n,CIVIL).strftime("%Y-%m-%dT%H:%M") for n in (start,end)]
        for code in ("TPP","TPI","TPS"):
            for kind in ("JSON","CSV"):
                p={"Stations":code,"SensorNums":"1","dur_code":"E","Start":left,"End":right}
                file=c+"-"+code+"."+kind.lower()
                requests[file]=DATA+"req/"+kind+"DataServlet?"+urlencode(p)
    collect("tp-hydro-gauges.json",requests)


def total():
    top=SURVEY.replace("FeatureServer","MapServer")
    params=urlencode(dict(f="json",returnCountOnly="true",where="1=1"))
    urls={str(n)+"-total.json":top+"/"+str(n)+"/query?"+params for n in LAYERS}
    collect("tp-hydro-totals.json",urls)


if __name__=="__main__":
    stage()
    total()
