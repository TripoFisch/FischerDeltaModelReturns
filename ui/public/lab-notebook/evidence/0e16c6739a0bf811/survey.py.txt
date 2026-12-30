"""Check original ground class and plateau coverage before inferring a bed."""

import json
import sys
from pathlib import Path

import numpy as np
from acquire import PREVIOUS, SUB
from catalog import DATA, query
from fetch import digest
from metadata import candidates
from pyproj import Transformer
from rasterio.transform import Affine
from score import assemble, save


def inspect(source, target, out):
    p = target / "metadata0.xml"
    xml = p.read_text()
    assert (
        "NAVD88" in xml
        and "elevation values are in meters" in xml
        and "Hydro-Flattened" in xml
        and "20180803" in xml
        and "20190312" in xml
    )
    info = json.loads((target / "dem.json").read_bytes())
    assert info["total"] == 1
    r = info["items"][0]
    layers = json.loads((target / "lidar.json").read_bytes())
    assert len(layers["items"]) == layers["total"]
    window = np.load(target / "bare.npz")
    assert int(window["epsg"]) == 26910 and np.isfinite(window["z"]).all()
    z = window["z"]
    t = Affine(*window["affine"][:6])
    assert (t.a, t.e) == (1, -1)
    t0 = Affine(
        *json.loads((PREVIOUS / "sources.json").read_bytes())["grid"]["affine"][:6]
    )
    ref = t0 * (40, 57)
    tr = Transformer.from_crs(32610, 26910, always_xy=True)
    x, y = ~t * tr.transform(*ref)
    a, b = round(x), round(y)
    assert abs(a - x) <= 0.5 and abs(b - y) <= 0.5
    local = z[b : b + 1980, a : a + 3000]
    assert local.shape == (1980, 3000)
    old = assemble(source, (1998, 2006, 2011))[1][SUB]
    plateau = np.rint(old * 100) == 389
    coarse = local.reshape(66, 30, 100, 30)
    matches = np.rint(coarse * 100) == 389
    stats = matches.sum(axis=(1, 3))
    assert int(plateau.sum()) == 3101
    evidence = {
        "catalog": {k: query(v) for k, v in DATA.items()},
        "height_product": r["title"],
        "source": r["downloadURL"],
        "metadata": next(candidates(r)),
        "publication": r["publicationDate"],
        "coverage": ["2018-08-03", "2019-03-12"],
        "vertical": "NAVD88 metres",
        "class_keyword": "Hydro-Flattened",
        "tile_epsg": int(window["epsg"]),
        "window": window["window"].tolist(),
        "offset_m": [a - x, b - y],
        "point_tiles": layers["total"],
        "point_titles": [item["title"] for item in layers["items"]],
        "sha256": {
            k: digest(target / k)
            for k in ["bare.npz", "dem.json", "lidar.json", "metadata0.xml"]
        },
        "n": int(local.size),
        "at_389": int(matches.sum()),
        "old_plateau_total": int(plateau.sum()) * 900,
        "old_plateau_at_389": int(stats[plateau].sum()),
        "fully_level": int((stats[plateau] == 900).sum()),
        "outside_plateau_at_389": int(stats[~plateau].sum()),
        "percentiles": np.percentile(local, [0, 25, 50, 75, 100]).tolist(),
    }
    save(out, "survey.json", evidence)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    inspect(*map(Path, sys.argv[1:]))
