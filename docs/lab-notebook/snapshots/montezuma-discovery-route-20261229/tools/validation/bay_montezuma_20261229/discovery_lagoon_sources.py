"""Check the four original OSM objects separately. Do not archive mapper identities."""
from datetime import datetime,timezone
from pathlib import Path
from html import unescape
import json
import re

from fetch_labels import field
from tp_map_sources import WORK
from marsh import MC,HERE,sha,save

ROOT=MC/"discovery/locations"
OSM=("relation/11837351","way/4909024","relation/1240908","way/4908684")


def main():
    ROOT.mkdir(exist_ok=True)
    prior=json.loads((HERE/"node-197-sources.json").read_bytes())
    path=WORK/"rd800-zone.bin"
    assert sha(path)==prior["zone"]["sha256"]
    link=next(unescape(q) for q in re.findall(r'(?:href|src)="([^"]+)"',path.read_text()) if "Water%20Circulation" in q)
    assert link.startswith("https://streamline.imgix.net/") and link.split("?")[0].endswith(".pdf")
    urls={obj:"https://api.openstreetmap.org/api/0.6/"+obj+"/full.json" for obj in OSM}
    urls["RD800"]=link
    receipt={}
    for key,url in urls.items():
        path=ROOT/(key.replace("/","-")+".bin")
        raw=field(path,url,12_000_000)
        r=receipt[key]=dict(bytes=len(raw),source=url,digest=sha(path) if raw else None,
                            retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        if raw and key!="RD800":
            q=json.loads(raw)
            tag,num=key.split("/")
            item=next(v for v in q["elements"] if v["type"]==tag and v["id"]==int(num))
            r.update(version=item["version"],timestamp=item["timestamp"],n=len(q["elements"]),
                     names={k:v for k,v in item.get("tags",{}).items() if k in ("name","water","natural","type")})
        print(key,r["bytes"],r.get("names"))
    save("discovery-lagoon-sources.json",receipt)


if __name__=="__main__":main()
