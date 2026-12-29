"""Fetch the same four public DWR water-year resources from the official DataStore."""

from datetime import datetime, UTC
from hashlib import sha256
from pathlib import Path
from time import sleep
from urllib.request import Request, build_opener
from urllib.error import HTTPError
import json
import os

from dayflow_catalogue import NoRedirect
from fetch_verified import URLS

ROOT = Path(os.environ["ST"]) / "dayflow-api"
LIMIT = 1500000


def main():
    catalog=json.loads(Path("dayflow-store.json").read_bytes())
    dest=Path("dayflow-api.json")
    assert not dest.exists() and ROOT.parent.name=="shoal"
    ROOT.mkdir(exist_ok=False)
    info={}
    for year,url in zip((2021,2022,2023,2024), URLS, strict=True):
        key=url.split("/")[-3]
        ref=catalog[str(year)]
        assert ref["id"]==key and ref["datastore_active"] and ref["name"]==f"Dayflow Results {year}"
        source=f"https://data.cnra.ca.gov/api/3/action/datastore_search?resource_id={key}&limit=380"
        item={"utc":datetime.now(UTC).isoformat(),"url":source,"limit":LIMIT}
        info[str(year)]=item
        try:
            request=Request(source,headers={"User-Agent":"Sturgeon historical Dayflow water accounts"})
            with build_opener(NoRedirect).open(request,timeout=60) as r:
                item["status"]=r.status
                if int(r.headers.get("Content-Length") or 0)>LIMIT:raise ValueError("too large")
                body=r.read(LIMIT+1)
                if len(body)>LIMIT:raise ValueError("too large")
                item.update(sha256=sha256(body).hexdigest(),size=len(body))
                resp=json.loads(body)
                if not resp["success"]:raise ValueError("service failure")
                data=resp["result"]
                assert data.get("resource_id",key)==key
                rows=len(data["records"])
                assert data["total"]==rows and rows<=380
                item.update(fields=data["fields"],n=rows)
                (ROOT/f"wy{year}.json").write_bytes(body)
        except (OSError,AssertionError,KeyError,ValueError) as err:
            item["failure"]=str(err).split("?")[0]
            if isinstance(err, HTTPError):item["status"]=err.code
        print(year,item.get("status"),item.get("n"),item.get("size"),item.get("failure"),flush=True)
        dest.write_text(json.dumps(info,indent=2,sort_keys=True)+"\n")
        if item.get("status") in (401,403,429) or "CERTIFICATE" in item.get("failure",""):break
        sleep(4)


if __name__=="__main__":
    main()
