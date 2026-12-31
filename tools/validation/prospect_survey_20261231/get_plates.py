"""Collect the public California design permit or recent addendum in private scratch."""
from pathlib import Path
import hashlib
import json
import sys
from urllib.request import Request, urlopen

LINKS = {
    "permit": "https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=223968",
    "update": "https://ceqanet.lci.ca.gov/2013052056/10/Attachment/R0vXEI",
    "review": "https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=55070",
}


def save(out, name):
    src = LINKS[name]
    req = Request(src, headers={"User-Agent":"Sturgeon watershed research"})
    with urlopen(req,timeout=30) as f:
        data = f.read(65000000)
    assert data.startswith(b"%PDF") and len(data)<65000000
    with (out/(name+".pdf")).open("xb") as f:
        f.write(data)
    print(json.dumps(dict(url=src, size=len(data), sha256=hashlib.sha256(data).hexdigest())))


if __name__ == "__main__":
    save(Path(sys.argv[1]),sys.argv[2])
