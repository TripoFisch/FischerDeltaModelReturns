"""Offline private-cache checks. Do not modify the original scores or driver."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import hashlib
import shutil
import subprocess
import sys
from importlib.metadata import version

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
ISSUE = Path(sys.argv[2]).resolve()
REF = Path(sys.argv[3]).resolve()
assert ISSUE != REF


def stamp(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(script, folder, inputs, db=None):
    command = [sys.executable, str(folder / (script + ".py")), str(inputs)]
    if db:
        command += list(map(str, db))
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, timeout=60)


def must_reject(script, folder, inputs):
    p = subprocess.run(
        [sys.executable, str(folder / (script + ".py")), str(inputs)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        timeout=60,
    )
    assert p.returncode != 0 and b"AssertionError" in p.stderr


def main():
    results = dict(
        runtime={k: version(k) for k in ("numpy", "scipy", "rasterio")},
        sources={},
        results={},
        checks={},
    )
    with TemporaryDirectory(dir=ROOT) as folder:
        tmp = Path(folder)
        target = tmp / "study"
        target.mkdir()
        old = "delta_quality_paths_20261230"
        (tmp / old).symlink_to(HERE.parent / old, target_is_directory=True)
        for path in HERE.glob("*.py"):
            shutil.copyfile(path, target / path.name)
            results["sources"][path.name] = stamp(path)
        for key in [
            "availability",
            "single",
            "native",
            "components",
            "cloud",
            "driver",
            "truth",
            "hold",
            "sites",
            "paired",
        ]:
            db = {"truth": [REF], "hold": [ISSUE, REF], "paired": [REF]}.get(key)
            execute(key, target, ROOT, db)
            result = ("points" if key == "single" else key) + ".json"
            digest = stamp(target / result)
            assert digest == stamp(HERE / result), result
            results["results"][result] = digest
            print(result, "reproduced", flush=True)
        inputs = tmp / "input"
        inputs.mkdir()
        for path in ROOT.iterdir():
            if path.is_file() and (
                path.suffix == ".xml"
                or path.name.endswith("-point.json")
                or path.name == "polygon.json"
            ):
                shutil.copyfile(path, inputs / path.name)
        original = inputs / "2026081900-point.json"
        restore = original.read_bytes()
        bad = json.loads(restore)
        bad["hourly_units"]["temperature_2m"] = "degF"
        original.write_text(json.dumps(bad))
        must_reject("single", target, inputs)
        results["checks"]["wrong_unit_rejected"] = True
        bad = json.loads(restore)
        bad["hourly"]["time"][18] = "2026-08-19T19:00"
        original.write_text(json.dumps(bad))
        must_reject("single", target, inputs)
        results["checks"]["wrong_target_rejected"] = True
        original.write_bytes(restore)
        listing = inputs / "2026081900-surface.xml"
        data = listing.read_text()
        key = data.index("sfluxgrbf018.grib2</Key>")
        before = data.index("<LastModified>", key) + len("<LastModified>")
        after = data.index("</LastModified>", before)
        listing.write_text(data[:before] + "2026-08-19T08:01:00.000Z" + data[after:])
        must_reject("driver", target, inputs)
        assert not (inputs / "driver.json").exists()
        results["checks"]["late_source_rejected"] = True
    return results


if __name__ == "__main__":
    report = main()
    out = HERE / "verified.json"
    if out.exists():
        assert report == json.loads(out.read_bytes())
    else:
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
