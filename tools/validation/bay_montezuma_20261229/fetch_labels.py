"""Source-specific label comparison. Only the already examined windows."""
from pathlib import Path
from datetime import datetime, timedelta
import json
import os
import time
import urllib.request
import urllib.parse

out=Path(os.environ["MC"])
receipts={}

def field(path,url,limit=5000000):
    receipts[path.name]=url
    if path.exists():
        return path.read_bytes()
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Sturgeon/2.1.3 research (tripofisch.com)"}), timeout=22) as r:
            data=r.read(limit)
        if len(data)>=limit:
            print("Oversize",path.name)
            return b""
        path.write_bytes(data)
        return data
    except OSError as e:
        print(path.name, e)
        return b""
    finally:
        time.sleep(1)

def run():
    for mo,day in [(8,19),(11,2),(9,3),(10,3),(10,18),(11,19)]:
        last=mo==11 and day==19
        start=datetime(2026,mo,day,4 if last else 0)
        end=start+timedelta(hours=332 if last else 336)
        c=start.strftime("%b%d").lower()
        if c in ("aug19","nov02"):
            for zone in ("lst","lst_ldt"):
                z=start+timedelta(hours=3+(mo==8 and zone=="lst_ldt"))
                p=out/(c+"-port-"+zone+".json")
                args=dict(application="Sturgeon_research",station="9415144",product="water_level",
                    begin_date=z.strftime("%Y%m%d %H:%M"),end_date=(z+timedelta(hours=1)).strftime("%Y%m%d %H:%M"),
                    datum="MLLW",time_zone=zone,units="english",format="json")
                field(p,"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"+urllib.parse.urlencode(args))
        for site in ("CSE","MSL","NSL","CLL"):
            for fmt,sensors in (("JSON", "100" if site=="CLL" else ("20,1,100" if site=="NSL" else "1,100")),
                                ("CSV","100")):
                for duration in (("E","H") if site=="CLL" else ("E",)):
                    args=dict(Stations=site,SensorNums=sensors,dur_code=duration,
                              Start=start.strftime("%Y-%m-%dT%H:%M"),End=end.strftime("%Y-%m-%dT%H:%M"))
                    path=out/(c+"-"+site+"-"+duration+"."+fmt.lower())
                    u="https://cdec.water.ca.gov/dynamicapp/req/"+fmt+"DataServlet?"+urllib.parse.urlencode(args)
                    raw=field(path,u)
                    if not raw:
                        continue
                    print(path.name,len(raw),raw[:150] if c=="aug19" else b"")
                    if fmt=="JSON" and raw.strip().startswith(b"[") and len(json.loads(raw))>180:
                        break
                    if fmt=="CSV" and len(raw.splitlines())>180:
                        break

if __name__=="__main__":
    run()
    (out/"dual-urls.json").write_text(json.dumps(receipts,indent=2))
