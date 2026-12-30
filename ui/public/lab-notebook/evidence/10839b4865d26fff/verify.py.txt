"""Replay both studies offline and compare every receipt. Do not change earlier results."""

from pathlib import Path
from importlib.metadata import version
import hashlib
import json
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
import shutil

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(event, lines):
    source = ["study.py", "saddles.py", "lines.py", "source.py", "verify.py"]
    files = ["results.json", "lines-source.json", "lines-results.json"]
    output = dict(
        python=platform.python_version(),
        packages={
            name: version(name)
            for name in ("numpy", "scipy", "rasterio", "pyproj", "shapely")
        },
        inputs={n: sha(HERE / n) for n in source},
        reproduced={},
    )
    with TemporaryDirectory(dir=lines) as private:
        root = Path(private)
        sibling = "new_hope_events_20261230"
        (root / sibling).symlink_to(HERE.parent / sibling, target_is_directory=True)
        work = root / "repeat"
        work.mkdir()
        for filename in source:
            shutil.copyfile(HERE / filename, work / filename)
        # No fetch command in the replay. Extract the same IDs from the
        # original pinned pages, rejecting any incomplete or overlapping set.
        from source import obtain

        _, receipt = obtain(lines)
        (work / "lines-source.json").write_text(json.dumps(receipt, indent=2) + "\n")
        for script, extra in [("study.py", []), ("lines.py", [str(lines)])]:
            subprocess.run(
                [sys.executable, str(work / script), str(event)] + extra,
                check=True,
                stdout=subprocess.DEVNULL,
                timeout=110,
            )
        for name in files:
            expected = sha(HERE / name)
            assert sha(work / name) == expected
            output["reproduced"][name] = expected
            print(name, expected)
    return output


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "Provide the two private caches and run with assertions enabled"
        )
    report = main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
    payload = (json.dumps(report, indent=2) + "\n").encode()
    path = HERE / "verified.json"
    if path.exists():
        assert payload == path.read_bytes()
    else:
        with path.open("xb") as out:
            out.write(payload)
