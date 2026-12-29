"""Fetch only the two public warm-up elevation series. Disallow a sample after launch."""
from datetime import datetime,timezone
from urllib.parse import urlencode
from discovery_fetch import CIVIL,CLOCK
from tp_hydro_sources import DATA,collect


def main():
    result={}
    for c,stamp in CLOCK.items():
        end=int(datetime(2026,*stamp,tzinfo=timezone.utc).timestamp())
        start=end-7*86400
        t0,t1=[datetime.fromtimestamp(t,CIVIL).strftime("%Y-%m-%dT%H:%M") for t in (start,end)]
        for station in ("TPS","TPI"):
            for kind in ("CSV","JSON"):
                query=dict(Stations=station,SensorNums=1,dur_code="E",Start=t0,End=t1)
                key="pre"+c+"-"+station+"."+kind.lower()
                result[key]=DATA+"req/"+kind+"DataServlet?"+urlencode(query)
    collect("tp-intake-sources.json",result)


if __name__=="__main__":main()
