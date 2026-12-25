"""Run the second review with frozen inputs, in separate processes."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
SECOND = {
    "kept": [
        ["../rerun.py", "mississippi", "zeeland"],
        ["../stage.py", "columbia"],
        ["../transport.py"],
        ["gates.py", "dutch", "louisiana"],
    ],
    "bay": [
        ["strait.py"],
        [
            "strait.py",
            *[
                f"{p}:{s}"
                for p in ("flood", "autumn")
                for s in ("all", "bridge", "drag")
            ],
        ],
        ["port_chicago.py"],
        [
            "bay.py",
            *[
                f"{p}:{g}:{d}"
                for p in ("flood", "autumn")
                for g in ("mapped", "slot", "rect")
                for d in ("legacy", "donor")
            ],
        ],
    ],
    "chloride": [["maas.py", "old", "relocated", "mapped", "mapped_river", "braked"]],
    "fish": [["transport.py", "fish"]],
    "puget": [["october.py", "puget"], ["residual.py"], ["lead.py"]],
    "strait": [["channels.py", "bos"], ["exchange.py"]],
    "newyork": [["october.py", "ny"], ["channels.py", "sandy"]],
    "tracer": [
        ["transport.py", "300", "base", "200", "400", "100"],
        ["transport.py", "150", "base", "200"],
        ["transport.py", "300", "wide", "200"],
    ],
}


def main():
    groups = sys.argv[1:] or list(SECOND)
    if not set(groups) <= SECOND.keys():
        raise SystemExit("Select groups from " + ", ".join(SECOND))
    env = os.environ.copy()
    env.setdefault("FDMR_RESULTS", str(ROOT / "evidence"))
    env["PYTHONPATH"] = os.pathsep.join(
        [str(PARENT), str(PARENT.parents[2] / "python"), env.get("PYTHONPATH", "")]
    )
    for group in groups:
        for script, *args in SECOND[group]:
            print(group, script, *args, flush=True)
            subprocess.run(
                [sys.executable, str(ROOT / script), *args], check=True, env=env
            )
    if set(groups) == SECOND.keys():
        subprocess.run(
            [sys.executable, str(ROOT / "verify_results.py")], check=True, env=env
        )


if __name__ == "__main__":
    main()
