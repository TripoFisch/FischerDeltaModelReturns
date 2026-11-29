"""The build tools' map tiles (tools/tiles.py) and chart words (tools/enc.py),
#107 and #108: the parts that need nothing but numpy. The rest of those tools
needs GDAL's wheels and is checked by building (tools/README.md)."""

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[2] / "tools"


def _load(name):
    sys.path.insert(0, str(TOOLS))
    try:
        spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(TOOLS))


T = _load("tiles")


def test_terrarium_keeps_a_tenth_of_a_metre_from_the_trench_to_the_land():
    e = np.array([-4718.7, -110.0, -12.3, -0.1, 0.0, 0.1, 282.2])
    back = T.from_terrarium(T.terrarium(e))
    assert np.all(np.abs(back - e) < 1 / 256 + 1e-9)


def test_a_point_lies_in_the_tile_its_bounds_say():
    for lon, lat, z in [(-122.478, 37.815, 16), (-121.69, 38.11, 14), (-123.5, 37.5, 12)]:
        x, y = T.tile_xy(lon, lat, z)
        w, s, e, n = T.tile_lonlat(z, int(x), int(y))
        assert w <= lon < e and s <= lat < n


def test_a_zoom_16_pixel_is_about_two_metres_at_the_gate():
    assert math.isclose(T.pixel_m(16, 37.8), 1.89, rel_tol=0.01)


def test_tiles_in_a_box_cover_it_and_no_more():
    box = (-122.70, 37.72, -122.40, 37.84)
    got = T.tiles_in(box, 16)
    ws = [T.tile_lonlat(16, x, y) for x, y in got]
    assert min(b[0] for b in ws) <= box[0] and max(b[2] for b in ws) >= box[2]
    assert all(b[0] < box[2] and b[2] > box[0] and b[1] < box[3] and b[3] > box[1] for b in ws)


def test_chart_codes_become_words_and_lists_stay_lists():
    enc = _load("enc")
    p = enc.properties("WRECKS", "US4CA2BJ", {"CATWRK": "2", "WATLEV": "3", "VALSOU": "12.3", "OBJNAM": "Tennessee", "RESTRN": "1,3"})
    assert p["CATWRK_text"] == "dangerous wreck"
    assert p["WATLEV_text"] == "always under water / submerged"
    assert p["VALSOU"] == 12.3 and p["OBJNAM"] == "Tennessee" and p["cell"] == "US4CA2BJ"
    assert p["RESTRN"] == [1, 3] and p["RESTRN_text"] == "anchoring prohibited; fishing prohibited"
