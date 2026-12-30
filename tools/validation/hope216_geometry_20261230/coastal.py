"""Look up NOAA's Sacramento Delta product and alternative TNM metadata endpoints."""

from metadata import files, read, ROOT
import re

BRANCH = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/CA_Sacramento_DEM_2017_9368/"
NOAA_META = BRANCH + "ca2017_sacra_dem_m9368_met.xml"
INDEX = BRANCH + "tileindex_CA_Sacramento_DEM_2017.zip"
if __name__ == "__main__":
    assert NOAA_META in (ROOT / "dem.html").read_text()
    for url, filename in [(NOAA_META, "noaa.xml"), (INDEX, "index.zip")]:
        try:
            raw = read(url, filename)
            print(filename, len(raw))
            if filename.endswith(".xml"):
                for line in raw.decode().splitlines():
                    if re.search(
                        "NAVD|Geoid|Vertical Datum|feet|resolution|<begdate|<enddate",
                        line,
                        re.I,
                    ):
                        print(line.strip()[:235])
        except (ValueError, KeyError, AssertionError, OSError) as e:
            print(filename, type(e).__name__, getattr(e, "code", None))
    for name, item in files().items():
        print(name, item["metaUrl"], item["vendorMetaUrl"])
        if "Sacramento" in name:
            for url in [item["vendorMetaUrl"], item["metaUrl"]]:
                if not url or not url.startswith("https://prd-tnm.s3.amazonaws.com/"):
                    continue
                try:
                    body = read(url, name + ".xml")
                    print(len(body))
                    break
                except (ValueError, KeyError, AssertionError, OSError) as e:
                    print(name, type(e).__name__, getattr(e, "code", None))
