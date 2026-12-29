"""Immutable 2021 survey donors and prior physics fixtures."""

import json
import os
import time
from contextlib import chdir
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely

HERE = Path.cwd()
DIRECT = Path(os.environ["BAYMESH"])
WORK = Path(os.environ["ST"])
PREVIOUS = Path(os.environ["FV"])
assert HERE.name == "bay_rims_20261229" and DIRECT.name == "bay_fvcom_20261229"
assert WORK.name == "rims" and PREVIOUS.name == "bayfvcom"

with chdir(DIRECT), patch.dict(os.environ, {"ST": str(PREVIOUS)}):
    grids = import_module("native_grid")
    tests = import_module("hydraulic_checks")
    pieces = import_module("pockets")
    modes = import_module("triangle_modes")
    pressure = import_module("native_wave")

assert grids.WORK == modes.WORK == pieces.WORK == PREVIOUS
mesh = grids.mesh
save = grids.save
digest = grids.checksum
CFG = pieces.CFG
CASES = ("original", "full", "cavity", "sleeve")


def read(f):
    return json.loads(Path(f).read_bytes())


def frozen(name):
    src = Path(name + ".sha256")
    for row in src.read_text().splitlines():
        h, k = row.split("  ", 1)
        assert Path(k).name == k and digest(Path(k)) == h, k
    return digest(src)


def native():
    with chdir(DIRECT):
        return tests.native("active")


def domain():
    with chdir(DIRECT):
        source = grids.input_arrays()
    assert "west_of" not in CFG
    before = read(DIRECT / "mesh-audit.json")
    t = source.tri
    keep = np.all(source.lon[t] < CFG["east_of"], axis=1) & ~mesh.on_land(
        source, pieces.OUTLINES
    )
    assert keep.sum() == before["cut"]["elements"]
    counts, tag = pieces.contact(t[keep])
    main = np.zeros_like(keep)
    main[keep] = tag == np.argmax(counts)
    assert np.sum(keep & ~main) == read(DIRECT / "pockets.json")["off_main_fine"]
    return source, keep, main


def water():
    with chdir(DIRECT):
        wet, _ = grids.geodata()
    shapely.prepare(wet)
    return wet


def prepare():
    legacy = "mesh-audit.json pockets.json mesh-requests.json native_grid.py native_wave.py pockets.py hydraulic_checks.py triangle_modes.py bay_scores.py"
    index = {}
    for key in legacy.split():
        index[key] = digest(DIRECT / key)
    index["mesh.py"] = digest(Path(mesh.__file__))
    start = time.monotonic()
    g, keep, main = domain()
    audit = grids.mesh_info(g, main)
    inactive = keep & ~main
    c, _, meta = native()
    assert len(c.x) == meta["nodes"]
    result = {
        "lock": frozen("shore"),
        "files": index,
        "connected": audit,
        "skipped": grids.mesh_info(g, inactive),
        "removed_centres": np.flatnonzero(inactive).tolist(),
        "original_mesh": meta["cache_sha256"],
        "shapely": shapely.__version__,
        "geos": shapely.geos_version_string,
        "duration_s": time.monotonic() - start,
    }
    assert not Path("baseline.json").exists()
    save("baseline", result)
    print(audit, result["removed_centres"], result["shapely"], flush=True)


if __name__ == "__main__":
    prepare()
