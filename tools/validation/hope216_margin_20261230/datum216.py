"""Only USGS description files and metadata pages. Never open live gage readouts."""

from urllib.request import Request, urlopen
from urllib.parse import urlsplit

urls = {
    "wy13": "https://wdr.water.usgs.gov/wy2013/pdfs/11453000.2013.pdf",
    "wy12": "https://wdr.water.usgs.gov/wy2012/pdfs/11453000.2012.pdf",
    "altdesc": "https://help.waterdata.usgs.gov/output-formats/sitefile-response/sitefile-expanded-fields",
    "definition": "https://waterdata.usgs.gov/nwisweb/field?name=alt_va",
    "altcode": "https://help.waterdata.usgs.gov/code/alt_meth_cd_query?fmt=html",
    "documentation": "https://waterdata.usgs.gov/nwis/help/?read_file=sitefile",
    "description": "https://waterdata.usgs.gov/nwisweb/local/state_wy_text/11453000.2013.pdf",
}
if __name__ == "__main__":
    for name, u in urls.items():
        try:
            with urlopen(Request(u, method="HEAD"), timeout=8) as f:
                target = urlsplit(f.url)
                print(
                    name,
                    f.status,
                    f.headers.get("Content-Type"),
                    f.headers.get("Content-Length"),
                    target.netloc,
                    target.path[:100],
                    flush=True,
                )
        except OSError as e:
            print(name, type(e).__name__, getattr(e, "code", None), flush=True)
