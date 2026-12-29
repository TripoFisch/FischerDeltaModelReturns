"""Read only the public CBF elevation export. Retain source bytes off-repo."""

import datetime as dt
import hashlib
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SRC = "https://gis.cbf.org/arcgis/rest/services/Bay_Bathymetry/ImageServer"
STORE = Path(os.environ["ST"])
RECEIPT = Path("chesapeake-source.json")
LEFT = 285600
BOTTOM = 4071600
PX = 60
NX, NY = 2700, 5280
BOUND = 100_000_000


def acquire():
    assert not RECEIPT.exists()
    total = 0
    events = []
    try:
        for i in range(3):
            y = BOTTOM + i * PX * (NY // 3)
            bbox = (LEFT, y, LEFT + PX * NX, y + PX * (NY // 3))
            opt = {
                "bbox": ",".join(map(str, bbox)),
                "bboxSR": 32618,
                "imageSR": 32618,
                "size": f"{NX},{NY // 3}",
                "format": "tiff",
                "pixelType": "F32",
                "interpolation": "RSP_NearestNeighbor",
                "compression": "LZ77",
                "adjustAspectRatio": "false",
                "f": "image",
            }
            dst = STORE / f"chesapeake-{i}.tif"
            assert not dst.exists()
            url = SRC + "/exportImage?" + urlencode(opt)
            event = {"url": url, "visit": dt.datetime.now(dt.UTC).isoformat()}
            events.append(event)
            try:
                with urlopen(
                    Request(url, headers={"User-Agent": "Sturgeon Bay study"}),
                    timeout=90,
                ) as f:
                    assert f.status == 200
                    data = f.read(BOUND - total + 1)
                    total += len(data)
                    event.update(
                        status=f.status,
                        reply_type=f.headers.get("Content-Type"),
                        size=len(data),
                        sha256=hashlib.sha256(data).hexdigest(),
                    )
                    if total > BOUND or data[:4] not in (b"II*\x00", b"MM\x00*"):
                        if len(data) < 4096:
                            print(data[:300])
                        raise ValueError("missing bounded TIFF")
                    dst.write_bytes(data)
                    print(dst.name, len(data))
                    time.sleep(3)
            except (OSError, ValueError) as e:
                event.update(failure=str(e))
                if isinstance(e, HTTPError):
                    event["status"] = e.code
                print(str(e))
                break
    finally:
        report = {
            "provider": "NOAA NOS (1994), Chesapeake Bay Foundation (2015) M130 30 m, metres relative to mean low water",
            "source": SRC,
            "total_bytes": total,
            "max_bytes": BOUND,
            "events": events,
        }
        RECEIPT.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    acquire()
