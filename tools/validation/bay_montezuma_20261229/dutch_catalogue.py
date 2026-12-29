"""Inventory public 4TU metadata only. Do not read any measured time series here."""
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
import requests

from marsh import MC,save,sha

FILES={"waal":"10.4121/uuid:28c4754b-d749-4060-b73d-1e971558bf00","field":"10.4121/uuid:a2b6bb99-b984-4d30-bbb8-bacd80f251ad",
       "marsh":"10.4121/8dfca93b-ffff-4e1d-b2e3-fe980716c658"}
FOLDER=MC/"catalogue"
AGENT={"User-Agent":"Sturgeon/2.1.3 research (tripofisch.com)"}


def request(key,url):
    path=FOLDER/(key+".json")
    if path.exists():
        return json.loads(path.read_bytes()),dict(url=url,sha256=sha(path),size=path.stat().st_size)
    try:
        r=requests.get(url,headers=AGENT,timeout=25)
        r.raise_for_status()
        assert len(r.content)<2_000_000
        obj=r.json()
    except (requests.RequestException,ValueError) as err:
        print(key,str(err)[:100])
        return {},dict(url=url,status=locals().get("r").status_code if "r" in locals() else "unavailable")
    with path.open("xb") as f:
        f.write(r.content)
    return obj,dict(url=url,sha256=sha(path),size=path.stat().st_size)


def collect(key):
    doi=FILES[key]
    entries=[]
    meta,log=request(key+"-source","https://api.datacite.org/dois/"+doi)
    public=meta.get("data",{}).get("attributes",{})
    landing=public.get("url")
    entries.append(log)
    candidates=[doi.split("/")[-1].split(":")[-1]]
    if landing and landing.startswith("https://data.4tu.nl/"):
        code=landing.rstrip("/").split("/")[-1]
        if len(code)==36 and code not in candidates:candidates.insert(0,code)
        if "/articles/" in landing:
            code=landing.rstrip("/").split("/")[-2]
            if code.isdigit():candidates.append(code)
            # The repository has migrated from Figshare to its own UUIDs.
            try:
                dest=requests.get(landing,headers=AGENT,timeout=25,stream=True)
                entries.append(dict(url=landing,status=dest.status_code,redirect=dest.url))
                code=dest.url.rstrip("/").split("/")[-1]
                if len(code)==36 and code not in candidates:candidates.append(code)
                dest.close()
            except requests.RequestException as err:
                print("landing",str(err)[:75])
    for j,identifier in enumerate(candidates):
        meta,receipt=request(key+"-4tu-"+str(j),"https://data.4tu.nl/v2/articles/"+identifier)
        entries.append(receipt)
        if meta:break
    row=dict(doi=doi,landing=landing,metadata=entries,title=meta.get("title"),
             version=meta.get("version"),license=meta.get("license"),
             date=meta.get("published_date"),files=[])
    for f in meta.get("files",[]):
        row["files"].append({k:v for k,v in f.items() if k in
                         ("name","size","computed_md5","downloadUrl","download_url","uuid","id")})
    print(key,landing,row["title"],row["version"],row["license"],len(row["files"]),
          [(r.get("name"),r.get("size")) for r in row["files"][:8]],flush=True)
    return row


if __name__=="__main__":
    FOLDER.mkdir(exist_ok=True)
    save("dutch-catalogue.json",dict(retrieved=datetime.now(timezone.utc).date().isoformat(),
         data={key:collect(key) for key in FILES}))
