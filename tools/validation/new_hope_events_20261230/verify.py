"""Replay on an isolated copy and compare every result to its frozen JSON receipt."""

from pathlib import Path
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
import importlib.metadata as metadata

HERE = Path(__file__).parent
source = Path(sys.argv[1]).resolve()
geometry = Path(sys.argv[2]).resolve()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay():
    receipt = {
        "python": platform.python_version(),
        "packages": {},
        "results": {},
        "scripts": {},
    }
    for name in ("numpy", "scipy", "shapely", "rasterio", "pyproj"):
        receipt["packages"][name] = metadata.version(name)
    with tempfile.TemporaryDirectory(dir=source) as folder:
        work = Path(folder)
        for path in HERE.glob("*.py"):
            shutil.copyfile(path, work / path.name)
            receipt["scripts"][path.name] = digest(path)
        for path in source.iterdir():
            if path.is_file() and path.suffix in {
                ".source",
                ".geojson",
                ".tif",
                ".json",
            }:
                (work / path.name).symlink_to(path)
        tasks = [
            ("fetch", []),
            ("fetch", ["autumn"]),
            ("fetch", ["mask"]),
            ("stations", []),
            ("imagery", []),
            ("baseline", ["autumn"]),
            ("path", [str(geometry)]),
            ("recession", []),
            ("relief", []),
            ("elevation", []),
            ("terrain", []),
            ("survey", []),
            ("bank", []),
            ("storage", []),
            ("mask", []),
        ]
        for script, options in tasks:
            # All outputs stay in work. No receipt may overwrite a raw source.
            result = work / (script + ".json")
            assert not result.is_symlink()
            subprocess.run(
                [sys.executable, str(work / (script + ".py")), str(work), *options],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            if script != "fetch":
                assert digest(result) == digest(HERE / result.name), result.name
                receipt["results"][result.name] = digest(result)
                print(result.name, "reproduced", flush=True)
    return receipt


if __name__ == "__main__":
    output = replay()
    path = HERE / "verification.json"
    if path.exists():
        assert json.loads(path.read_bytes()) == output
    else:
        path.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")
