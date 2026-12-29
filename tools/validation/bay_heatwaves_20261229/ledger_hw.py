"""Offline reproducibility helper for a disposable copy of this study."""

import hashlib
import json
import os
import platform
import runpy
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["RESEARCH"]).resolve()
CACHE = ROOT / "build" / "heatwaves"
FILES = (
    "archive_hw",
    "heat_age",
    "stores",
    "diagnose_hw",
    "corrections",
    "sensor_hw",
    "background_hw",
    "dose_hw",
    "bounds_hw",
    "audit_hw",
    "report_hw",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def trace(name):
    opened = set()

    def watch(event, args):
        if event != "open" or not isinstance(args[0], str):
            return
        p = Path(args[0]).resolve()
        if (
            not p.is_relative_to(ROOT)
            or p.is_relative_to(HERE)
            or p.is_relative_to(CACHE)
        ):
            return
        rel = p.relative_to(ROOT)
        if (
            rel.parts[:2] not in (("build", "thermal"),)
            and rel.parts[0] != "src"
            and rel.parent != Path("build")
        ):
            return
        if p.is_file() and p.suffix in (
            ".json",
            ".npz",
            ".npy",
            ".py",
            ".csv",
            ".md",
            ".txt",
        ):
            opened.add(rel.as_posix())

    sys.addaudithook(watch)
    runpy.run_path(str(HERE / (name + ".py")), run_name="__main__")
    (CACHE / (name + ".txt")).write_text("\n".join(sorted(opened)) + "\n")


def ledger():
    import numpy as np

    inputs = set()
    for name in FILES:
        inputs.update((CACHE / (name + ".txt")).read_text().splitlines())
    base = HERE.parent / "bay_hybrid_20261228" / "receipts.json"
    inputs.add(base.relative_to(ROOT).as_posix())
    counts = {k: digest(ROOT / k) for k in sorted(inputs)}
    q = json.loads(base.read_text())
    for key in q["library"]:
        k = key.replace("python/", "build/thermal/lib/")
        if k in counts:
            assert q["library"][key] == counts[k]
    rec = {
        "version": "2.1.3",
        "base": q["base"],
        "date": "2026-12-29",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "inputs": counts,
        "order": list(FILES),
        "files": {
            p.name: digest(p)
            for p in sorted(HERE.iterdir())
            if p.suffix in (".json", ".py", ".md") and p.name != "receipts.json"
        },
    }
    (HERE / "receipts.json").write_text(json.dumps(rec, indent=1) + "\n")


def verify():
    receipt = json.loads((HERE / "receipts.json").read_text())
    for base, field in ((ROOT, "inputs"), (HERE, "files")):
        for filename, h in receipt[field].items():
            assert digest(base / filename) == h, filename


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for name in FILES:
            subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve()), name],
                check=True,
                cwd=HERE,
            )
        ledger()
    elif sys.argv[1] == "verify":
        verify()
    elif sys.argv[1] == "ledger":
        ledger()
    elif sys.argv[1] in FILES:
        trace(sys.argv[1])
    else:
        raise ValueError("Unknown experiment")
