"""Check locked public records, using the installed folder only."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / "heat216_weather_20261230"


def load(path):
    return json.loads(path.read_bytes())


def finish(name, inspect):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert inspect(ROOT) == load(ROOT / (name + "-checks.json")), name
    print(name, "scores verified")
