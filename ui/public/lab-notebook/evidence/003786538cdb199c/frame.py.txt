"""Recover corrected ground coordinates without overwriting original studies."""

from datetime import datetime
import json
import sys
import numpy as np
from fdmr_plugins.flooded import ground
from address import HERE, PRIOR, digest

EVENT = HERE.parent / "new_hope_events_20261230"
CHECK = HERE.parent / "ground_projection_20261230"
sys.path[:0] = [str(EVENT), str(PRIOR)]
import imagery

# This isolated interpreter uses corrected source coordinates for BOTH terrain
# and labels. Earlier source and cached states on disk remain unmodified.
block = imagery.BLOCK
scale = ground.raster_longitude_m(imagery.REGION, "new_hope", block)
assert (
    abs(scale - json.loads((CHECK / "after.json").read_bytes())["new_hope"]["kx"])
    < 1e-6
)
imagery.KX = scale
imagery.CORNERS = np.array(
    [block.where(int(c), longitude_m=scale) for c in imagery.IDS]
)

from terrain import z, inside, denominator, index, pixel_area, water_path
from storage import representation, Curve
from recession import tile, level
from saddles import Sump, check, passes, lowpoints

START = "1986-03-21"
MID = "1986-04-06"
END = "1986-04-22"
DATES = [START, MID, END, "1986-05-08", "1986-05-24"]
IDS = imagery.IDS


def prepare():
    prior = json.loads((EVENT / "verification.json").read_bytes())
    for kind in ("results", "scripts"):
        for k, v in prior[kind].items():
            assert digest(EVENT / k) == v
    assert (
        digest(PRIOR / "saddles.py")
        == json.loads((PRIOR / "verified.json").read_bytes())["inputs"]["saddles.py"]
    )
    assert (
        digest(water_path)
        == json.loads((EVENT / "terrain.json").read_bytes())["water_sha256"]
    )
    shots = json.loads((CHECK / "recheck.json").read_bytes())["scenes"]
    data = {}
    moments = {}
    catalog = {}
    for day in DATES:
        item = next(
            s for s in imagery.scenes if s["properties"]["datetime"][:10] == day
        )
        row, values = imagery.labels(item)
        assert row == shots[day]["corrected"] and row["sufficient"]
        data[day] = values
        catalog[day] = row["sha256"]
        moments[day] = datetime.fromisoformat(row["acquisition"])
    assert np.all(data[START] >= 0) and np.all(data[END] >= 0)
    assert np.all(denominator > 0)
    assert abs(pixel_area - 0.0001**2 * scale * imagery.KY) < 1e-5
    info = dict(
        scene_hashes=catalog,
        projection=digest(CHECK / "recheck.json"),
        bed=digest(imagery.REGION / "ground/new_hope.json"),
        survey=digest(imagery.root / "terrain.tif"),
        scale_m_per_degree=scale,
        area_per_pixel_m2=pixel_area,
        active_m2=inside.sum().item() * pixel_area,
        event=digest(EVENT / "verification.json"),
        display=digest(water_path),
        code=digest(PRIOR / "saddles.py"),
    )
    return info, data, moments


def mark(samples):
    counts = np.bincount(
        index[inside], weights=samples.astype(float), minlength=len(block.bed)
    )[IDS]
    return 2 * counts > denominator


if __name__ == "__main__":
    print(prepare()[0])
    print(z.shape, check(Curve))
    print("ready", len(IDS), Sump, passes, lowpoints, tile.shape, level, representation)
