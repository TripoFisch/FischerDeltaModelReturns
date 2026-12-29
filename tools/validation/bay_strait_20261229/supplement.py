"""Check and inventory public source material for the supplementary replays."""

import importlib.metadata
import json
import platform
from pathlib import Path

import fdmr_py

from receipts import RAW, ROOT, ST, digest
from sections import DWR, SURVEY


def stamped(path):
    receipt = json.loads(path.read_bytes())
    source = path.with_suffix("")
    assert source.name == receipt["name"] and source.is_file()
    assert digest(source) == receipt["sha256"]
    assert source.stat().st_size == receipt.get("length", receipt.get("bytes"))
    assert receipt["url"].startswith("https://")
    return receipt


def main():
    geom = {
        "dem.zip": DWR,
        "survey.pmtiles": SURVEY,
        "seabed.py": ROOT / "tools/seabed.py",
        "fdmr_py": Path(fdmr_py.__file__),
    }
    inputs = [
        stamped(f)
        for f in sorted(RAW.glob("*.stamp"))
        if f.stem.endswith(("-dwr", "-pressure")) or f.stem.startswith("river-")
    ]
    outages = [
        json.loads(f.read_bytes()) for f in sorted(RAW.glob("river-*.unavailable"))
    ]
    fields = [stamped(f) for f in sorted((ST / "pressure").glob("*.json"))]
    assert len(fields) == (25 * 2 + 12) * 30
    assert len([f for f in inputs if f["name"].endswith("-dwr")]) == 35
    assert len([f for f in inputs if f["name"].endswith("-pressure")]) == 37
    assert (
        len([f for f in inputs if f["name"].startswith("river-")]) + len(outages) == 44
    )
    packages = {
        k: importlib.metadata.version(k)
        for k in ("numpy", "rasterio", "pyproj", "scipy", "matplotlib", "Pillow")
    }
    archives = {
        f.name: digest(f)
        for f in [ST / "observations.tar.gz", ST / "traces.tar.gz"]
        if f.exists()
    }
    result = {
        "python": platform.python_version(),
        "libraries": packages,
        "local_archives": archives,
        "geometry_and_solver": {k: digest(f) for k, f in geom.items()},
        "observations": inputs,
        "unavailable": outages,
        "atmosphere": fields,
    }
    Path("supplement.json").write_text(
        json.dumps(result, indent=1) + "\n", encoding="utf-8"
    )
    print(
        len(inputs),
        "observation files,",
        len(outages),
        "gaps,",
        len(fields),
        "weather files checked",
    )


if __name__ == "__main__":
    main()
