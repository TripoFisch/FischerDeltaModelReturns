"""Immutable 2026 DWR published geometry. Verify content against prior independent audit."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json
import os
from zipfile import ZipFile

import requests
from marsh import HERE,MC,sha,save

LINK="https://data.cnra.ca.gov/dataset/ee79557d-1280-488b-9408-80e634119423/resource/fdcd15c6-693b-4feb-92e3-e4c481ae87f3/download/dsm2_grid_2026-04-16_historical_shapefiles.zip"
STEM="i12_DSM2_Grid_V2020-04-16_Hist_"
ROOT=MC/"axis"
FILE=ROOT/"dwr.zip"
EARLIER=Path(os.environ["VAL"])/"salinity_matched_reference"/"geometry-audit.json"


def expected():
    old=json.loads(EARLIER.read_bytes())["sha256"]
    names={k.split("\\")[-1]:v for k,v in old.items() if k.endswith(
        tuple(STEM+part+"."+ext for ext in ("shp","dbf","prj") for part in ("channels_centerlines","nodes")))}
    assert len(names)==6
    return names


def read():
    members=expected()
    out={}
    with ZipFile(FILE) as z:
        assert len(z.namelist())<=150
        for k,d in members.items():
            path,=[n for n in z.namelist() if Path(n).name==k]
            assert z.getinfo(path).file_size<=4_000_000
            data=z.read(path)
            assert sha256(data).hexdigest()==d
            out[k.removeprefix(STEM)]=data
    return out


def main():
    ROOT.mkdir(exist_ok=True)
    receipt={"expected":expected(),"prior":sha(EARLIER),"source_attempts":[]}
    # The official portal redirects to a time-limited object.
    # Record its permanent URL without retaining the signed query.
    receipt["initial_download"]="An earlier urllib request gave HTTP 403. A trial alternate host gave HTTP 404."
    receipt["source_attempts"].append(LINK)
    if not FILE.exists():
        with requests.get(LINK,stream=True,timeout=25) as r:
            r.raise_for_status()
            assert "zip" in r.headers["content-type"]
            parts=bytearray()
            for piece in r.iter_content(32768):
                assert len(parts)+len(piece)<3_000_000
                parts+=piece
        assert parts[:2]==b"PK"
        FILE.write_bytes(parts)
    receipt.update(at_utc=datetime.now(timezone.utc).isoformat(),sha256=sha(FILE),
                   bytes=FILE.stat().st_size,url=LINK)
    save("axis-dwr.json",receipt)
    if "url" in receipt:
        data=read()
        print(FILE.stat().st_size,sha(FILE),len(data))
        receipt.update(verified=sorted(data))
        save("axis-dwr.json",receipt)


if __name__=="__main__":main()
