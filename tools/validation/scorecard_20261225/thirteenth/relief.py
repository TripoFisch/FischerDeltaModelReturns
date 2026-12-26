"""Window NOAA's 2018 CUDEM tile without resampling."""

import sys
from pathlib import Path

import numpy as np
from support import DATA

SOURCE = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/northeast_sandy/ncei19_n40x50_w074x25_2018v2.tif"


def crop(path):
    import rasterio

    with rasterio.open(path) as d:
        assert d.crs.to_epsg() == 5498 and d.tags()["AREA_OR_POINT"] == "Area"
        j, i = d.index(-74.1475, 40.4491666666667)
        # 1728 by 1440 source pixels, increasing north and east.
        w = rasterio.windows.Window(i - 864, j - 720, 1728, 1440)
        bed = d.read(1, window=w)[::-1]
        x = d.xy(j, i - 864)[0] + np.arange(1728) * d.res[0]
        y = d.xy(j + 719, i)[1] + np.arange(1440) * d.res[1]
        assert np.all(np.isfinite(bed)) and bed.min() > -30 and bed.max() < 100
        np.savez_compressed(DATA / "thirteenth" / "keansburg.npz", x=x, y=y, bed=bed)


if __name__ == "__main__":
    crop(Path(sys.argv[1]))
