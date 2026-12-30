"""Retrieve only the two linked small project documents from NOAA."""

from surveys import ROOT, read
from urllib.request import Request, urlopen


def paths():
    body = (ROOT / "noaa.xml").read_text()
    for label in ("Survey", "Lidar_Project"):
        uri = (
            "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/8834/supplemental/CA_Sacramento_Lidar_2017_B16_"
            + label
            + "_Report.pdf"
        )
        assert uri in body
        yield uri, label + ".pdf"


if __name__ == "__main__":
    for uri, label in paths():
        try:
            size = int(
                urlopen(Request(uri, method="HEAD"), timeout=12).headers[
                    "Content-Length"
                ]
            )
            print(label, size, flush=True)
            if size > 22_000_000:
                continue
            payload = read(uri, label, 22_000_001)
            assert payload[:4] == b"%PDF" and len(payload) == size
        except (OSError, ValueError, AssertionError) as e:
            print(label, type(e).__name__, getattr(e, "code", None))
