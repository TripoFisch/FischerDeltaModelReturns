"""Check the official DWR portal's public DataStore status of the four year IDs."""
from datetime import datetime, UTC
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from pathlib import Path
from hashlib import sha256
from time import sleep
import json
from fetch_verified import URLS


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("unexpected metadata redirect")


def metadata():
    out=Path("dayflow-store.json")
    assert not out.exists()
    records={}
    for year, url in zip((2021,2022,2023,2024), URLS, strict=True):
        identifier=url.split("/")[-3]
        endpoint="https://data.cnra.ca.gov/api/3/action/resource_show?id="+identifier
        record={"metadata":endpoint,"utc":datetime.now(UTC).isoformat()}
        records[str(year)]=record
        try:
            request=Request(endpoint,headers={"User-Agent":"Sturgeon Dayflow metadata check"})
            with build_opener(NoRedirect).open(request,timeout=45) as r:
                record["status"]=r.status
                body=r.read(200001)
                assert len(body)<=200000
                record["sha256"]=sha256(body).hexdigest()
                reply=json.loads(body)
                if not reply["success"]:raise ValueError("not found")
                result=reply["result"]
                assert result["id"]==identifier and result["url"]==url
                for key in ("name","id","datastore_active","format","last_modified","size"):
                    record[key]=result.get(key)
        except (ValueError,OSError,AssertionError) as err:
            record["failure"]=str(err).split("?")[0]
            if isinstance(err,HTTPError):record["status"]=err.code
        print(year,record.get("status"),record.get("name"),record.get("datastore_active"),record.get("failure"),flush=True)
        out.write_text(json.dumps(records,indent=2,sort_keys=True)+"\n")
        if record.get("status") in (401,403,429) or "CERTIFICATE" in record.get("failure",""):break
        sleep(4)


if __name__=="__main__":
    metadata()
