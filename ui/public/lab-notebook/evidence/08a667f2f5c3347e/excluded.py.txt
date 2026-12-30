"""Keep an otherwise identical step file for the excluded cycle controls."""
from contextlib import closing, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from fdmr_runner import publish
from sea_cycle_fixture import CASES, NOW, Store, seed

case = next(c for c in CASES if c.label == "no_tool")
checks = {}
for mode, extra in {
    "live": {},
    "manual": {},
    "trial": {"trial": {"name": "control", "maths": {}}},
    "hindcast": {"as_of": NOW},
    "scenario": {"whatif": {"about": {"title": "test"}}},
}.items():
    with TemporaryDirectory() as scratch, redirect_stdout(StringIO()):
        region, data = seed(Path(scratch), case)
        folder = data / "store"
        with (
            closing(Store(folder / "fdmr.sqlite")) as store,
            patch.object(publish, "time", SimpleNamespace(time=lambda: NOW)),
            patch.object(publish, "model_version", lambda *_: {"code": "fixture"}),
        ):
            if mode != "manual":
                steps = folder / f"cycle-steps-{region.name}.json"
                steps.write_text('[{"step":"fetch","ok":true}]')
            out = publish.publish(region, store, data / "pub", 2, ahead=2, **extra)
            meta = json.loads((out / "index.json").read_bytes())
            warning = [row["step"] for row in meta.get("problems", [])]
            assert warning == (["linked reach sea"] if mode == "live" else []), warning
            checks[mode] = warning
print(json.dumps(checks, indent=2))
