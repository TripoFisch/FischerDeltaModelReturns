"""Index before downloading. Read 20 m Oosterschelde tiles at a prior date only."""

import re
import sys
import time
from datetime import UTC, datetime
from urllib.parse import quote

from scipy.io import netcdf_file

from collect import read_one, save, sha
from metadata import BASE_DIR, DAP, TILE

TARGET = 2019
# RD rectangles spanning the barrier, eastern lobes and northern branch. No
# request to any area beyond these map tiles and no subsequent elevation data.
TILES = (21, 28, 36, 45, 56, 22, 29, 37, 46, 57, 38, 47, 58, 35, 44)
CATALOG = BASE_DIR / "bounds.nc"


def catalog():
    with netcdf_file(CATALOG, "r", mmap=False) as f:
        a = f.variables
        for index in TILES:
            name = b"".join(a["urlPath"][index]).decode().strip().split("/")[-1]
            assert re.fullmatch(
                r"vaklodingenKB1(1[4-8])_(4342|4544|4746|4948)\.nc", name
            )
            xy = [a["projectionCoverage_" + k][index].tolist() for k in ("x", "y")]
            assert xy[0][0] >= 30000 and xy[0][1] <= 80000
            assert xy[1][0] >= 375000 and xy[1][1] <= 425000
            yield index, name, xy


def info(index, name, kind):
    ext = "ascii" if kind == "time" else "das"
    target = BASE_DIR / (f"index-{index}." + ext)
    if name == TILE:
        target = BASE_DIR / ("example." + ext)
    if target.exists():
        return {"prior": target.name, "sha256": sha(target.read_bytes())}, target
    url = DAP + name + (".ascii?time" if kind == "time" else ".das")
    ticket = read_one(url, target, limit=200_000)
    time.sleep(2.0)
    return ticket, target


def list_years():
    log = {}
    for i, name, xy in catalog():
        one = {"file": name, "rectangle_rd": xy}
        log[i] = one
        for kind in ("time", "das"):
            data, local = info(i, name, kind)
            one[kind] = data
            save(log, "tile-times")
            if data.get("failure"):
                return
            txt = local.read_text()
            if kind == "time":
                dates = [float(z) for z in txt.strip().splitlines()[-1].split(",")]
                years = [datetime.fromtimestamp(z * 86400, UTC).year for z in dates]
                one["available_through_target"] = {
                    str(j): y for j, y in enumerate(years) if y <= TARGET
                }
                one["indices"] = [j for j, y in enumerate(years) if y == TARGET]
                save(log, "tile-times")
                if not one["indices"]:
                    break
            else:
                assert (
                    "EPSG:28992" in txt
                    and 'String units "days since 1970-01-01"' in txt
                )
                assert (
                    'String standard_name "altitude"' in txt
                    and 'String units "m"' in txt
                )
                assert 'String geospatial_vertical_positive "up"' in txt
                [source] = re.findall('String flag_meanings "([^"]+)"', txt)
                one["labels"] = [s for s in source.split() if str(TARGET) in s]
                save(log, "tile-times")
        print(i, "2019 indices", one["indices"], one.get("labels"), flush=True)


def get(index, name, j, tag="bed"):
    k = BASE_DIR / f"{tag}-{index}.dods"
    if k.exists():
        raise FileExistsError(k)
    args = quote(f"z[{j}:1:{j}][0:1:624][0:1:499]", safe=":")
    return read_one(DAP + name + ".dods?" + args, k, limit=2_560_000)


if __name__ == "__main__":
    if sys.argv[1] == "index":
        list_years()
    elif sys.argv[1] == "example":
        save(get(46, TILE, 5), "sample")
