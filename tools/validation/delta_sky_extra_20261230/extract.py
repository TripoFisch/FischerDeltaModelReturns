"""Repeat the six-run public weather checks for one additional open issue only.

Usage: python extract.py <private-cache>. Use the unmodified study sources.
Run in a fresh Python process to isolate the single-case context.
"""

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import runpy
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "delta_sky_runs_20261230"
START = datetime(2026, 9, 18, 8, tzinfo=timezone.utc)
CASES = ["single", "native", "components", "cloud", "driver"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, raw):
    if path.is_file():
        assert path.read_bytes() == raw, path.name
    else:
        with path.open("xb") as stream:
            stream.write(raw)


def collect(cache, scratch):
    # availability owns the shared clocks and summary path in the fixed study.
    # Override both before loading any of its consumers. All public products
    # remain in the caller's private cache. No reference store is opened.
    verified = json.loads((BASE / "verified.json").read_bytes())
    for key in ["availability"] + CASES:
        name = key + ".py"
        assert sha(BASE / name) == verified["sources"][name]
    old = json.loads(
        (HERE.parent / "delta_bed_heat_20261230/september.json").read_bytes()
    )
    assert old["origin"] == START.timestamp() == 1789718400
    assert old["day"] == "09-18"
    sys.path.insert(0, str(BASE))
    import availability as sky

    assert sky.ROOT.resolve() == cache
    sky.HERE = scratch
    sky.ISSUES = [START]
    assert sky.cycle(START) == START.replace(hour=0)
    sky.main()
    for step in CASES:
        runpy.run_path(str(BASE / (step + ".py")), run_name="__main__")
    receipt = json.loads((scratch / "driver.json").read_bytes())
    series = json.loads((cache / "driver.json").read_bytes())
    assert sha(cache / "driver.json") == receipt["driver_sha256"]
    assert list(series) == ["09-18"]
    item = series["09-18"]
    assert (
        item["origin"] == START.timestamp()
        and item["cycle"] == START.replace(hour=0).timestamp()
    )
    assert [p["t"] for p in item["points"]] == list(
        range(1789718400 + 3600, 1789718400 + 335 * 3600, 10800)
    )
    for name in ["availability", "points", "native", "components", "cloud", "driver"]:
        save(HERE / (name + ".json"), (scratch / (name + ".json")).read_bytes())


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use a private cache and normal Python assertion checks.")
    location = Path(sys.argv[1]).resolve()
    assert not location.is_relative_to(HERE.parents[2])
    location.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=location) as work:
        collect(location, Path(work))
