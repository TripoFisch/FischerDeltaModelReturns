"""Only accept DWR redirects to the matching resource UUID and CSV in its catalog bucket."""

from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

URLS = [
    "https://data.cnra.ca.gov/dataset/06ee2016-b138-47d7-9e85-f46fae674536/resource/83122ce7-e7f5-4ad1-b5e9-6a7032cb1117/download/dayflowcalculations2021.csv",
    "https://data.cnra.ca.gov/dataset/06ee2016-b138-47d7-9e85-f46fae674536/resource/5300e2e6-8ff0-45b7-ad70-9e0c37ab8fcf/download/dayflowcalculations2022.csv",
    "https://data.cnra.ca.gov/dataset/06ee2016-b138-47d7-9e85-f46fae674536/resource/f7c1ba7f-bd64-4762-88e3-6db9b2501b38/download/dayflowcalculations2023.csv",
    "https://data.cnra.ca.gov/dataset/06ee2016-b138-47d7-9e85-f46fae674536/resource/6a7cb172-fb16-480d-9f4f-0322548fee83/download/dayflowcalculations2024.csv"
]
INDEX = "https://catalog.data.gov/dataset/dayflow"
METHOD = "https://water.ca.gov/Programs/Integrated-Science-and-Engineering/Compliance-Monitoring-And-Assessment/Dayflow-Data"
ROOT = Path(os.environ["ST"]) / "dayflow-dwr"
LIMIT = 1000000


class Secure(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        source = urlsplit(req.full_url)
        uid = source.path.split("/")[-3]
        name = source.path.split("/")[-1]
        allowed = f"/og-production-open-data-cnra-892364687672/resources/{uid}/{name}"
        if (req.full_url not in URLS or target.scheme != "https" or target.netloc not in ("s3.amazonaws.com", "s3.amazonaws.com:443") or target.path != allowed):
            raise ValueError("unsupported redirect")
        if "2025" in target.path or not target.path.endswith(req.full_url.split("/")[-1]):
            raise ValueError("unsupported water year or product")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def main():
    assert Path.cwd().name == "bay_shoal_20261229" and ROOT.parent.name == "shoal"
    ROOT.mkdir(exist_ok=False)
    report = {"catalogue": INDEX, "method": METHOD, "records": {}}
    file = Path("dayflow-verified.json")
    assert not file.exists()
    opener = build_opener(Secure)
    for year, url in zip((2021, 2022, 2023, 2024), URLS, strict=True):
        assert url.endswith(f"/dayflowcalculations{year}.csv")
        ticket = {"water_year": year, "url": url, "utc": datetime.now(UTC).isoformat(), "limit": LIMIT}
        report["records"][str(year)] = ticket
        try:
            request = Request(url, headers={"User-Agent": "Sturgeon historical tide research"})
            with opener.open(request, timeout=50) as response:
                ticket.update(status=response.status, modified=response.headers.get("Last-Modified"),
                    content_type=response.headers.get("Content-Type"), landed=response.url.split("?",1)[0])
                if int(response.headers.get("Content-Length") or 0) > LIMIT:
                    raise ValueError("oversize response")
                raw = response.read(LIMIT + 1)
                if response.status != 200 or len(raw) > LIMIT or not raw or raw.lstrip().startswith(b"<"):
                    raise ValueError("unsupported response")
                ticket.update(size=len(raw), sha256=sha256(raw).hexdigest())
                (ROOT / f"wy{year}.csv").write_bytes(raw)
        except (OSError, ValueError) as exc:
            ticket["failure"] = str(exc).split("?",1)[0]
            if isinstance(exc, HTTPError):
                ticket["status"] = exc.code
        file.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(year, ticket.get("status"), ticket.get("size"), ticket.get("failure"), flush=True)
        if ticket.get("status") in (401, 403, 429) or "CERTIFICATE" in ticket.get("failure", ""):
            break
        sleep(4)


if __name__ == "__main__":
    main()
