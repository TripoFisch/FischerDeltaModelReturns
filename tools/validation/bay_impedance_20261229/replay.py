"""Replay in an empty copy only. Wall-clock measurements give derived files new hashes."""

import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def run(key, *cmd):
    lock = Path(key + ".sha256")
    items = []
    for line in lock.read_text().splitlines():
        expected, name = line.split("  ", 1)
        p = Path(name)
        assert p.name == name and p.is_file()
        if p.suffix not in (".json", ".sha256"):
            assert digest(p) == expected
        items.append(digest(p) + "  " + name)
    lock.write_text("\n".join(items) + "\n")
    if cmd:
        subprocess.run([sys.executable, *cmd], check=True)


def main():
    assert Path.cwd().name == "bay_impedance_20261229"
    assert sys.argv[1:] == ["--new-scratch"]
    assert not list(Path.cwd().glob("*.json")) and not Path("sources.json").exists()
    scratch = Path(os.environ["ST"]) / "lab"
    assert scratch.parent.name == "impedance" and not scratch.exists()
    scratch.mkdir(parents=True)
    run("wave", "wave_fields.py")
    run("development", "pressure_audit.py")
    run("reserve")
    for grid in ("original", "sleeve", "full"):
        run("reserve-" + grid, "challenge.py", grid)
    run("engine", "whole_batch.py")
    run("arithmetic", "audit_width.py")
    run("evidence", "witness.py")
    run("trial", "profile_audit.py", "trial")
    run("challenge", "profile_audit.py", "challenge")
    run("shear", "shape_controls.py")
    run("interior", "inner_control.py")
    run("tangent", "turn_control.py")
    run("launch", "launch.py")
    subprocess.run([sys.executable, "quickcheck.py"], check=True)


if __name__ == "__main__":
    main()
