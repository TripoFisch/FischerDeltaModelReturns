"""Freeze public station downloads in a private folder. Inspect only metadata and column headers here."""

import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.request import urlopen, Request
from urllib.error import URLError


FILES = {"PUNTA_SALUTE": "PuntaSalute_CanalGrande", "BURANO": "Burano", "CHIOGGIA_VIGO": "ChioggiaCitta"}
ROOT = "https://www.comune.venezia.it/sites/default/files/publicCPSM2/stazioni/trimestrale/"


def capture(folder):
    for site, name in FILES.items():
        url = ROOT + "Stazione_" + name + ".csv"
        receipt = folder / (site + ".json")
        if receipt.exists():
            continue
        record = dict(site=site, url=url, capture=int(time.time()))
        try:
            with urlopen(
                Request(
                    url, headers={"User-Agent": "Sturgeon model research (https://tripofisch.com/sturgeon/)"}
                ),
                timeout=20,
            ) as src:
                data = src.read()
                record.update(
                    type=src.headers.get_content_type(),
                    modified=src.headers.get("Last-Modified"),
                    size=len(data),
                    sha256=hashlib.sha256(data).hexdigest(),
                )
            if b"<html" in data[:3000].lower() or b";" not in data[:3000]:
                record["status"] = "no CSV"
            else:
                with (folder / (site + ".csv")).open("xb") as f:
                    f.write(data)
                record["status"] = "saved"
        except URLError as exc:
            record["status"] = str(exc)
        print(record, flush=True)
        with receipt.open("x", encoding="utf8") as f:
            json.dump(record, f, indent=2)


if __name__ == "__main__":
    capture(Path(sys.argv[1]))
