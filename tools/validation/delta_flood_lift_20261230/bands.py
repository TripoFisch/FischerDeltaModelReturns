"""Small calibrated-band windows for matched dates only."""

import json
import logging
import sys
from pathlib import Path

import rasterio
from fetch import image, scenes

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    logging.disable(logging.CRITICAL)
    root = Path(sys.argv[1])
    assert not root.resolve().is_relative_to(Path(__file__).resolve().parents[3])
    details = json.loads((Path(__file__).with_name("details.json")).read_bytes())[
        "100-0"
    ]["year-full"]
    for year in (1998, 2006, 2011):
        cache = root if year == 2011 else root / str(year)
        for v in scenes(cache):
            if v["properties"]["datetime"][:10] in details:
                for band in ("green", "nir08", "swir16", "qa_radsat"):
                    print(band, flush=True)
                    try:
                        image(v, cache, band)
                    except (
                        KeyError,
                        OSError,
                        ValueError,
                        AssertionError,
                        rasterio.errors.RasterioError,
                    ) as error:
                        print(type(error).__name__)
