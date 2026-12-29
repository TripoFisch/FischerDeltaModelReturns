"""Fresh independent replay from the sources and immutable donor archives."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# Each row specifies the executable and expected publications.
STEPS = (
    ("december", "interfaces"),
    ("normal", "normal"),
    ("native", "roundtrip", "setback"),
    ("pin", "pin"),
    ("stream", "stream"),
    ("depth", "depth"),
    ("split", "split"),
    ("timing", "arrival"),
    ("remaining", "transfer"),
    ("clock_order", "rounding"),
    ("backdate", "backdate"),
    ("interface_entry", "entry"),
    ("cadence", "cadence"),
    ("history", "history", "backward.patch.txt"),
)


def run():
    base = Path.cwd()
    store = Path(os.environ["ST"])
    assert base.name == "bay_passage_20261229" and store.name == "passage"
    assert base.resolve() != store.resolve()
    with tempfile.TemporaryDirectory(dir=store) as td:
        folder = Path(td)
        isolated = folder / base.name
        work = folder / store.name
        isolated.mkdir()
        (work / "lab").mkdir(parents=True)
        inputs = [
            p
            for p in base.iterdir()
            if p.suffix in {".py", ".inc", ".rs", ".sha256"}
            or p.name.endswith("-plan.md")
        ]
        for p in inputs:
            assert p.is_file() and not p.is_symlink()
            (isolated / p.name).write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
        additions = os.environ["PYTHONPATH"].split(os.pathsep)
        path = [
            str(isolated),
            *(p for p in additions if p and Path(p).resolve() != base.resolve()),
        ]
        child = {
            **os.environ,
            "CARGO_NET_OFFLINE": "true",
            "SS": str(isolated),
            "ST": str(work),
            "PYTHONPATH": os.pathsep.join(path),
        }
        for step, *names in STEPS:
            # This study and the coastal donor both include a history.py.
            # Select the donor on the geometry pass without shadowing this study's later probe.
            command = [sys.executable, str(isolated / (step + ".py"))]
            if step == "december":
                command = [
                    sys.executable,
                    "-c",
                    'import os,runpy,sys;sys.path.insert(0,os.environ["RIMS"]);runpy.run_path("december.py",run_name="__main__")',
                ]
            print("Starting", step, flush=True)
            proc = subprocess.run(
                command,
                check=False,
                cwd=isolated,
                env=child,
                text=True,
                capture_output=True,
            )
            if proc.returncode:
                print(proc.stdout[-900:], proc.stderr[-1500:])
                proc.check_returncode()
            for label in names:
                if label.endswith(".txt"):
                    original = json.loads((base / "history.json").read_text())[
                        "attachment"
                    ]
                    p = isolated / label
                else:
                    p = isolated / (label + ".json")
                    original = hashlib.sha256(
                        (base / p.name).read_bytes().replace(b"\r\n", b"\n")
                    ).hexdigest()
                duplicate = hashlib.sha256(p.read_bytes()).hexdigest()
                assert original == duplicate, (label, original, duplicate)
                print("Reproduced", label, duplicate, flush=True)


if __name__ == "__main__":
    run()
